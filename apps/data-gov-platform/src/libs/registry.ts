// registry.ts — 活动注册表（v3.0）：工序模板/五类资源/场景/红线/域全部数据化，百丽目录包=默认预装领域包
// 铁律：engine/copilot/Studio 一律经 reg() 取数，禁止直接 import elements（elements 只作为预装包数据源）
import { SEATS, SKILLS, KNOWS, TOOLS, MODELS, WORKFLOWS, REDLINES, DOMAINS } from './elements.ts';
import type { Seat, Skill, Know, Tool, WF } from './elements.ts';

export type Phase = 'produce' | 'qa' | 'other';
export interface WFDef extends WF {
  needAssert?: boolean;        // 该站出件须锚断言库（原 S8/S9）
  qaGate?: boolean;            // 质检闸：席位不得与生产面重叠（原 S9）
  wantsDomainPack?: boolean;   // 自动挂域上下文包（原 S0）
  finalManual?: boolean;       // 终审人工通道工序（原 S4，规则须含 T5）
  assertAnchor?: { id: string; version: string } | null; // 统一断言锚（原 S8/S9→K18）
  phase?: Phase;               // produce=生产面（qaGate 异源校验的对立面）
}
export type SeatDef = Seat; export type SkillDef = Skill; export type KnowDef = Know; export type ToolDef = Tool;
export type ModelDef = { id: string; tier: string; use: string };
export interface ScenarioDef { name: string; ids: string[] }
export interface RedlineDef { id: number; name: string; desc: string }
export interface Heuristics { defaultSeat: string; qaStations: string[]; k19Points: [number, number][] }
export interface RawRegistry {
  packName: string;
  workflows: WFDef[]; seats: SeatDef[]; skills: SkillDef[]; knows: KnowDef[]; tools: ToolDef[]; models: ModelDef[];
  scenarios: ScenarioDef[]; redlines: RedlineDef[]; domains: string[]; heuristics: Heuristics;
}
export interface Registry extends RawRegistry {
  wfMap: Record<string, WFDef>; seatMap: Record<string, SeatDef>; skillMap: Record<string, SkillDef>;
  knowMap: Record<string, KnowDef>; toolIds: string[]; knownKnows: string[];
}

export function buildRegistry(raw: RawRegistry): Registry {
  return {
    ...raw,
    wfMap: Object.fromEntries(raw.workflows.map(w => [w.id, w])),
    seatMap: Object.fromEntries(raw.seats.map(s => [s.id, s])),
    skillMap: Object.fromEntries(raw.skills.map(s => [s.id, s])),
    knowMap: Object.fromEntries(raw.knows.map(k => [k.id, k])),
    toolIds: raw.tools.map(t => t.id),
    knownKnows: [...raw.knows.map(k => k.id), '官方模板原件'],
  };
}

// ---------------- 百丽目录预装包（v2.x 行为的逐条等价快照） ----------------
export function bellePack(): Registry {
  const flag = (id: string): Partial<WFDef> => {
    const f: Partial<WFDef> = {};
    if (id === 'S8' || id === 'S9') { f.needAssert = true; f.assertAnchor = { id: 'K18', version: 'A0-20261110' }; }
    if (id === 'S9') f.qaGate = true;
    if (id === 'S0') f.wantsDomainPack = true;
    if (id === 'S4') f.finalManual = true;
    f.phase = id === 'S9' ? 'qa' : id === 'S11' || id === 'S12' ? 'other' : 'produce';
    return f;
  };
  const workflows: WFDef[] = WORKFLOWS.map(w => ({ ...w, ...flag(w.id) }));
  return buildRegistry({
    packName: '百丽数据目录重构包',
    workflows,
    seats: SEATS.map(s => ({ ...s })), skills: SKILLS.map(s => ({ ...s })), knows: KNOWS.map(k => ({ ...k })),
    tools: TOOLS.map(t => ({ ...t })), models: MODELS.map(m => ({ ...m })),
    scenarios: [
      { name: '挂载批', ids: ['S0', 'S1', 'S2', 'S3', 'S4', 'S5', 'S6', 'S7', 'S8', 'S9', 'S10'] },
      { name: '轻量批', ids: ['S1', 'S8', 'S9'] },
      { name: '全检', ids: WORKFLOWS.map(w => w.id) },
    ],
    redlines: REDLINES.map(r => ({ ...r })),
    domains: [...DOMAINS],
    heuristics: {
      defaultSeat: 'catalog-lead', qaStations: ['S9'],
      k19Points: [[76, 13.0], [72, 8.0], [292, 13.0], [224, 11.0]],
    },
  });
}

// ---------------- 活动注册表（懒初始化；无 localStorage 环境回退预装包） ----------------
let ACTIVE: Registry | null = null;
let WSKEY = 'default';
const KEY = () => `dgp-registry-${WSKEY}`;

export function initRegistry(ws?: string): Registry {
  WSKEY = ws || 'default';
  try {
    const raw = localStorage.getItem(KEY());
    if (raw) { ACTIVE = buildRegistry(JSON.parse(raw) as RawRegistry); return ACTIVE; }
  } catch { /* 无storage/坏数据→预装包 */ }
  ACTIVE = bellePack();
  return ACTIVE;
}
export function reg(): Registry { return ACTIVE || initRegistry(); }
export function persistRegistry() { try { localStorage.setItem(KEY(), JSON.stringify(rawOf(reg()))); } catch { /* */ } }
const rawOf = (r: Registry): RawRegistry => ({
  packName: r.packName, workflows: r.workflows, seats: r.seats, skills: r.skills, knows: r.knows, tools: r.tools,
  models: r.models, scenarios: r.scenarios, redlines: r.redlines, domains: r.domains, heuristics: r.heuristics,
});

// ---------------- CRUD（改完即重建派生映射+持久化，全 UI 即改即生效） ----------------
export function mutateReg(fn: (draft: RawRegistry) => void): Registry {
  const draft = rawOf(reg());
  fn(draft);
  ACTIVE = buildRegistry(draft);
  persistRegistry();
  return ACTIVE;
}
export const restorePack = (pack: 'belle' = 'belle') => { ACTIVE = bellePack(); persistRegistry(); return ACTIVE; };
export const exportPack = (): string => JSON.stringify(rawOf(reg()), null, 2);
export function importPack(json: string): { ok: boolean; error?: string } {
  try {
    const d = JSON.parse(json) as RawRegistry;
    if (!d || !Array.isArray(d.workflows) || !Array.isArray(d.seats)) return { ok: false, error: '包结构不完整（缺 workflows/seats）' };
    for (const w of d.workflows) {
      if (!w.id || !w.name) return { ok: false, error: `工序缺 id/name: ${JSON.stringify(w).slice(0, 40)}` };
      w.duration_min = Number(w.duration_min) || 30; w.tier = w.tier || '中';
      w.seats = w.seats || []; w.skills = w.skills || []; w.knowledge = w.knowledge || []; w.rules = w.rules || []; w.tools = w.tools || [];
    }
    d.skills = d.skills || []; d.knows = d.knows || []; d.tools = d.tools || []; d.models = d.models || [];
    d.scenarios = d.scenarios || []; d.redlines = d.redlines || []; d.domains = d.domains || [];
    d.heuristics = { defaultSeat: 'catalog-lead', qaStations: [], k19Points: [[76, 13], [72, 8], [292, 13], [224, 11]], ...(d.heuristics || {}) };
    ACTIVE = buildRegistry(d);
    persistRegistry();
    return { ok: true };
  } catch (e) { return { ok: false, error: (e as Error).message }; }
}
