// engine.ts — 指令引擎 TS 移植（与容器版 server.py 同源同语义）＋ v2.4 固化扩展（发布快照/DSL导入/待审卡）
import { reg } from './registry.ts';
import { buildSnapshot, emitDsl, parseDsl } from './dsl.ts';
import type { KRef, WF } from './elements.ts';
import type { WorkflowDsl } from './dsl.ts';

export interface Bind { seats: string[]; skills: string[]; knowledge: KRef[]; rules: string[]; tools: string[]; tier: string }
export interface Params { tables: number; domain: string | null; shards: number; deadline: string | null; dbs: number }
export interface SimEvent { t: number; station: string; name: string; dur_h: number; seats: string[]; tier: string }
export interface Problem { id: string; level: 'red' | 'yellow'; gate: string | null; title: string; ref: string; advice: string }
export interface Sim { events: SimEvent[]; problems: Problem[]; window: Window; baseline: Baseline; ok: boolean; blocked: boolean }
export interface Window { rounds: number; parallel: number; total_h: number }
export interface Baseline { fit_h: number; low_h: number; high_h: number; points: number }
export interface Gate { id: string; name: string; pass: boolean; detail: string }
export interface VResult { gates: Gate[]; percent: number; passed: number }
// ---- v2.4: 类型化决策卡（interrupt 语义，pending 随 OrchState 持久化=引擎持久状态） ----
export type CardSchema =
  | { kind: 'choice'; options: { label: string; value: string; desc?: string }[]; allowCustom?: boolean }
  | { kind: 'input'; inputType: 'text' | 'number'; placeholder?: string; defaultValue?: string }
  | { kind: 'confirm' };
export interface PendingCard { id: string; title: string; body?: string; source: 'copilot' | 'run' | 'publish'; schema: CardSchema; createdAt: string }
export interface PubInfo { version: number; at: string; dsl: string; md5: string }
// v3.1: 自由画布图形层（ProcessOn式）——业务真源仍是 stations/bind，flow 仅承载坐标/连线/便签
export type FlowShape = 'process' | 'start' | 'end' | 'decision' | 'note';
export interface FlowNode { x: number; y: number; shape?: FlowShape | null; text?: string | null }
export interface FlowEdge { from: string; to: string; label?: string | null }
export interface FlowState { nodes?: Record<string, FlowNode>; edges?: FlowEdge[] }
export interface CustomWF { id: string; name: string; outputs: string; duration_min: number }
export interface StMeta { name?: string; outputs?: string }
export interface OrchState {
  task: string | null; stations: string[]; bind: Record<string, Bind>;
  params: Params; redlines: Record<string, boolean>; history: { q: string; a: string }[];
  status?: 'draft' | 'published'; pub?: PubInfo | null; pending?: PendingCard[];
  custom?: Record<string, CustomWF>;   // v2.5: 自建工序（流程编排模块自由增节点）
  meta?: Record<string, StMeta>;       // v2.5: 内置工序的名称/产物覆盖（元数据可编辑）
  flow?: FlowState | null;             // v3.1: 自由画布（null=自动脊柱布局）
}
export interface LedgerRec { ts: string; task: string | null; manifestMd5: string; manifest: { task: string | null; params: Params; stations: string[]; bind: Record<string, Bind> }; version?: number; dsl?: string }


export function newState(): OrchState {
  return {
    task: null, stations: [], bind: {},
    params: { tables: 0, domain: null, shards: 1, deadline: null, dbs: 1 },
    redlines: {}, history: [], status: 'draft', pub: null, pending: [],
    custom: {}, meta: {}, flow: null,
  };
}

// v2.5: 统一工序取值器——注册表 ∪ 自建(st.custom) ∪ 元数据覆盖(st.meta)；渲染/引擎一律走此函数
export function wfInfo(st: OrchState, sid: string): WF {
  const base: WF = reg().wfMap[sid] || { ...st.custom?.[sid], id: sid, name: st.custom?.[sid]?.name || sid, seats: [], skills: [], knowledge: [], rules: [], tools: [], tier: '中', duration_min: st.custom?.[sid]?.duration_min ?? 45, outputs: st.custom?.[sid]?.outputs || '' } as WF;
  const ov = st.meta?.[sid];
  return ov?.name || ov?.outputs ? { ...base, name: ov.name || base.name, outputs: ov.outputs || base.outputs } : base;
}

export function stationBind(sid: string): Bind {
  const w = reg().wfMap[sid];
  if (!w) return { seats: [], skills: [], knowledge: [], rules: [], tools: [], tier: '中' }; // v2.5: 自建工序空五件套起步
  return {
    seats: [...w.seats], skills: [...w.skills],
    knowledge: w.knowledge.map(k => ({ ...k })),
    rules: [...w.rules], tools: [...w.tools], tier: w.tier,
  };
}

function normStations(st: OrchState) {
  const order: Record<string, number> = {};
  reg().workflows.forEach((w, i) => (order[w.id] = i));
  st.stations.sort((a, b) => (order[a] ?? 99) - (order[b] ?? 99));
}

const tierModels = (b?: Bind) => (b?.seats || []).filter(s => reg().seatMap[s]).map(s => reg().seatMap[s].model);
const hasAssert = (b?: Bind) => (b?.rules || []).some(r => r.includes('AS-') || r.includes('断言'));
function producerSeats(st: OrchState): Set<string> {
  const ps = new Set<string>();
  for (const x of st.stations) if (reg().wfMap[x]?.phase === 'produce') (st.bind[x]?.seats || []).forEach(s => ps.add(s));
  return ps;
}

// ---------------- 验证门 V1-V8 ----------------
const GATE_DEFS: [string, string][] = [['V1', '完整性'], ['V2', '能力绑定'], ['V3', '版本锚'], ['V4', '存在性'], ['V5', '异源纪律'], ['V6', '可行性'], ['V7', '齐套性'], ['V8', '红线确认']];

export function validate(st: OrchState): VResult {
  const sel = st.stations;
  const gates: Gate[] = [];
  const miss = sel.filter(s => !(st.bind[s]?.seats || []).length);
  gates.push({ id: 'V1', name: '完整性', pass: sel.length > 0 && miss.length === 0, detail: !sel.length ? '未选任何工序' : miss.length ? `缺主责席: ${miss.join(',')}` : '每站有主责席' });
  const nosk: string[] = [], noas: string[] = [];
  for (const s of sel) {
    const b = st.bind[s];
    if ((reg().wfMap[s]?.skills || []).length && !(b?.skills || []).length) nosk.push(s);
    if (reg().wfMap[s]?.needAssert && !hasAssert(b)) noas.push(s);
  }
  gates.push({ id: 'V2', name: '能力绑定', pass: !nosk.length && !noas.length, detail: !nosk.length && !noas.length ? '技能+断言齐' : `缺技能:${nosk.join(',') || '无'} 缺断言:${noas.join(',') || '无'}` });
  const nover: string[] = [];
  for (const s of sel) for (const kk of st.bind[s]?.knowledge || []) if (!kk.version) nover.push(`${s}:${kk.id}`);
  gates.push({ id: 'V3', name: '版本锚', pass: !nover.length, detail: !nover.length ? '知识带版本' : `缺版本: ${nover.join(',')}` });
  const bad: string[] = [];
  for (const s of sel) {
    const b = st.bind[s];
    (b?.seats || []).forEach(x => { if (!reg().seatMap[x]) bad.push(`席位${x}@${s}`); });
    (b?.skills || []).forEach(x => { if (!reg().skillMap[x]) bad.push(`技能${x}@${s}`); });
    (b?.knowledge || []).forEach(kk => { if (!reg().knowMap[kk.id] && kk.id !== '官方模板原件') bad.push(`知识${kk.id}@${s}`); });
  }
  gates.push({ id: 'V4', name: '存在性', pass: !bad.length, detail: !bad.length ? '要素在册' : `不在册: ${bad.slice(0, 4).join(',')}` });
  const v5d: string[] = [];
  const pr = producerSeats(st);
  for (const x of sel) {
    const wd = reg().wfMap[x];
    if (wd?.dual) { const ms = tierModels(st.bind[x]); if (new Set(ms).size < ms.length || ms.length < 2) v5d.push(`${x}双签须两席且不同模型(R-U30)`); }
    if (wd?.qaGate) { const inter = [...new Set(st.bind[x]?.seats || [])].filter(p => pr.has(p)); if (inter.length) v5d.push(`${x}质检席与生产席重叠(R-U45):${inter.join(',')}`); }
  }
  gates.push({ id: 'V5', name: '异源纪律', pass: !v5d.length, detail: !v5d.length ? '闸门异源' : v5d.join(';') });
  const est = estimateWindow(st);
  let avail: number | null = null;
  if (st.params.deadline) {
    const d1 = new Date(st.params.deadline + 'T00:00:00');
    const d0 = new Date();
    if (!isNaN(d1.getTime())) avail = Math.max(0.5, ((d1.getTime() - d0.getTime()) / 3600000));
  }
  const v6 = !sel.length || avail == null || est.total_h <= avail;
  gates.push({ id: 'V6', name: '可行性', pass: v6, detail: `K19估窗${est.total_h}h${avail != null ? `≤死线${Math.round(avail)}h` : '(未设死线,仅估窗)'}` });
  const ok7 = !sel.length || (st.params.tables <= 200 || st.params.shards >= 3);
  gates.push({ id: 'V7', name: '齐套性', pass: ok7, detail: !sel.length ? '未选工序' : ok7 ? '模板随S8挂载;分片达标' : `${st.params.tables}表>200须分片≥3(现${st.params.shards})` });
  const rl = reg().redlines;
  const nOk = rl.filter(r => st.redlines[String(r.id)]).length;
  gates.push({ id: 'V8', name: '红线确认', pass: nOk === rl.length && sel.length > 0, detail: `${nOk}/${rl.length}已确认${sel.length ? '' : ';未选工序'}` });
  const passed = gates.filter(g => g.pass).length;
  return { gates, percent: Math.round((passed / gates.length) * 100), passed };
}

// ---------------- K19 估窗/基准带/沙盘 ----------------
export function estimateWindow(st: OrchState): Window {
  const { tables, dbs, shards } = st.params;
  const parallel = Math.max(1, new Set(st.stations.flatMap(s => st.bind[s]?.seats || [])).size);
  let rounds = 2 + dbs / 6;
  if (st.params.domain && st.params.domain !== '跨域') rounds *= 0.6;
  const base = st.stations.reduce((a, s) => a + wfInfo(st, s).duration_min, 0) / 60;
  const load = tables ? Math.max(1.0, tables / Math.max(1, shards) / 100) : 1.0;
  const flow = tables ? (tables * 4 / 60 * Math.sqrt(rounds)) / parallel : 0;
  return { rounds: Math.round(rounds * 10) / 10, parallel, total_h: Math.round((base * load + flow + 2) * 10) / 10 };
}

export function baselineBand(tables: number): Baseline {
  const K19_POINTS = reg().heuristics.k19Points;
  const n = K19_POINTS.length;
  const sx = K19_POINTS.reduce((a, p) => a + p[0], 0), sy = K19_POINTS.reduce((a, p) => a + p[1], 0);
  const sxx = K19_POINTS.reduce((a, p) => a + p[0] * p[0], 0), sxy = K19_POINTS.reduce((a, p) => a + p[0] * p[1], 0);
  const b = (n * sxy - sx * sy) / (n * sxx - sx * sx);
  const a0 = (sy - b * sx) / n;
  const fit = a0 + b * Math.max(tables, 1);
  const r = (x: number) => Math.round(x * 10) / 10;
  return { fit_h: r(fit), low_h: r(fit * 0.6), high_h: r(fit * 1.4), points: n };
}

export function simulate(st: OrchState): Sim {
  const est = estimateWindow(st);
  if (!st.stations.length) {
    return { events: [], problems: [], window: est, baseline: baselineBand(st.params.tables || 100), ok: false, blocked: false };
  }
  const events: SimEvent[] = [];
  let clock = 0;
  const load = st.params.tables ? Math.max(1.0, st.params.tables / Math.max(1, st.params.shards) / 100) : 1.0;
  for (const s of st.stations) {
    const w = wfInfo(st, s);
    const dur = (w.duration_min / 60) * load;
    events.push({ t: Math.round(clock * 10) / 10, station: s, name: w.name, dur_h: Math.round(dur * 10) / 10, seats: st.bind[s]?.seats || [], tier: st.bind[s]?.tier || '' });
    clock += dur;
  }
  events.push({ t: Math.round(clock * 10) / 10, station: 'DONE', name: '发布交付', dur_h: 2.0, seats: [reg().heuristics.defaultSeat], tier: '重' });
  const problems: Problem[] = [];
  const p = st.params;
  const addP = (id: string, level: 'red' | 'yellow', gate: string | null, title: string, ref: string, advice: string) => problems.push({ id, level, gate, title, ref, advice });
  if (p.tables > 200 && p.shards < 3) addP('P1', 'red', 'V7', `${p.tables}表>200未分片`, 'K19硬约束', '设分片 3');
  for (const s of st.stations) {
    const wd = reg().wfMap[s];
    if (wd?.dual) {
      const ms = tierModels(st.bind[s]);
      if (new Set(ms).size < ms.length || ms.length < 2) addP('P2', 'red', 'V5', `${s}双签同源/缺席，互证失效`, 'R-U30', '双签两席配不同档模型');
    }
    if (wd?.qaGate) {
      const inter = [...new Set(st.bind[s]?.seats || [])].filter(x => producerSeats(st).has(x));
      if (inter.length) addP('P3', 'red', 'V5', `质检席${inter.join(',')}兼任生产席`, 'R-U45', `换 ${s} 席位与生产面异源`);
    }
    if (wd?.finalManual && !(st.bind[s]?.rules || []).some(r => r.includes('T5'))) addP('P4', 'yellow', null, `${s}未显式设T5终审通道`, 'SP2(≤1‰)', `${s}规则含 T1-T6通道+T5终审人工`);
  }
  const assertSts = st.stations.filter(s => reg().wfMap[s]?.needAssert);
  if (assertSts.length >= 2 && new Set(assertSts.map(s => hasAssert(st.bind[s]))).size > 1) addP('P5', 'red', 'V2', `${assertSts.join('/')}断言绑定不一致，口径差事故重演风险`, 'MUL-129', '统一锚定断言库同版本');
  for (const s of st.stations) for (const kk of st.bind[s]?.knowledge || []) if (!kk.version) addP('P6', 'yellow', 'V3', `${s}知识${kk.id}无版本锚(快照时效)`, 'R-U8', '绑知识时带@版本');
  if (p.deadline) {
    const d1 = new Date(p.deadline + 'T00:00:00');
    if (!isNaN(d1.getTime())) {
      const avail = Math.max(0.5, (d1.getTime() - Date.now()) / 3600000);
      if (est.total_h > avail) addP('P7', 'yellow', 'V6', `估窗${est.total_h}h>死线余量${Math.round(avail)}h`, 'SP7死线收敛', '加分片/并行席或顺延死线');
    }
  }
  if (p.domain) for (const s of st.stations) {
    if (!reg().wfMap[s]?.wantsDomainPack) continue;
    if (!(st.bind[s]?.knowledge || []).some(x => x.id === 'domain-pack')) addP('P8', 'yellow', null, `域[${p.domain}]未挂域上下文包,起跑慢`, 'T09', `${s}绑知识 domain-pack`);
  }
  const baseline = baselineBand(p.tables || 100);
  if (p.tables && !(baseline.low_h <= est.total_h && est.total_h <= baseline.high_h)) addP('P9', 'yellow', 'V6', `估窗${est.total_h}h落在同类批实测带[${baseline.low_h}~${baseline.high_h}h]之外`, 'K19实测D1-D4', '复核分片/并行度,或以实测带为基准调整死线');
  const red = problems.filter(x => x.level === 'red');
  return { events, problems, window: est, baseline, ok: events.length > 1, blocked: red.length > 0 };
}

// ---------------- 资源重编排 ----------------
export function autoRebind(st: OrchState): [OrchState, string[]] {
  const ns: OrchState = JSON.parse(JSON.stringify(st));
  const diffs: string[] = [];
  for (const s of ns.stations) {
    if (!ns.bind[s]) ns.bind[s] = stationBind(s);
    const b = ns.bind[s];
    if (!(b.seats || []).length) { b.seats = [...(reg().wfMap[s]?.seats || [])]; diffs.push(`${s}补默认席:${b.seats.join(',')}`); }
    if (reg().wfMap[s]?.dual) {
      const mm = tierModels(b);
      if (new Set(mm).size < mm.length || mm.length < 2) { b.seats = [...(reg().wfMap[s]?.seats || [])]; diffs.push(`${s}复位双签席位组(异源):${b.seats.join(',')}`); }
    }
    const tiers = b.seats.filter(x => reg().seatMap[x]).map(x => reg().seatMap[x].tier);
    if (tiers.length) {
      const auto = [...new Set(tiers)].sort().join('×');
      if (b.tier !== auto) { diffs.push(`${s}模型档自动配:${b.tier || '?'}→${auto}`); b.tier = auto; }
    }
  }
  const d = ns.params.domain;
  if (d) for (const s of ns.stations) {
    if (!reg().wfMap[s]?.wantsDomainPack || !ns.bind[s]) continue;
    const k0 = (ns.bind[s].knowledge = ns.bind[s].knowledge || []);
    if (!k0.some(x => x.id === 'domain-pack')) { k0.push({ id: 'domain-pack', version: '内容寻址' }); diffs.push(`${s}自动挂域包[${d}]`); }
  }
  for (const s of ns.stations) {
    const anchor = reg().wfMap[s]?.assertAnchor;
    if (anchor && ns.bind[s]) {
      const b = ns.bind[s];
      if (!(b.knowledge || []).some(x => x.id === anchor.id)) { (b.knowledge = b.knowledge || []).push({ id: anchor.id, version: anchor.version }); diffs.push(`${s}统一锚定断言库${anchor.id}@${anchor.version.split('-')[0]}`); }
    }
  }
  return [ns, diffs];
}

// ---------------- 派发单/发布命令 ----------------
function tinyHash(s: string): string {
  let h1 = 0x811c9dc5, h2 = 0x01000193;
  for (let i = 0; i < s.length; i++) { h1 = (h1 ^ s.charCodeAt(i)) * 16777619 >>> 0; h2 = (h2 + s.charCodeAt(i) * (i + 7)) >>> 0; }
  return (h1.toString(16) + h2.toString(16)).padStart(12, '0').slice(0, 12);
}

export function buildManifest(st: OrchState) {
  const v = validate(st), est = estimateWindow(st);
  const lines = [
    `# 派发单 · ${st.task || '未命名任务'}`,
    `- 域:${st.params.domain || '未设'} ｜ 表数:${st.params.tables} ｜ 分片:${st.params.shards} ｜ 跨库:${st.params.dbs}`,
    `- 死线:${st.params.deadline || '未设'} ｜ K19估窗:${est.total_h}h(轮次${est.rounds}/并行${est.parallel}席)`,
    `- 验证:${v.percent}% (${v.passed}/8门) ｜ 规则锚:K16@commit ｜ 断言锚:K18@A0-20261110`,
    '', '| 工序 | 主责席 | 模型档 | 技能 | 知识@版本 | 规则 | 工具 | 产物 |', '|---|---|---|---|---|---|---|---|',
  ];
  for (const s of st.stations) {
    const b = st.bind[s] || ({} as Bind), w: WF = wfInfo(st, s);
    lines.push(`| ${s} ${w.name} | ${(b.seats || []).join(',') || '—'} | ${b.tier || ''} | ${(b.skills || []).join(',') || '—'} | ${(b.knowledge || []).map(k => `${k.id}@${k.version || '?'}`).join(';') || '—'} | ${(b.rules || []).join(';') || '—'} | ${(b.tools || []).join(',') || '—'} | ${w.outputs} |`);
  }
  const md = lines.join('\n');
  return { md, md5: tinyHash(md), json: { task: st.task, params: st.params, stations: st.stations, bind: st.bind } };
}

export function buildPublishCmds(st: OrchState): string[] {
  const cmds = [`multica issue create --title "[编排台] ${st.task}" --description "<派发单全文>" --priority high --output json  # ←取返回ID作 $PARENT`];
  st.stations.forEach((s, i) => {
    const b = st.bind[s] || ({} as Bind);
    const seg = `【${s} ${reg().wfMap[s]?.name || s}】席位:${(b.seats || []).join(',')}｜技能:${(b.skills || []).join(',') || '—'}｜知识:${(b.knowledge || []).map(k => `${k.id}@${k.version || '?'}`).join(';') || '—'}｜规则:${(b.rules || []).join(';') || '—'}｜模型档:${b.tier || ''}`;
    const due = st.params.deadline ? ` --due-date ${st.params.deadline}` : '';
    cmds.push(`multica issue create --title "${s} ${reg().wfMap[s]?.name || s} · ${st.task}" --description "${seg}" --assignee ${(b.seats || [reg().heuristics.defaultSeat])[0]} --parent $PARENT --stage ${i + 1}${due} --output json`);
  });
  return cmds;
}

// ---------------- 进度 ----------------
export function progress(st: OrchState): { resource: number; flow: number } {
  const sel = st.stations;
  if (!sel.length) return { resource: 0, flow: 0 };
  const dims = ['seats', 'skills', 'knowledge', 'rules', 'tier'];
  let filled = 0, total = 0;
  for (const s of sel) {
    const b = st.bind[s] || ({} as Bind);
    for (const d of dims) {
      let need = 1, got = 0;
      if (d === 'tier') { need = 1; got = b.tier ? 1 : 0; }
      else if (d === 'rules') { need = 1; got = (b.rules || []).length; }
      else if (d === 'knowledge') { need = (reg().wfMap[s]?.knowledge || []).length; got = (b.knowledge || []).filter(x => x.version).length; }
      else if (d === 'skills') { need = (reg().wfMap[s]?.skills || []).length; got = (b.skills || []).length; }
      else { need = Math.max(1, (reg().wfMap[s]?.seats || []).length); got = (b.seats || []).length; }
      if (need <= 0) continue;
      total += need; filled += Math.min(got, need);
    }
  }
  const flow = sel.filter(s => (st.bind[s]?.seats || []).length && (st.bind[s]?.rules || []).length).length / sel.length;
  return { resource: Math.round((filled / Math.max(total, 1)) * 100), flow: Math.round(flow * 100) };
}

// ---------------- 场景/沿袭 ----------------
export function scenarioMap(): Record<string, string[]> {
  const m: Record<string, string[]> = {};
  for (const s of reg().scenarios) m[s.name] = [...s.ids];
  return m;
}

export function ledgerKey(ws: string) { return `orch-console-ledgers-${ws}`; }
export function loadLedgers(ws: string): LedgerRec[] {
  try { return JSON.parse(localStorage.getItem(ledgerKey(ws)) || '[]'); } catch { return []; }
}
export function saveLedger(ws: string, rec: LedgerRec) {
  try {
    const xs = loadLedgers(ws);
    xs.unshift(rec);
    localStorage.setItem(ledgerKey(ws), JSON.stringify(xs.slice(0, 20)));
  } catch { /* 环境无localStorage时跳过持久化 */ }
}

// ---------------- 指令解析 ----------------
const RE = {
  task: /^(建任务|新建任务|新任务)/,
  taskName: /^(?:建任务|新建任务|新任务)\s+(\S+)/,
  nTable: /(\d+)\s*表/,
  nTable2: /表数\s*(\d+)/,
  nBare: /\s(\d{2,5})(?:\s|$)/,
  domain: /域\s*([一-龥]{2,6})/,
  add: /^(?:加工序|加|选工序)\s*(.+)$/,
  del: /^(?:减工序|减)\s*(.+)$/,
  seat: /^换席位\s*(S\d{1,2})\s*[=＝]\s*([\w,\-]+)$/,
  skill: /^绑技能\s*(S\d{1,2})\s*[=＝]\s*([\w,\-]+)$/,
  know: /^绑知识\s*(S\d{1,2})\s*[=＝]\s*(.+)$/,
  tables: /^设表数\s*(\d+)$/, shards: /^设分片\s*(\d+)$/, dbs: /^设跨库\s*(\d+)$/, deadline: /^设死线\s*(\d{4}-\d{2}-\d{2})$/,
  domainSet: /^设域\s*([一-龥]{2,4})$/,
  redlineN: /^确认红线\s*(\d)$/,
  scenario: /^场景\s*(挂载批|轻量批|全检)$/,
  inherit: /^沿袭\s*(\S+)$/,
};
export const QUICK = ['建任务 第3.0批 300表 域 跨域', '加工序 全部', '场景 挂载批', '场景 轻量批', '确认红线', '设分片 3', '设死线 2026-11-20', '跑沙盘', '查缺口', '生成派发单'];

export function cmd(st: OrchState, text: string, ws: string): string {
  const t = text.trim();
  if (RE.task.test(t)) {
    Object.assign(st, newState());
    const m = t.match(RE.taskName);
    st.task = m ? m[1] : '未命名任务';
    const mt = t.match(RE.nTable) || t.match(RE.nTable2) || t.match(RE.nBare);
    if (mt) st.params.tables = parseInt(mt[1], 10);
    const md = t.match(RE.domain);
    if (md && reg().domains.includes(md[1])) st.params.domain = md[1];
    else for (const d of reg().domains) if (t.includes(d)) { st.params.domain = d; break; }
    return `✅ 任务[${st.task}]已建(表${st.params.tables}/域${st.params.domain || '未设'})。下一步: \`加工序 全部\` 或 \`场景 挂载批\``;
  }
  if (/^(重置|清空)$/.test(t)) { Object.assign(st, newState()); return '🔄 已重置'; }
  let m: RegExpMatchArray | null;
  if ((m = t.match(RE.add))) {
    const ids = m[1].includes('全部') ? reg().workflows.map(w => w.id) : (m[1].match(/S\d{1,2}/g) || []);
    const add = ids.filter(s => reg().wfMap[s] && !st.stations.includes(s));
    st.stations.push(...add);
    for (const s of add) st.bind[s] = stationBind(s);
    normStations(st);
    return add.length ? `✅ 已加 ${add.length} 道: ${add.join(',')}（默认五件套已带入）` : '⚠ 无可加工序(编号 S0-S12)';
  }
  if ((m = t.match(RE.del))) {
    const ids = m[1].match(/S\d{1,2}/g) || [];
    st.stations = st.stations.filter(s => !ids.includes(s));
    ids.forEach(s => delete st.bind[s]);
    return `✅ 已减: ${ids.join(',')}`;
  }
  if ((m = t.match(RE.seat))) {
    const sid = m[1], seats = m[2].split(/[,，]/).filter(Boolean);
    const bad = seats.filter(x => !reg().seatMap[x]);
    if (bad.length) return `⚠ 席位不在册: ${bad.join(',')}。在册: ${Object.keys(reg().seatMap).join(',')}`;
    if (!st.bind[sid]) return `⚠ ${sid} 未选,先 \`加工序 ${sid}\``;
    st.bind[sid].seats = seats;
    const models = tierModels(st.bind[sid]);
    let note = `✅ ${sid} 席位=${seats.join(',')}(模型:${models.join(',') || '?'})`;
    if (new Set(models).size < models.length) note += ' ⚠ 同源组合!S6/S9 会触发 V5 异源门';
    return note;
  }
  if ((m = t.match(RE.skill))) {
    const sid = m[1], sk = m[2].split(/[,，]/).filter(Boolean);
    const bad = sk.filter(x => !reg().skillMap[x]);
    if (bad.length) return `⚠ 技能不在册: ${bad.join(',')}`;
    if (!st.bind[sid]) return `⚠ ${sid} 未选`;
    st.bind[sid].skills = sk;
    return `✅ ${sid} 技能=${sk.join(',')}`;
  }
  if ((m = t.match(RE.know))) {
    const sid = m[1];
    if (!st.bind[sid]) return `⚠ ${sid} 未选`;
    const kn: KRef[] = [];
    for (const part of m[2].split(/[,，]/)) {
      if (!part) continue;
      const [kid, ver] = part.split('@');
      kn.push({ id: kid.trim(), version: (ver || reg().knowMap[kid.trim()]?.version || '').trim() });
    }
    st.bind[sid].knowledge = kn;
    return `✅ ${sid} 知识=${kn.map(x => `${x.id}@${x.version}`).join(';')}`;
  }
  const setNum: [RegExp, keyof Params, 'int' | 'str'][] = [[RE.tables, 'tables', 'int'], [RE.shards, 'shards', 'int'], [RE.dbs, 'dbs', 'int'], [RE.deadline, 'deadline', 'str']];
  for (const [re, key, cast] of setNum) {
    if ((m = t.match(re as RegExp))) { (st.params as any)[key] = cast === 'int' ? parseInt(m[1], 10) : m[1]; return `✅ ${String(key)}=${m[1]}`; }
  }
  if ((m = t.match(RE.domainSet))) {
    if (!reg().domains.includes(m[1])) return `⚠ 域可选: ${reg().domains.join(',')}`;
    st.params.domain = m[1];
    return `✅ 域=${m[1]}(域包将随发布自动挂载)`;
  }
  if (t === '确认红线') { for (const r of reg().redlines) st.redlines[String(r.id)] = true; return `✅ ${reg().redlines.length}红线已全部确认`; }
  if ((m = t.match(RE.redlineN))) {
    st.redlines[m[1]] = true;
    const n = reg().redlines.filter(r => st.redlines[String(r.id)]).length;
    return `✅ 红线${m[1]}已确认(${n}/${reg().redlines.length})`;
  }
  if (t === '查状态' || t === '状态') {
    const v = validate(st), est = estimateWindow(st), p = st.params;
    return `📋 ${st.task || '(未建任务)'}｜工序${st.stations.length}道:${st.stations.join(',')}\n参数: 表${p.tables}/库${p.dbs}/分片${p.shards}/域${p.domain}/死线${p.deadline}\n验证: ${v.percent}%(${v.passed}/8)｜K19估窗${est.total_h}h`;
  }
  if (t === '查缺口' || t === '缺口') {
    const bad = validate(st).gates.filter(g => !g.pass);
    return bad.length ? bad.map(g => `❌${g.id} ${g.name}: ${g.detail}`).join('\n') : '全绿 ✅';
  }
  if (t === '跑验证' || t === '验证') {
    const v = validate(st);
    return `验证 ${v.percent}% (${v.passed}/8)\n` + v.gates.map(g => `${g.pass ? '✅' : '❌'} ${g.id} ${g.name}: ${g.detail}`).join('\n');
  }
  if ((m = t.match(RE.scenario))) {
    const sc = m[1];
    if (!st.task) st.task = '场景任务';
    st.stations = [...(scenarioMap()[sc] || [])];
    if (st.flow) st.flow = { ...st.flow, edges: [] }; // 工序集替换→连线退回自动脊柱
    st.bind = {};
    for (const s of st.stations) st.bind[s] = stationBind(s);
    return `✅ 场景[${sc}]已套用(替换工序集): ${st.stations.length}站(${st.stations.join(',')})\n按需改参数后 \`确认红线\` → \`跑沙盘\``;
  }
  if ((m = t.match(RE.inherit))) {
    const rec = loadLedgers(ws).find(r => (r.manifest.task || '').includes(m![1]));
    if (!rec) return `⚠ 本机台账中找不到含[${m[1]}]的发布记录(${loadLedgers(ws).length}条在档)`;
    const mf = rec.manifest;
    Object.assign(st, newState());
    st.task = `${mf.task}·沿袭`;
    st.stations = [...mf.stations];
    st.bind = JSON.parse(JSON.stringify(mf.bind));
    st.params = { ...mf.params };
    const v = validate(st);
    return `✅ 已沿袭[${mf.task}]终态编排: ${st.stations.length}站(派发单md5 ${rec.manifestMd5})\n当前验证 ${v.percent}%——红线需本轮重新确认: \`确认红线\``;
  }
  if (t === '资源重编排' || t === '重编排' || t === '自动补全') {
    const [, diffs] = autoRebind(st);
    return '♻ 资源重编排:\n' + (diffs.length ? diffs.join('\n') : '无差异(已齐)') + '\n(只补空缺/纠红线,不覆盖人工设定;发布时会再执行一次)';
  }
  const near = ['建任务', '加工序', '场景', '沿袭', '换席位', '绑技能', '绑知识', '设表数', '设域', '设分片', '设死线', '查缺口', '跑沙盘', '生成派发单', '确认红线', '发布'].filter(k => t && (k.includes(t.slice(0, 2)) || t.includes(k.slice(0, 2))));
  return `⚠ 未识别指令。试试: ${near.slice(0, 4).join(' / ') || '建任务 测试 300表 域 跨域'}\n点击下方快捷指令或输入 \`帮助\``;
}

// ---------------- v2.4: 固化三件套（发布快照 / DSL导入 / 沿袭） ----------------
const toolIdSet = () => new Set(reg().toolIds);

export function publish(st: OrchState): { ok: boolean; reason?: string; version?: number; dsl?: string; md5?: string } {
  const v = validate(st);
  if (!st.stations.length) return { ok: false, reason: '画布无工序' };
  if (v.percent < 100) {
    const bad = v.gates.filter(g => !g.pass);
    return { ok: false, reason: `八门未全绿(${v.percent}%): ${bad.map(g => `${g.id} ${g.name}`).join(';')}` };
  }
  const version = (st.pub?.version || 0) + 1;
  const at = new Date().toISOString();
  const snap = buildSnapshot(st, { version, at, status: 'published' }, { percent: v.percent, passed: v.passed });
  snap.meta.md5 = tinyHash(emitDsl(snap)); // 对 md5=null 的文本取指纹，再写入
  const dsl = emitDsl(snap);
  st.status = 'published';
  st.pub = { version, at, dsl, md5: snap.meta.md5 || '' };
  return { ok: true, version, dsl, md5: st.pub.md5 };
}

export function importFromDsl(st: OrchState, text: string): { ok: boolean; error?: string } {
  let d: WorkflowDsl;
  try { d = parseDsl(text); } catch (e) { return { ok: false, error: (e as Error).message }; }
  const customIds = new Set(d.custom.map(c => c.id));
  for (const s of d.stations) if (!reg().wfMap[s.id] && !customIds.has(s.id)) return { ok: false, error: `工序 ${s.id} 不在册(S0-S12)且不在自建工序表` };
  const bad: string[] = [];
  for (const [sid, b] of Object.entries(d.bind)) {
    (b.seats || []).forEach(x => { if (!reg().seatMap[x]) bad.push(`席位${x}@${sid}`); });
    (b.skills || []).forEach(x => { if (!reg().skillMap[x]) bad.push(`技能${x}@${sid}`); });
    (b.knowledge || []).forEach(k => { if (!reg().knowMap[k.id] && k.id !== '官方模板原件') bad.push(`知识${k.id}@${sid}`); });
    (b.tools || []).forEach(x => { if (!toolIdSet().has(x)) bad.push(`工具${x}@${sid}`); });
  }
  if (bad.length) return { ok: false, error: `资源不在册: ${bad.slice(0, 4).join(',')}` };
  st.task = d.meta.task;
  st.params = { ...d.params };
  st.redlines = { ...d.redlines };
  st.stations = d.stations.map(s => s.id);
  st.bind = JSON.parse(JSON.stringify(d.bind));
  st.custom = {};
  for (const c of d.custom) st.custom[c.id] = { ...c };            // v2.5: 自建工序随包恢复
  st.flow = d.flow ? { nodes: d.flow.nodes || {}, edges: d.flow.edges || [] } : null; // v3.1: 画布随包恢复
  st.meta = {};
  for (const s of d.stations) st.meta[s.id] = { name: s.name, outputs: s.outputs }; // v2.5: 名称/产物覆盖随包恢复
  for (const s of st.stations) if (!st.bind[s]) st.bind[s] = stationBind(s);
  st.status = 'draft'; st.pub = null;
  return { ok: true };
}

export function inheritLedger(st: OrchState, rec: LedgerRec): void {
  st.task = `${rec.manifest.task || '沿袭'}·沿袭`;
  st.stations = [...rec.manifest.stations];
  st.bind = JSON.parse(JSON.stringify(rec.manifest.bind));
  st.params = { ...rec.manifest.params };
  st.status = 'draft'; st.pub = null;
}

export const GATE_NAMES = GATE_DEFS;
export { tinyHash };
