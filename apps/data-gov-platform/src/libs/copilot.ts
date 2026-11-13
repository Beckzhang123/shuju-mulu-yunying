// copilot.ts — AI 共创副驾（v2.4）：PlanStep 中间表示 × 双模大脑（RuleBrain 默认 / LLMBrain 可配）
// 铁律：大脑只转译不决策——一切 steps 落画布前必经人确认（diff 预览），publish/ask 必经决策卡
import { reg } from './registry.ts';
import { loadLedgers, stationBind, validate, wfInfo, scenarioMap } from './engine.ts';
import type { OrchState, PendingCard } from './engine.ts';

export type Slot = 'seat' | 'skill' | 'know' | 'tool';
export type PlanStep =
  | { kind: 'setTask'; task?: string; tables?: number; domain?: string; deadline?: string; shards?: number }
  | { kind: 'addStation'; ids: string[] }
  | { kind: 'delStation'; ids: string[] }
  | { kind: 'bind'; sid: string; slot: Slot; assetId: string }
  | { kind: 'unbind'; sid: string; slot: Slot; assetId?: string }
  | { kind: 'setTier'; sid: string; tier: '重' | '中' | '省' }
  | { kind: 'applyScenario'; name: string }
  | { kind: 'simulate' }
  | { kind: 'publish' }
  | { kind: 'inherit'; key: string }
  | { kind: 'ask'; card: PendingCard };

export interface BrainCtx { st: OrchState; ws: string; mode: 'plan' | 'build'; selSid?: string | null }
export interface BrainReply {
  mode: 'plan' | 'build'; steps: PlanStep[]; summary: string;
  brain: 'rule' | 'llm'; confidence: number; warnings: string[]; fallbackNote?: string;
}

let seq = 0;
const now = () => new Date().toISOString();
export function askCard(title: string, options: string[], body?: string, source: PendingCard['source'] = 'copilot'): PendingCard {
  return {
    id: `c-${Date.now().toString(36)}-${seq++}`,
    title, body: body || '', source, createdAt: now(),
    schema: { kind: 'choice', options: options.map(o => ({ label: o, value: o })), allowCustom: true },
  };
}

// ---------------- 注册表解析 ----------------
const TOOL_IDS = () => new Set(reg().toolIds);
function resolveWfs(tok: string): { ids: string[]; conf: number } | { ambiguous: string[] } {
  const t = tok.trim();
  if (!t) return { ids: [], conf: 0.5 };
  if (t === '全部' || t === '所有') return { ids: reg().workflows.map(w => w.id), conf: 0.95 };
  const ids = t.match(/S\d{1,2}/g);
  if (ids && ids.length && ids.join('') === t.replace(/[\s,，、和跟]/g, '')) return { ids: ids.filter(x => reg().wfMap[x]), conf: 0.95 };
  const exact = reg().workflows.filter(w => w.name === t);
  if (exact.length === 1) return { ids: [exact[0].id], conf: 0.9 };
  const fuzzy = reg().workflows.filter(w => w.name.includes(t) || t.includes(w.name));
  if (fuzzy.length === 1) return { ids: [fuzzy[0].id], conf: 0.75 };
  if (fuzzy.length > 1) return { ambiguous: fuzzy.map(w => `${w.id} ${w.name}`) };
  return { ids: [], conf: 0.5 };
}
function resolveAsset(slot: Slot, tok: string): { assetId: string; conf: number } | null {
  const t = tok.trim().replace(/^(一个|这个|那个)\s*/, '');
  if (slot === 'seat') {
    if (reg().seatMap[t]) return { assetId: t, conf: 0.95 };
    const hit = reg().seats.filter(s => s.name.includes(t) || t.includes(s.name));
    if (hit.length === 1) return { assetId: hit[0].id, conf: 0.75 };
  }
  if (slot === 'skill') {
    if (reg().skillMap[t]) return { assetId: t, conf: 0.95 };
    const hit = reg().skills.filter(s => s.name === t);
    if (hit.length === 1) return { assetId: hit[0].id, conf: 0.9 };
    const fz = reg().skills.filter(s => s.name.includes(t) || t.includes(s.name));
    if (fz.length === 1) return { assetId: fz[0].id, conf: 0.75 };
  }
  if (slot === 'know') {
    if (reg().knowMap[t]) return { assetId: t, conf: 0.95 };
    const fz = reg().knows.filter(s => s.name.includes(t) || s.id === t);
    if (fz.length === 1) return { assetId: fz[0].id, conf: 0.75 };
  }
  if (slot === 'tool') {
    if (TOOL_IDS().has(t)) return { assetId: t, conf: 0.95 };
    const fz = reg().tools.filter(s => s.name.includes(t) || t.includes(s.name) || s.id === t);
    if (fz.length === 1) return { assetId: fz[0].id, conf: 0.75 };
  }
  return null;
}
function inferAssetAny(tok: string): { slot: Slot; assetId: string; conf: number } | null {
  for (const slot of ['skill', 'seat', 'know', 'tool'] as Slot[]) {
    const r = resolveAsset(slot, tok);
    if (r) return { slot, assetId: r.assetId, conf: Math.min(r.conf, 0.7) };
  }
  return null;
}
function paramsFrom(t: string): { tables?: number; domain?: string; deadline?: string; shards?: number } {
  const o: { tables?: number; domain?: string; deadline?: string; shards?: number } = {};
  const mt = t.match(/(\d+)\s*表/) || t.match(/表数\s*(\d+)/); if (mt) o.tables = parseInt(mt[1], 10);
  const ms = t.match(/分片\s*(\d+)/); if (ms) o.shards = parseInt(ms[1], 10);
  const md = t.match(/死线\s*(\d{4}-\d{2}-\d{2})/); if (md) o.deadline = md[1];
  const dm = t.match(/域\s*([一-龥]{2,6})/);
  if (dm && reg().domains.includes(dm[1])) o.domain = dm[1];
  else for (const d of reg().domains) if (t.includes(d)) { o.domain = d; break; }
  return o;
}

// ---------------- RuleBrain：确定性指令文法转译 ----------------
export function ruleTranslate(text: string, ctx: BrainCtx): BrainReply {
  const t = text.trim();
  const planTone = ctx.mode === 'plan' || /^(规划|计划|方案|思路|怎么做|先看看)/.test(t);
  const done = (steps: PlanStep[], summary: string, confidence = 0.95, warnings: string[] = []): BrainReply =>
    ({ mode: planTone ? 'plan' : 'build', steps, summary, brain: 'rule', confidence, warnings });

  if (/^(帮助|help|你能做什么|\?|？)/.test(t)) {
    return done([], '我是编排副驾，只转译不决策。可说：\n· 建任务 第9批 300表 域 跨域 死线 2026-11-20\n· 加工序 S3 S4 ｜ 场景 挂载批\n· 给S6绑技能 实体合并 ｜ S6换重档\n· 跑沙盘 ｜ 查缺口 ｜ 发布 ｜ 沿袭 3.0', 0.95);
  }
  // 任务/参数
  let m: RegExpMatchArray | null;
  if ((m = t.match(/^(?:建|新建|创建|新)(?:个)?任务\s*(.*)$/)) || (m = t.match(/^任务名?\s*[:：]?\s*(\S+)\s*(.*)$/))) {
    const rest = m[1] || '';
    const nameTok = rest.split(/\s+/).find(x => !/^\d+表$|表数|域|死线|分片/.test(x) && !/\d{4}-\d{2}-\d{2}/.test(x));
    const steps: PlanStep[] = [{ kind: 'setTask', task: nameTok || '未命名任务', ...paramsFrom(rest) }];
    return done(steps, `任务草稿：${nameTok || '未命名'}${rest ? '（参数已提取）' : ''}`);
  }
  if ((m = t.match(/^(?:设)?(表数|分片|死线)/))) {
    const o = paramsFrom(t);
    if (Object.keys(o).length) return done([{ kind: 'setTask', ...o }], `参数更新：${Object.entries(o).map(([k, v]) => `${k}=${v}`).join(' ')}`);
  }
  // 场景
  if ((m = t.match(/场景\s*(挂载批|轻量批|全检)/))) {
    return done([{ kind: 'applyScenario', name: m[1] }], `套用场景[${m[1]}]（${(scenarioMap()[m[1]] || []).length}站，将替换工序集并带入默认五件套）`);
  }
  // 沿袭
  if ((m = t.match(/沿袭\s*(\S+)/))) {
    return done([{ kind: 'inherit', key: m[1] }], `沿袭台账含“${m[1]}”的发布终态为新草稿`);
  }
  // 加工序
  if ((m = t.match(/^(?:加|增加|添加|补|建)(?:上|个)?(?:工序|站点|工位|站)?\s*(.+)$/)) && !/技能|席位|知识|工具/.test(m[1])) {
    const r = resolveWfs(m[1]);
    if ('ambiguous' in r) return done([{ kind: 'ask', card: askCard(`“${m[1]}”匹配多道工序，选哪个？`, r.ambiguous) }], '需要澄清', 0.5);
    if (!r.ids.length) return done([{ kind: 'ask', card: askCard('未识别到工序', ['挂载批（S0-S10）', '轻量批', '列出全部工序']) }], '需要澄清', 0.5);
    return done([{ kind: 'addStation', ids: r.ids }], `加 ${r.ids.length} 道工序（默认五件套自动带入）`, r.conf);
  }
  // 减工序
  if ((m = t.match(/^(?:减|删|去掉|移除)(?:掉)?(?:工序|站点|工位|站)?\s*(.+)$/))) {
    const r = resolveWfs(m[1]);
    if ('ambiguous' in r) return done([{ kind: 'ask', card: askCard(`“${m[1]}”匹配多道工序，删哪个？`, r.ambiguous) }], '需要澄清', 0.5);
    if (!r.ids.length) return done([{ kind: 'ask', card: askCard('要删哪道工序？（画布内编号 S0-S12）', ['列出画布工序']) }], '需要澄清', 0.5);
    return done([{ kind: 'delStation', ids: r.ids }], `删 ${r.ids.length} 道工序`, r.conf);
  }
  // 换档
  if ((m = t.match(/(?:给)?(S\d{1,2})(?:号?站)?(?:的)?(?:模型?档|档位)?(?:换|设|用|调)(?:成|为|到)?(重|中|省)档?/)) || (m = t.match(/(?:给)?(S\d{1,2})(?:站)?\s*(重|中|省)档/))) {
    return done([{ kind: 'setTier', sid: m[1], tier: m[2] as '重' | '中' | '省' }], `${m[1]} 模型档 → ${m[2]}`);
  }
  // 绑定：给S6绑技能 X ／ 把X绑到S6
  const bindA = t.match(/(?:给)?(S\d{1,2})(?:号?站)?\s*(?:绑|挂|配|安|加)(?:上|个)?(.+?)(?:到本站)?$/);
  const bindB = t.match(/(?:把|将)\s*(.+?)\s*(?:绑|挂|配)\s*(?:到|进|给)\s*(?:了)?(S\d{1,2})/);
  if (bindA || bindB) {
    const sid = bindA ? bindA[1] : bindB![2];
    const assetTok = bindA ? bindA[2] : bindB![1];
    let slot: Slot | null = null;
    if (/席|专家|助理/.test(assetTok)) slot = 'seat';
    else if (/技能/.test(assetTok)) slot = 'skill';
    else if (/知识|词根|词典|断言/.test(assetTok)) slot = 'know';
    else if (/工具/.test(assetTok)) slot = 'tool';
    const clean = assetTok.replace(/席位|席|技能|知识|工具|一个|这个/g, '').trim();
    const hit = slot ? resolveAsset(slot, clean) : inferAssetAny(clean);
    if (!hit) return done([{ kind: 'ask', card: askCard(`“${clean}”没对上注册表`, ['列出可用席位', '列出可用技能', '列出知识库', '列出工具']) }], '需要澄清', 0.5);
    const useSlot: Slot = slot ?? hit.slot;
    return done([{ kind: 'bind', sid, slot: useSlot, assetId: hit.assetId }], `${sid} 绑${({ seat: '席位', skill: '技能', know: '知识', tool: '工具' } as Record<Slot, string>)[useSlot]} ${hit.assetId}`, hit.conf);
  }
  // 解绑
  if ((m = t.match(/(?:解绑|卸下)(S\d{1,2})的?(席位|技能|知识|工具)?\s*(.+)?$/))) {
    const slotMap: Record<string, Slot> = { 席位: 'seat', 席: 'seat', 技能: 'skill', 知识: 'know', 工具: 'tool' };
    const slot = m[2] ? slotMap[m[2]] : undefined;
    const assetId = m[3]?.trim();
    if (slot && !assetId) return done([{ kind: 'unbind', sid: m[1], slot }], `${m[1]} 解绑全部${m[2]}`, 0.9);
    if (slot && assetId) {
      const hit = resolveAsset(slot, assetId);
      if (hit) return done([{ kind: 'unbind', sid: m[1], slot, assetId: hit.assetId }], `${m[1]} 解绑${m[2]} ${hit.assetId}`);
    }
    return done([{ kind: 'ask', card: askCard(`解绑 ${m[1]} 的什么？`, ['解绑全部席位', '解绑全部技能', '解绑全部知识', '解绑全部工具']) }], '需要澄清', 0.5);
  }
  // 沙盘/发布/查询
  if (/沙盘|模拟|试运行|跑一遍|跑一次/.test(t)) return done([{ kind: 'simulate' }], '运行沙盘（结果将按站点回流）');
  if (/发布|上线/.test(t)) return done([{ kind: 'publish' }], '起草发布——须过八门并经评审卡确认（发布≠绑定，落地仍走五步防线）');
  if (/^(查|看)?(状态|缺口|验证)/.test(t)) {
    const v = validate(ctx.st);
    const bad = v.gates.filter(g => !g.pass);
    return done([], `${ctx.st.task || '(未建任务)'} ｜ ${v.percent}%(${v.passed}/8)\n` + (bad.length ? bad.map(g => `❌${g.id} ${g.name}: ${g.detail}`).join('\n') : '全绿 ✅'));
  }
  // 缺省：低置信澄清卡
  const tips = ['建任务 第9批 300表 域 跨域', '场景 挂载批', '给S6绑技能 实体合并', '跑沙盘', '发布'].filter(x => x.slice(0, 2).split('').some(c => t.includes(c)));
  return done([{ kind: 'ask', card: askCard('没听懂——想做什么？', (tips.length ? tips.slice(0, 3) : ['建任务', '加工序', '跑沙盘'])) }], '低置信，转决策卡由人定', 0.5);
}
// ---------------- 平台错误疫苗（A4） ----------------
export function vaccines(st: OrchState, steps: PlanStep[]): string[] {
  const w: string[] = [];
  const tables = Math.max(st.params?.tables || 0, ...steps.map(s => (s.kind === 'setTask' && s.tables) || 0));
  for (const s of steps) {
    if (s.kind === 'bind' && s.slot === 'tool') {
      const cur = st.bind[s.sid]?.tools?.length || 0;
      if (cur >= 3) w.push(`⚠工具疫苗: ${s.sid} 已挂 ${cur} 件工具，再加易过载（KISS）`);
    }
    if (s.kind === 'setTier' && s.tier === '省' && (s.sid === 'S6' || s.sid === 'S9')) w.push(`⚠档位疫苗: ${s.sid} 是双签闸门站，不宜省档（R-U30）`);
    if (s.kind === 'bind' && s.slot === 'seat' && reg().wfMap[s.sid]?.qaGate) {
      const producers = new Set<string>();
      for (const x of st.stations) if (reg().wfMap[x]?.phase === 'produce') (st.bind[x]?.seats || []).forEach(p => producers.add(p));
      if (producers.has(s.assetId)) w.push(`⚠异源疫苗: ${s.assetId} 兼任生产面，不可再任 ${s.sid} 质检（R-U45）`);
    }
  }
  const hasQa = st.stations.some(x => reg().wfMap[x]?.qaGate) || steps.some(s => s.kind === 'addStation' && s.ids.some(i => reg().wfMap[i]?.qaGate)) || steps.some(s => s.kind === 'applyScenario' && (scenarioMap()[s.name] || []).some(i => reg().wfMap[i]?.qaGate));
  if (tables > 200 && st.stations.length > 0 && !hasQa) w.push(`⚠质检疫苗: ${tables}表>200，工序集建议含质检闸站（K19）`);
  return w;
}

// ---------------- parse-validate 流水线（A3） ----------------
export function parseValidate(steps: PlanStep[], ctx: BrainCtx): string[] {
  const errs: string[] = [];
  const avail = new Set(ctx.st.stations);
  const regOf = (slot: Slot, id: string): boolean =>
    slot === 'seat' ? !!reg().seatMap[id] : slot === 'skill' ? !!reg().skillMap[id] : slot === 'know' ? !!reg().knowMap[id] || id === '官方模板原件' : TOOL_IDS().has(id);
  steps.forEach((s, i) => {
    const at = `第${i + 1}步`;
    if (s.kind === 'addStation') {
      const bad = s.ids.filter(x => !reg().wfMap[x] && !ctx.st.custom?.[x]); if (bad.length) errs.push(`${at}: 工序不在册(且非自建) ${bad.join(',')}`);
      s.ids.forEach(x => avail.add(x));
    } else if (s.kind === 'bind' || s.kind === 'unbind' || s.kind === 'setTier') {
      if (!avail.has(s.sid)) errs.push(`${at}: ${s.sid} 不在画布`);
      if (s.kind === 'bind' && !regOf(s.slot, s.assetId)) errs.push(`${at}: 资源不在册 ${s.assetId}(${s.slot})`);
    } else if (s.kind === 'applyScenario' && !scenarioMap()[s.name]) errs.push(`${at}: 场景不存在 ${s.name}`);
    else if (s.kind === 'inherit' && !s.key) errs.push(`${at}: 沿袭关键词为空`);
    else if (s.kind === 'setTask' && s.domain && !reg().domains.includes(s.domain)) errs.push(`${at}: 域不在册 ${s.domain}`);
  });
  return errs;
}

// ---------------- 应用计划（mutate st，不 commit——由 UI 包一次快照） ----------------
export interface ApplyResult { applied: string[]; deferred: { step: PlanStep; reason: string }[] }
export function applySteps(st: OrchState, steps: PlanStep[], ws: string): ApplyResult {
  const applied: string[] = [];
  const deferred: ApplyResult['deferred'] = [];
  const ensureBind = (sid: string) => st.bind[sid] || (st.bind[sid] = stationBind(sid));
  for (const s of steps) {
    switch (s.kind) {
      case 'setTask': {
        if (s.task !== undefined) st.task = s.task;
        if (s.tables !== undefined) st.params.tables = s.tables;
        if (s.domain !== undefined) st.params.domain = s.domain;
        if (s.deadline !== undefined) st.params.deadline = s.deadline;
        if (s.shards !== undefined) st.params.shards = s.shards;
        applied.push(`~ 任务参数 ${s.task || ''}${s.tables ? ` 表${s.tables}` : ''}${s.domain ? ` 域${s.domain}` : ''}`);
        break;
      }
      case 'addStation': {
        const add = s.ids.filter(x => (reg().wfMap[x] || ctx.st.custom?.[x]) && !st.stations.includes(x));
        st.stations.push(...add); // v2.5: 不再按注册表强排序——插入顺序=流程顺序，重排在流程编排模块做
        for (const x of add) ensureBind(x);
        if (add.length) applied.push(`+ 建站 ${add.map(x => `${x} ${wfInfo(st, x).name}`).join('、')}`);
        st.status = 'draft';
        break;
      }
      case 'delStation': {
        st.stations = st.stations.filter(x => !s.ids.includes(x));
        s.ids.forEach(x => delete st.bind[x]);
        applied.push(`- 删站 ${s.ids.join(',')}`); st.status = 'draft';
        break;
      }
      case 'bind': {
        if (!st.stations.includes(s.sid)) { deferred.push({ step: s, reason: `${s.sid} 不在画布` }); break; }
        const b = ensureBind(s.sid);
        if (s.slot === 'seat' && !b.seats.includes(s.assetId)) {
          b.seats.push(s.assetId);
          b.tier = b.seats.map(x => reg().seatMap[x]?.tier).filter(Boolean).join('×') || b.tier;
        }
        if (s.slot === 'skill' && !b.skills.includes(s.assetId)) b.skills.push(s.assetId);
        if (s.slot === 'know' && !b.knowledge.some(k => k.id === s.assetId)) b.knowledge.push({ id: s.assetId, version: reg().knowMap[s.assetId]?.version || '' });
        if (s.slot === 'tool' && !b.tools.includes(s.assetId)) b.tools.push(s.assetId);
        applied.push(`~ ${s.sid} 绑${({ seat: '席位', skill: '技能', know: '知识', tool: '工具' } as Record<Slot, string>)[s.slot]} ${s.assetId}`); st.status = 'draft';
        break;
      }
      case 'unbind': {
        const b = st.bind[s.sid];
        if (!b) { deferred.push({ step: s, reason: `${s.sid} 无绑定` }); break; }
        if (s.slot === 'seat') { b.seats = s.assetId ? b.seats.filter(x => x !== s.assetId) : []; b.tier = b.seats.map(x => reg().seatMap[x]?.tier).filter(Boolean).join('×'); }
        if (s.slot === 'skill') b.skills = s.assetId ? b.skills.filter(x => x !== s.assetId) : [];
        if (s.slot === 'know') b.knowledge = s.assetId ? b.knowledge.filter(k => k.id !== s.assetId) : [];
        if (s.slot === 'tool') b.tools = s.assetId ? b.tools.filter(x => x !== s.assetId) : [];
        applied.push(`~ ${s.sid} 解绑${s.assetId || '全部'}`); st.status = 'draft';
        break;
      }
      case 'setTier': {
        const b = ensureBind(s.sid); b.tier = s.tier;
        applied.push(`~ ${s.sid} 档位→${s.tier}`); st.status = 'draft';
        break;
      }
      case 'applyScenario': {
        st.stations = [...(scenarioMap()[s.name] || [])]; st.bind = {};
        if (st.flow) st.flow = { ...st.flow, edges: [] }; // 工序集替换→连线退回自动脊柱
        for (const x of st.stations) ensureBind(x);
        applied.push(`↻ 场景[${s.name}] ${st.stations.length}站`); st.status = 'draft';
        break;
      }
      case 'inherit': {
        const rec = loadLedgers(ws).find(r => (r.manifest.task || '').includes(s.key));
        if (!rec) { deferred.push({ step: s, reason: `台账无含“${s.key}”的记录` }); break; }
        st.task = `${rec.manifest.task}·沿袭`;
        st.stations = [...rec.manifest.stations];
        st.bind = JSON.parse(JSON.stringify(rec.manifest.bind));
        st.params = { ...rec.manifest.params };
        st.status = 'draft'; st.pub = null;
        applied.push(`⧉ 沿袭[${rec.manifest.task}] ${st.stations.length}站`);
        break;
      }
      case 'simulate': deferred.push({ step: s, reason: 'run' }); break;
      case 'publish': deferred.push({ step: s, reason: 'needsApproval' }); break;
      case 'ask': deferred.push({ step: s, reason: 'card' }); break;
    }
  }
  return { applied, deferred };
}

// ---------------- diff 文本（供预览浮层） ----------------
export function stepsToLines(steps: PlanStep[]): string[] {
  return steps.map(s => {
    switch (s.kind) {
      case 'setTask': return `~ 任务参数 ${s.task || ''}${s.tables ? ` 表${s.tables}` : ''}${s.domain ? ` 域${s.domain}` : ''}${s.deadline ? ` 死线${s.deadline}` : ''}`;
      case 'addStation': return `+ 建站 ${s.ids.join('、')}（默认五件套）`;
      case 'delStation': return `- 删站 ${s.ids.join('、')}`;
      case 'bind': return `~ ${s.sid} 绑${({ seat: '席位', skill: '技能', know: '知识', tool: '工具' } as Record<Slot, string>)[s.slot]} ${s.assetId}`;
      case 'unbind': return `~ ${s.sid} 解绑${s.assetId || '全部'}`;
      case 'setTier': return `~ ${s.sid} 档位→${s.tier}`;
      case 'applyScenario': return `↻ 套用场景 ${s.name}`;
      case 'simulate': return '▶ 运行沙盘';
      case 'publish': return '🧀 发布（需评审卡确认）';
      case 'inherit': return `⧉ 沿袭 ${s.key}`;
      case 'ask': return `❓ 决策卡：${s.card.title}`;
    }
  });
}

// ---------------- LLMBrain：网关适配（OpenAI 兼容 /chat/completions） ----------------
export interface BrainCfg { endpoint: string; apiKey: string; model: string }
export function loadCfg(ws: string): BrainCfg {
  try { return { endpoint: '', apiKey: '', model: '', ...JSON.parse(localStorage.getItem(`dgp-copilot-cfg-${ws}`) || '{}') }; } catch { return { endpoint: '', apiKey: '', model: '' }; }
}
export function saveCfg(ws: string, cfg: BrainCfg) {
  try { localStorage.setItem(`dgp-copilot-cfg-${ws}`, JSON.stringify(cfg)); } catch { /* */ }
}
export const maskKey = (k: string) => (!k ? '' : `${k.slice(0, 3)}****${k.slice(-4)}`);

function sysPrompt(ctx: BrainCtx): string {
  const st = ctx.st;
  const bindDig = st.stations.map(s => `${s}:${(st.bind[s]?.seats || []).join('/')}|${st.bind[s]?.tier || ''}`).join(' ');
  return [
    '你是"数据工作台·任务中心"的编排副驾，只把自然语言转译为PlanStep计划（只转译不决策，绝不直接改状态）。',
    '## 输出契约：仅输出一个JSON对象 {"mode":"plan"或"build","steps":[...],"summary":"一句话中文"}，不要输出其他文字。',
    '## PlanStep 种类：',
    '{"kind":"setTask","task":"...","tables":300,"domain":"跨域","deadline":"2026-11-20","shards":3}(字段均可省)',
    '{"kind":"addStation","ids":["S3","S4"]} {"kind":"delStation","ids":["S7"]}',
    '{"kind":"bind","sid":"S6","slot":"seat|skill|know|tool","assetId":"..."} {"kind":"unbind",...} {"kind":"setTier","sid":"S6","tier":"重|中|省"}',
    '{"kind":"applyScenario","name":"挂载批|轻量批|全检"} {"kind":"simulate"} {"kind":"publish"} {"kind":"inherit","key":"关键词"}',
    `## 注册表（包:${reg().packName}）：工序 ${reg().workflows.map(w => `${w.id}${w.name}`).join('；')}；席位 ${reg().seats.map(s => s.id).join(',')}；技能 ${reg().skills.map(s => s.id).join(',')}；知识 ${reg().knows.map(k => k.id).join(',')}；工具 ${reg().tools.map(t => t.id).join(',')}`,
    `## 当前画布：task=${st.task || '无'}；stations=[${st.stations.join(',')}]；bind=${bindDig || '空'}`,
    '## 平台疫苗（违反时调整step并在summary说明）：某站已挂≥3件工具则不再追加工具；S6/S9双签站不得设"省"档；表数>200时工序集必须含S9。',
    '## 语气规则：用户只要规划/方案/怎么做→mode=plan（只给步骤清单）；明确指令→mode=build。资源一律用注册表ID。',
  ].join('\n');
}

export async function llmTranslate(text: string, ctx: BrainCtx, cfg: BrainCfg): Promise<BrainReply> {
  const call = async (msgs: { role: string; content: string }[]): Promise<string> => {
    const res = await fetch(cfg.endpoint, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', ...(cfg.apiKey ? { Authorization: `Bearer ${cfg.apiKey}` } : {}) },
      body: JSON.stringify({ model: cfg.model || 'default', temperature: 0.2, max_tokens: 8000, messages: msgs }),
    });
    if (!res.ok) throw new Error(`网关HTTP ${res.status}`);
    const data = await res.json();
    const c = data?.choices?.[0]?.message?.content ?? data?.content;
    if (typeof c !== 'string' || !c.trim()) throw new Error('网关返回为空');
    return c;
  };
  const parseReply = (raw: string): BrainReply => {
    const m = raw.match(/\{[\s\S]*\}/);
    if (!m) throw new Error('返回不含JSON对象');
    const o = JSON.parse(m[0]);
    if (!Array.isArray(o.steps)) throw new Error('steps不是数组');
    const steps = o.steps as PlanStep[];
    const errs = parseValidate(steps, ctx);
    if (errs.length) throw new Error(`校验失败: ${errs.join(';')}`);
    return {
      mode: ctx.mode === 'plan' ? 'plan' : o.mode === 'plan' ? 'plan' : 'build',
      steps, summary: String(o.summary || ''), brain: 'llm', confidence: 0.9, warnings: vaccines(ctx.st, steps),
    };
  };
  const sys = sysPrompt(ctx);
  try {
    return parseReply(await call([{ role: 'system', content: sys }, { role: 'user', content: text }]));
  } catch (e1) {
    // 带错误重试一次（parse-validate 闭环）
    const second = await call([
      { role: 'system', content: sys },
      { role: 'user', content: text },
      { role: 'assistant', content: '（上次输出不合格）' },
      { role: 'user', content: `上次错误: ${(e1 as Error).message}。请严格按输出契约重给JSON。` },
    ]);
    return parseReply(second);
  }
}

// ---------------- 统一入口（双模 + 自动回退） ----------------
export async function translate(text: string, ctx: BrainCtx, cfg: BrainCfg | null): Promise<BrainReply> {
  if (cfg && cfg.endpoint) {
    try { return await llmTranslate(text, ctx, cfg); }
    catch (e) {
      const r = ruleTranslate(text, ctx);
      r.fallbackNote = `LLM大脑不可用（${(e as Error).message}），已回退内置转译器`;
      return r;
    }
  }
  return ruleTranslate(text, ctx);
}

// ---------------- v2.5.2: 宿主AI代驾（外部对话大脑+本地执行API；免key免CORS） ----------------
// 背景：百丽网关 llm-gateway.belle.net.cn 服务端200但无CORS头（OPTIONS 404/POST无ACAO），浏览器直连必被拦；
// knodo平台无补全API。故走 n8n MCP构建器同款路线：提示词交给宿主AI（平台glm-5.3），JSON贴回走同一校验流水线。
export function buildHostPrompt(text: string, ctx: BrainCtx): string {
  return sysPrompt(ctx) + '\n\n## 用户原话\n' + text + '\n\n（你是宿主AI代驾：按输出契约只输出一个JSON对象，不要输出其他文字）';
}
export function parseHostJson(raw: string, ctx: BrainCtx): BrainReply {
  const m = raw.match(/\{[\s\S]*\}/);
  if (!m) throw new Error('粘贴内容不含JSON对象');
  const o = JSON.parse(m[0]);
  if (!Array.isArray(o.steps)) throw new Error('steps不是数组');
  const steps = o.steps as PlanStep[];
  const errs = parseValidate(steps, ctx);
  if (errs.length) throw new Error(`校验失败: ${errs.join(';')}`);
  return {
    mode: ctx.mode === 'plan' ? 'plan' : o.mode === 'plan' ? 'plan' : 'build',
    steps, summary: String(o.summary || '宿主AI转译'), brain: 'host', confidence: 0.85,
    warnings: vaccines(ctx.st, steps),
  };
}
