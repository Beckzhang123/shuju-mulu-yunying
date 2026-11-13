// StudioCopilot.tsx — AI共创副驾侧栏（v2.4）：三通道联动 × plan/build 双模式 × 类型化决策卡 × 发布固化/沉淀
import { useEffect, useRef, useState } from 'react';
import styles from '../libs/platform.module.css';
import type { OrchState, PendingCard, Sim } from '../libs/engine.ts';
import { autoRebind, publish, importFromDsl, inheritLedger, loadLedgers, saveLedger, buildManifest, validate } from '../libs/engine.ts';
import { translate, applySteps, stepsToLines, loadCfg, saveCfg, maskKey, buildHostPrompt, parseHostJson } from '../libs/copilot.ts';
import type { PlanStep, BrainCfg } from '../libs/copilot.ts';
import { buildSnapshot, emitDsl, dslFileName } from '../libs/dsl.ts';
import { WF_MAP, SEATS, SKILLS, KNOWS, TOOLS } from '../libs/elements.ts';

type CMsg = {
  id: string; role: 'user' | 'ai' | 'sys' | 'diff' | 'run'; text?: string;
  steps?: PlanStep[]; resolved?: boolean; brain?: string; conf?: number; warnings?: string[]; fallbackNote?: string;
  run?: { ok: string[]; problems: { id: string; level: string; title: string; advice: string }[] };
};
let mseq = 0;
const mid = () => `m-${Date.now().toString(36)}-${mseq++}`;

export default function StudioCopilot(props: {
  st: OrchState; ver: number; ws: string; open: boolean; onClose: () => void;
  commit: () => void; selSid: string | null; onRunSim: () => void; sim: Sim | null;
}) {
  const { st, ws, open, onClose, commit, onRunSim } = props;
  const CHAT_KEY = `dgp-copilot-${ws}`;
  const [msgs, setMsgs] = useState<CMsg[]>([]);
  const [text, setText] = useState('');
  const [mode, setMode] = useState<'plan' | 'build'>('build');
  const [cfg, setCfg] = useState<BrainCfg>({ endpoint: '', apiKey: '', model: '' });
  const [showCfg, setShowCfg] = useState(false);
  const [showLedger, setShowLedger] = useState(true);
  const [busy, setBusy] = useState(false);
  const [customAns, setCustomAns] = useState<Record<string, string>>({});
  const msgsRef = useRef<HTMLDivElement>(null);
  const fileRef = useRef<HTMLInputElement>(null);
  const lastSim = useRef<Sim | null>(null);

  useEffect(() => {
    try { const raw = JSON.parse(localStorage.getItem(CHAT_KEY) || '[]'); if (Array.isArray(raw) && raw.length) setMsgs(raw); else seed(); } catch { seed(); }
    setCfg(loadCfg(ws));
  }, [CHAT_KEY, ws]);
  const seed = () => setMsgs([{ id: mid(), role: 'ai', text: '🤝 共创副驾就位——只转译不决策。试试：\n"建任务 第9批 300表 域 跨域" → "场景 挂载批" → "给S6绑技能 实体合并" → "跑沙盘" → "发布"\n规划用 🧭plan，落图用 🔨build（先出diff预览，确认才落槽）。' }]);
  const push = (m: CMsg) => setMsgs(prev => {
    const next = [...prev, m].slice(-200);
    try { localStorage.setItem(CHAT_KEY, JSON.stringify(next)); } catch { /* */ }
    return next;
  });
  const pushMany = (ms: CMsg[]) => setMsgs(prev => {
    const next = [...prev, ...ms].slice(-200);
    try { localStorage.setItem(CHAT_KEY, JSON.stringify(next)); } catch { /* */ }
    return next;
  });
  useEffect(() => { msgsRef.current?.scrollTo({ top: msgsRef.current.scrollHeight }); }, [msgs.length]);
  // 通道③：沙盘结果按站点回流
  useEffect(() => {
    if (props.sim && props.sim !== lastSim.current && props.sim.events.length) {
      lastSim.current = props.sim;
      push({
        id: mid(), role: 'run', text: `▶ 沙盘：估窗 ${props.sim.window.total_h}h（实测带 ${props.sim.baseline.low_h}~${props.sim.baseline.high_h}h）`,
        run: {
          ok: props.sim.events.map(e => `${e.t}h ${e.station} ${e.name}·${e.seats.join('/') || '—'}·${e.dur_h}h`),
          problems: props.sim.problems.map(p => ({ id: p.id, level: p.level, title: `${p.id} ${p.title}`, advice: p.advice })),
        },
      });
    }
  }, [props.sim]);

  // ---- 宿主AI代驾（免key免CORS：外部对话大脑+本地执行API） ----
  const askHost = () => {
    const t = text.trim(); if (!t) return;
    const prompt = buildHostPrompt(t, { st, ws, mode, selSid: props.selSid });
    const bridge = (globalThis as unknown as { __KNODO_API__?: { chat?: { fill?: (s: string) => void } } }).__KNODO_API__;
    if (bridge?.chat?.fill) {
      bridge.chat.fill(prompt);
      push({ id: mid(), role: 'sys', text: '🧠 已把转译任务填入右侧宿主对话（自带输出契约+当前画布上下文）→ 点发送；宿主AI回复后，把其中的 JSON 整段复制贴回本输入框回车，即走校验→疫苗→diff→落图' });
    } else {
      push({ id: mid(), role: 'sys', text: '未检测到宿主对话桥（预览态）——把下面提示词发给任意AI，回贴JSON同样生效：\n' + prompt });
    }
    setText('');
  };
  // ---- 发送（通道①：对话→画布，经diff预览；也接受宿主AI回贴的JSON） ----
  const send = async () => {
    const t = text.trim(); if (!t || busy) return;
    setText(''); setBusy(true);
    push({ id: mid(), role: 'user', text: t });
    try {
      const reply = t.startsWith('{')
        ? parseHostJson(t, { st, ws, mode, selSid: props.selSid })
        : await translate(t, { st, ws, mode, selSid: props.selSid }, cfg.endpoint ? cfg : null);
      const out: CMsg[] = [{ id: mid(), role: 'ai', text: reply.summary, brain: reply.brain === 'llm' ? 'LLM' : reply.brain === 'host' ? '宿主AI' : '内置', conf: reply.confidence, warnings: reply.warnings, fallbackNote: reply.fallbackNote }];
      const asks = reply.steps.filter(s => s.kind === 'ask') as Extract<PlanStep, { kind: 'ask' }>[];
      const wantsSim = reply.steps.some(s => s.kind === 'simulate');
      const wantsPub = reply.steps.some(s => s.kind === 'publish');
      const actionable = reply.steps.filter(s => !['ask', 'simulate', 'publish'].includes(s.kind));
      if (asks.length) { (st.pending = st.pending || []).push(...asks.map(a => a.card)); }
      if (asks.length) out.push({ id: mid(), role: 'sys', text: `❓ 已发 ${asks.length} 张决策卡（见上方待办区），人答我才动` });
      if (reply.mode === 'build' && actionable.length) out.push({ id: mid(), role: 'diff', steps: actionable, text: `建议变更 ${actionable.length} 步——确认后落图（一次撤销可整批回退）` });
      if (reply.mode === 'plan' && actionable.length) out.push({ id: mid(), role: 'sys', text: '（🧭规划态：只出计划不出图；切🔨build或说"执行"再落图）' });
      if (reply.warnings?.length) out.push({ id: mid(), role: 'sys', text: reply.warnings.join('\n') });
      pushMany(out);
      if (asks.length) commit();
      if (wantsSim) setTimeout(onRunSim, 60);
      if (wantsPub) raisePublishCard();
    } catch (e) {
      push({ id: mid(), role: 'sys', text: `⚠ ${t.startsWith('{') ? 'JSON解析' : '转译'}异常: ${(e as Error).message}` });
    } finally { setBusy(false); }
  };
  const applyDiff = (m: CMsg) => {
    if (!m.steps) return;
    const r = applySteps(st, m.steps, ws);
    commit();
    m.resolved = true;
    pushMany([
      m,
      { id: mid(), role: 'sys', text: `✅ 已应用 ${r.applied.length} 步（↩ 撤销一次整批回退）` + (r.deferred.length ? `；${r.deferred.length} 步需人工/沙盘处理` : '') },
    ]);
    if (r.deferred.some(d => d.reason === 'run')) setTimeout(onRunSim, 60);
    setMsgs(prev => prev.filter(x => x.id !== m.id));
  };

  // ---- 决策卡（类型化 interrupt） ----
  const answer = (card: PendingCard, value: string) => {
    st.pending = (st.pending || []).filter(p => p.id !== card.id);
    commit();
    pushMany([{ id: mid(), role: 'sys', text: `🎫 已回执「${card.title}」→ ${value}` }]);
    if (card.source === 'publish' && /^确认/.test(value)) doPublish();
  };
  const raisePublishCard = () => {
    const v = validate(st);
    if ((st.pending || []).some(p => p.source === 'publish')) return;
    if (!st.stations.length) { push({ id: mid(), role: 'sys', text: '❌ 画布无工序，不能发布' }); return; }
    if (v.percent < 100) {
      const bad = v.gates.filter(g => !g.pass).map(g => `${g.id} ${g.detail}`).join('; ');
      push({ id: mid(), role: 'sys', text: `⛔ 八门未全绿(${v.percent}%)：${bad}` });
      return;
    }
    const mani = buildManifest(st);
    (st.pending = st.pending || []).push({
      id: `pub-${Date.now().toString(36)}`, title: `发布评审 · ${(st.pub?.version || 0) + 1} 版`, source: 'publish', createdAt: new Date().toISOString(),
      body: `${st.stations.length}站 ｜ 八门${v.percent}% ｜ 四件套：席位${new Set(st.stations.flatMap(s => st.bind[s]?.seats || [])).size}/技能${new Set(st.stations.flatMap(s => st.bind[s]?.skills || [])).size}/知识${new Set(st.stations.flatMap(s => (st.bind[s]?.knowledge || []).map(k => k.id))).size}/工具${new Set(st.stations.flatMap(s => st.bind[s]?.tools || [])).size} ｜ md5 ${mani.md5}`,
      schema: { kind: 'choice', options: [{ label: `确认发布 v${(st.pub?.version || 0) + 1}`, value: '确认发布' }, { label: '再改改', value: '取消' }] },
    });
    commit();
  };
  const doPublish = () => {
    const r = publish(st);
    if (!r.ok) { push({ id: mid(), role: 'sys', text: `❌ 发布失败: ${r.reason}` }); return; }
    const mf = buildManifest(st);
    saveLedger(ws, { ts: new Date().toISOString(), task: st.task, manifestMd5: mf.md5, manifest: mf.json, version: r.version, dsl: r.dsl });
    commit();
    push({ id: mid(), role: 'sys', text: `🧀 已发布 v${r.version}（快照md5 ${r.md5?.slice(0, 8)}）——生产跑此版，继续编辑只动草稿；点 ⇩YAML 留存进 git` });
  };

  // ---- 固化区：导出/导入/台账/模板/固化为技能 ----
  const exportYaml = () => {
    const snap = buildSnapshot(st, { version: st.pub?.version || 0, at: st.pub?.at || '', status: st.status === 'published' ? 'published' : 'draft' }, { percent: validate(st).percent, passed: validate(st).passed });
    const blob = new Blob([emitDsl(snap)], { type: 'text/yaml' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob); a.download = dslFileName(snap); a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 5000);
  };
  const importYml = (f: File) => {
    const rd = new FileReader();
    rd.onload = () => {
      const r = importFromDsl(st, String(rd.result || ''));
      if (r.ok) { commit(); pushMany([{ id: mid(), role: 'sys', text: `⇧ 已导入为草稿（↩ 撤销可整批回退）` }]); }
      else push({ id: mid(), role: 'sys', text: `❌ 导入失败: ${r.error}` });
    };
    rd.readAsText(f);
  };
  const TPL_KEY = `dgp-wf-tpls-${ws}`;
  const tpls = (() => { try { return JSON.parse(localStorage.getItem(TPL_KEY) || '[]') as { id: string; name: string; at: string; dsl: string }[]; } catch { return []; } })();
  const saveTpl = (name: string, dsl: string) => {
    const xs = [{ id: `tpl-${Date.now().toString(36)}`, name, at: new Date().toISOString(), dsl }, ...tpls].slice(0, 20);
    try { localStorage.setItem(TPL_KEY, JSON.stringify(xs)); } catch { /* */ }
  };
  const loadDsl = (dsl: string) => {
    const r = importFromDsl(st, dsl);
    if (r.ok) { commit(); push({ id: mid(), role: 'sys', text: '⧉ 已复制到画布（新草稿）' }); }
    else push({ id: mid(), role: 'sys', text: `❌ ${r.error}` });
  };
  const toSkill = (task: string, dslText: string) => {
    const SK_KEY = `dgp-skills-${ws}`;
    let store: { customs: unknown[]; overrides: Record<string, unknown> } = { customs: [], overrides: {} };
    try { store = JSON.parse(localStorage.getItem(SK_KEY) || '{}'); store.customs = store.customs || []; } catch { /* */ }
    const d = JSON.parse(JSON.stringify({ stations: st.stations.map(s => `${s} ${WF_MAP[s]?.name || ''}`) }));
    const body = [
      `# ${task}`, '## 适用场景', `由任务中心发布流程固化（${new Date().toLocaleString()}）`, '## 执行步骤',
      ...(dslText ? d.stations.map((s: string, i: number) => `${i + 1}. ${s} —— 五件套见派发单`) : d.stations.map((s: string, i: number) => `${i + 1}. ${s}`)),
      '## 停止确认', '八门全绿 + 人工确认后方可入BDC（T5终审人工）',
    ].join('\n');
    store.customs.unshift({ id: `wf-${Date.now().toString(36)}`, name: `${task}·流程技能`, desc: '任务中心一键固化（执行步骤=发布流程脊柱线）', domain: 'D0', form: 'SKILL包', body, files: [], version: '1.0.0', custom: true });
    try { localStorage.setItem(SK_KEY, JSON.stringify(store)); push({ id: mid(), role: 'sys', text: '⚡ 已固化为自建技能（能力库→自建可见）' }); } catch { /* */ }
  };
  const aiFix = () => {
    const [ns, diffs] = autoRebind(st);
    if (!diffs.length) { push({ id: mid(), role: 'sys', text: '♻ 无自动修复建议（或已齐）' }); return; }
    pushMany([{ id: mid(), role: 'diff', text: `♻ 资源重编排建议 ${diffs.length} 条`, steps: [], resolved: false },
      { id: mid(), role: 'sys', text: diffs.join('\n') + '\n→ 点右侧"应用修复"落图' }]);
  };
  const applyFix = () => {
    const [ns] = autoRebind(st);
    st.stations = ns.stations; st.bind = ns.bind; st.params = ns.params; st.redlines = ns.redlines;
    commit();
    push({ id: mid(), role: 'sys', text: '✅ 修复已应用（↩ 可回退）' });
  };

  // ---- @ 资源联想（通道②） ----
  const atMention = /@([\w一-龥]*)$/.exec(text);
  const suggestions = atMention ? [
    ...SEATS.slice(0, 15).map(s => ({ t: '席位', label: `${s.id} ${s.name}` })),
    ...SKILLS.map(s => ({ t: '技能', label: `${s.id} ${s.name}` })),
    ...KNOWS.map(s => ({ t: '知识', label: `${s.id} ${s.name}` })),
    ...TOOLS.map(s => ({ t: '工具', label: `${s.id} ${s.name}` })),
  ].filter(x => atMention[1] && x.label.includes(atMention[1])).slice(0, 8) : [];

  if (!open) return null;
  const pend = st.pending || [];
  const brainBadge = cfg.endpoint ? `LLM:${cfg.model || '?'}` : '内置转译';

  return (
    <div className={styles.cpWrap}>
      <div className={styles.cpHead}>
        <b>🤝 AI 共创</b>
        <span className={styles.cpBadge}>{brainBadge}</span>
        <span className={styles.cpBadge}>{st.status === 'published' ? `已发布 v${st.pub?.version}` : '草稿'}</span>
        <div style={{ marginLeft: 'auto', display: 'flex', gap: 4 }}>
          <button className={`${styles.cpModeBtn} ${mode === 'plan' ? styles.cpModeOn : ''}`} onClick={() => setMode('plan')} title="只出计划不出图">🧭plan</button>
          <button className={`${styles.cpModeBtn} ${mode === 'build' ? styles.cpModeOn : ''}`} onClick={() => setMode('build')} title="diff确认后落图">🔨build</button>
          <button className={styles.cpModeBtn} onClick={() => setShowCfg(v => !v)}>⚙</button>
          <button className={styles.cpModeBtn} onClick={onClose}>✕</button>
        </div>
      </div>
      {showCfg ? (
        <div className={styles.cpCfg}>
          <div className={styles.dim} style={{ fontSize: 10 }}>三种大脑：①内置文法（默认，离线）；②网关直连（OpenAI兼容，需端点允许浏览器CORS——百丽网关 llm-gateway.belle.net.cn 实测服务端200但无ACAO头，浏览器直连会被拦并自动回退内置）；③🧠宿主AI代驾（免key免CORS，推荐）。key 仅存本空间 localStorage，不回显。</div>
          <input className={styles.cpInp} placeholder="网关地址 https://…/chat/completions" defaultValue={cfg.endpoint} onBlur={e => { const c = { ...cfg, endpoint: e.target.value.trim() }; setCfg(c); saveCfg(ws, c); }} />
          <input className={styles.cpInp} placeholder="模型名" defaultValue={cfg.model} onBlur={e => { const c = { ...cfg, model: e.target.value.trim() }; setCfg(c); saveCfg(ws, c); }} />
          <input className={styles.cpInp} type="password" placeholder={cfg.apiKey ? maskKey(cfg.apiKey) : 'API Key（留空=用内置大脑）'} onBlur={e => { const v = e.target.value.trim(); if (!v) return; const c = { ...cfg, apiKey: v }; setCfg(c); saveCfg(ws, c); }} />
        </div>
      ) : null}
      {props.selSid ? <div className={styles.cpCtx}>🎯 上下文：{props.selSid} {WF_MAP[props.selSid]?.name || ''}（点站点卡标题切换；@ 可引用资源）</div> : null}

      {pend.length ? (
        <div className={styles.cpCardBox}>
          <div className={styles.dim} style={{ fontSize: 10, marginBottom: 4 }}>待办决策卡（{pend.length}）——审批等待=持久状态，刷新不丢</div>
          {pend.map(card => (
            <div key={card.id} className={styles.cpCard}>
              <b style={{ fontSize: 11.5 }}>{card.source === 'publish' ? '🧀' : '❓'} {card.title}</b>
              {card.body ? <div className={styles.dim} style={{ fontSize: 10.5, margin: '3px 0' }}>{card.body}</div> : null}
              {card.schema.kind === 'choice' ? (
                <div style={{ display: 'flex', gap: 4, flexWrap: 'wrap' }}>
                  {card.schema.options.map(o => <button key={o.value} className={styles.cpChip} onClick={() => answer(card, o.value)}>{o.label}</button>)}
                  {card.schema.allowCustom ? (
                    <span style={{ display: 'flex', gap: 3 }}>
                      <input className={styles.cpInp} style={{ width: 110 }} placeholder="自定义…" value={customAns[card.id] || ''} onChange={e => setCustomAns({ ...customAns, [card.id]: e.target.value })} />
                      <button className={styles.cpChip} disabled={!customAns[card.id]} onClick={() => answer(card, customAns[card.id])}>送</button>
                    </span>
                  ) : null}
                </div>
              ) : card.schema.kind === 'input' ? (
                <span style={{ display: 'flex', gap: 3 }}>
                  <input className={styles.cpInp} placeholder={card.schema.placeholder} value={customAns[card.id] || ''} onChange={e => setCustomAns({ ...customAns, [card.id]: e.target.value })} />
                  <button className={styles.cpChip} disabled={!customAns[card.id]} onClick={() => answer(card, customAns[card.id] || '')}>送</button>
                </span>
              ) : (
                <div style={{ display: 'flex', gap: 4 }}>
                  <button className={styles.cpChip} onClick={() => answer(card, '确认')}>确认</button>
                  <button className={styles.cpChip} onClick={() => answer(card, '取消')}>取消</button>
                </div>
              )}
            </div>
          ))}
        </div>
      ) : null}

      <div ref={msgsRef} className={styles.cpMsgs}>
        {msgs.map(m => (
          <div key={m.id}>
            {m.role === 'user' ? <div className={styles.cpUser}>{m.text}</div> : null}
            {m.role === 'ai' ? (
              <div className={styles.cpAI}>
                {m.text}
                {m.brain ? <span className={styles.cpBadge}>{m.brain}·{Math.round((m.conf || 0) * 100)}%</span> : null}
                {m.fallbackNote ? <div className={styles.dim} style={{ fontSize: 10, marginTop: 3 }}>⚠ {m.fallbackNote}</div> : null}
                {m.warnings?.length ? <div style={{ fontSize: 10, color: '#b45309', marginTop: 3 }}>{m.warnings.join('；')}</div> : null}
              </div>
            ) : null}
            {m.role === 'sys' ? <div className={styles.cpSys}>{m.text}</div> : null}
            {m.role === 'run' ? (
              <div className={styles.cpRun}>
                {m.run?.ok.map((l, i) => <div key={i} style={{ fontSize: 10, color: i === m.run!.ok.length - 1 ? '#059669' : '#475569' }}>▪ {l}</div>)}
                {m.run?.problems.map(p => (
                  <div key={p.id} style={{ fontSize: 10.5, marginTop: 3 }}>
                    {p.level === 'red' ? '🔴' : '🟡'} {p.title} <span className={styles.dim}>→ {p.advice}</span>
                  </div>
                ))}
                {m.run && !m.run.problems.length ? <div style={{ fontSize: 10.5, color: '#059669' }}>✅ 无预测问题</div> : null}
                {m.run?.problems.length ? (
                  <div style={{ marginTop: 4, display: 'flex', gap: 4 }}>
                    <button className={styles.cpChip} onClick={aiFix}>🔧 让AI修（autoRebind）</button>
                    <button className={styles.cpChip} onClick={applyFix}>应用修复</button>
                  </div>
                ) : null}
              </div>
            ) : null}
            {m.role === 'diff' && !m.resolved ? (
              <div className={styles.cpDiff}>
                <div style={{ fontSize: 11, fontWeight: 700, marginBottom: 4 }}>📋 {m.text}</div>
                {m.steps?.length ? m.steps.map((l, i) => <div key={i} style={{ fontSize: 10.5, fontFamily: 'inherit' }}>· {stepsToLines([l])[0]}</div>) : null}
                <div style={{ marginTop: 5, display: 'flex', gap: 4 }}>
                  <button className={styles.cpChip} onClick={() => applyDiff(m)} disabled={!m.steps?.length}>✅ 应用到画布</button>
                  <button className={styles.cpChip} onClick={() => setMsgs(prev => prev.filter(x => x.id !== m.id))}>✕ 丢弃</button>
                </div>
              </div>
            ) : null}
          </div>
        ))}
      </div>

      {showLedger ? (
        <div className={styles.cpLedger}>
          <div className={styles.dim} style={{ fontSize: 10, display: 'flex', alignItems: 'center', gap: 6 }}>
            🗂 发布台账·三通道沉淀（最近{Math.min(loadLedgers(ws).length, 5)}条）
            <button className={styles.cpChip} style={{ marginLeft: 'auto' }} onClick={() => setShowLedger(false)}>收起</button>
          </div>
          {loadLedgers(ws).slice(0, 5).map((r, i) => (
            <div key={i} style={{ fontSize: 10.5, display: 'flex', gap: 4, alignItems: 'center', padding: '2px 0', borderBottom: '1px dashed #e2e8f0' }}>
              <span style={{ flex: 1, minWidth: 0, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{r.task || '未命名'}{r.version ? `·v${r.version}` : ''}</span>
              <button className={styles.cpChip} title="复制到画布（新草稿）" onClick={() => (r.dsl ? loadDsl(r.dsl) : (inheritLedger(st, r), commit()))}>⧉</button>
              <button className={styles.cpChip} title="另存为模板" onClick={() => saveTpl(r.task || '未命名', r.dsl || '')} disabled={!r.dsl}>💾</button>
              <button className={styles.cpChip} title="一键固化为技能" onClick={() => toSkill(r.task || '流程', r.dsl || '')} disabled={!r.dsl}>⚡</button>
            </div>
          ))}
          {tpls.length ? <div className={styles.dim} style={{ fontSize: 10, marginTop: 3 }}>模板：{tpls.slice(0, 4).map(tp => (
            <button key={tp.id} className={styles.cpChip} style={{ marginLeft: 3 }} onClick={() => loadDsl(tp.dsl)} title={tp.at}>{tp.name.slice(0, 12)}</button>
          ))}</div> : null}
          {!loadLedgers(ws).length ? <div className={styles.dim} style={{ fontSize: 10 }}>暂无发布记录——八门全绿后经评审卡发布，即可沉淀</div> : null}
        </div>
      ) : <button className={styles.cpChip} style={{ margin: '0 8px 4px', order: 5 }} onClick={() => setShowLedger(true)}>🗂 台账与沉淀</button>}

      <div className={styles.cpInputRow}>
        <input ref={fileRef} type="file" accept=".yaml,.yml,.txt" style={{ display: 'none' }} onChange={e => { const f = e.target.files?.[0]; if (f) importYml(f); e.currentTarget.value = ''; }} />
        <div style={{ display: 'flex', gap: 4, marginBottom: 4 }}>
          <button className={styles.cpChip} onClick={raisePublishCard}>🧀 发布</button>
          <button className={styles.cpChip} onClick={exportYaml}>⇩YAML</button>
          <button className={styles.cpChip} onClick={() => fileRef.current?.click()}>⇧YAML</button>
          <button className={styles.cpChip} onClick={onRunSim}>▶沙盘</button>
        </div>
        {suggestions.length ? (
          <div style={{ display: 'flex', gap: 3, flexWrap: 'wrap', marginBottom: 4 }}>
            {suggestions.map(s => <button key={s.label} className={styles.cpChip} onClick={() => setText(text.replace(/@[\w一-龥]*$/, `${s.label} `))}>{s.t}·{s.label}</button>)}
          </div>
        ) : null}
        <div style={{ display: 'flex', gap: 4 }}>
          <input className={styles.cpInp} style={{ flex: 1 }} value={text} placeholder="自然语言共创，如：给S6绑技能 实体合并 ｜ @引用资源 ｜ 也可直接贴宿主AI回的JSON" onChange={e => setText(e.target.value)} onKeyDown={e => { if (e.key === 'Enter') send(); }} />
          <button className={styles.cpChip} title="把转译任务填给宿主AI（免key免CORS），回贴JSON落图" onClick={askHost}>🧠宿主AI</button>
          <button className={styles.cpSend} onClick={send} disabled={busy}>{busy ? '…' : '发送'}</button>
        </div>
      </div>
    </div>
  );
}
