// Studio.tsx — 任务中心（拖拽可视化编排画布）v2：十项交互重做
import { useEffect, useMemo, useRef, useState } from 'react';
import styles from '../libs/platform.module.css';
import { OrchState, newState, validate, simulate, estimateWindow, buildManifest, buildPublishCmds, SCENARIOS } from '../libs/engine';
import { SEATS, SKILLS, KNOWS, TOOLS, WORKFLOWS, SEAT_MAP, SKILL_MAP, KNOW_MAP, DOMAINS } from '../libs/elements';
import StudioCopilot from './StudioCopilot';

type Kind = 'station' | 'seat' | 'skill' | 'know' | 'tool';
interface Drag { kind: Kind; id: string }

const seatGroups = Array.from(new Set(SEATS.map(s => s.role)));
const GROUP_NAME: Record<string, string> = { 指挥: '指挥组', 专员: '工序组', 质检: '质检组', 修复: '修复组', 机动: '机动组', 前台: '服务组' };
const SLOT_LABEL: Record<Kind, string> = { station: '', seat: '席位', skill: '技能', know: '知识', tool: '工具' };

function confOf(st: OrchState, sid: string): { c: 'green' | 'yellow' | 'red'; label: string } {
  const b = st.bind[sid];
  if (!b || !b.seats.length) return { c: 'yellow', label: '未配席' };
  const models = b.seats.map(x => SEAT_MAP[x]?.model).filter(Boolean);
  if (WORKFLOWS.find(w => w.id === sid)?.dual && (new Set(models).size < models.length || models.length < 2)) return { c: 'red', label: '<0.6 拦截' };
  if (!b.rules.length) return { c: 'yellow', label: '复核' };
  return { c: 'green', label: '>0.8' };
}
const confColor = (c: string) => c === 'green' ? '#10b981' : c === 'yellow' ? '#f59e0b' : '#ef4444';
const defaultBind = (sid: string) => {
  const w = WORKFLOWS.find(x => x.id === sid)!;
  return { seats: [...w.seats], skills: [...w.skills], knowledge: w.knowledge.map(k => ({ ...k })), rules: [...w.rules], tools: [...w.tools], tier: w.tier };
};

export default function Studio({ workspaceId }: { workspaceId?: string }) {
  const KEY = `dgp-studio-${workspaceId || 'default'}`;
  const stRef = useRef<OrchState>(newState());
  const histRef = useRef<string[]>([]);
  const prevSnapRef = useRef<string>(''); // v2.4：撤销栈存"变更前"快照（修off-by-one），AI批量落图=一次快照
  const [selSid, setSelSid] = useState<string | null>(null);
  const [cpOpen, setCpOpen] = useState(true);
  const [ver, setVer] = useState(0);
  const [picked, setPicked] = useState<Drag | null>(null);
  const [hover, setHover] = useState<string | null>(null);
  const [mf, setMf] = useState<string>('');
  const [pubOut, setPubOut] = useState<string>('');
  const [sim, setSim] = useState<ReturnType<typeof simulate> | null>(null);
  const [palTab, setPalTab] = useState<Kind>('station');
  const canvasRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    try {
      const raw = localStorage.getItem(KEY);
      if (raw) stRef.current = { ...newState(), ...JSON.parse(raw) };
    } catch { /* */ }
    prevSnapRef.current = JSON.stringify(stRef.current);
    setVer(v => v + 1);
  }, [KEY]);
  useEffect(() => {
    const esc = (e: KeyboardEvent) => { if (e.key === 'Escape') setPicked(null); };
    window.addEventListener('keydown', esc);
    return () => window.removeEventListener('keydown', esc);
  }, []);

  const st = stRef.current;
  const commit = (snapshot = true) => {
    const cur = JSON.stringify(stRef.current);
    if (snapshot) { histRef.current.push(prevSnapRef.current || cur); if (histRef.current.length > 12) histRef.current.shift(); }
    prevSnapRef.current = cur;
    try { localStorage.setItem(KEY, cur); } catch { /* */ }
    setVer(v => v + 1);
  };
  const undo = () => {
    const prev = histRef.current.pop();
    if (prev) { stRef.current = JSON.parse(prev); commit(false); }
  };
  const v = useMemo(() => validate(st), [ver, st]);
  const est = estimateWindow(st);

  // ---- 编排操作 ----
  const addStation = (sid: string) => {
    if (WORKFLOWS.find(w => w.id === sid) && !st.stations.includes(sid)) {
      st.stations.push(sid);
      st.stations.sort((a, b) => Number(a.slice(1)) - Number(b.slice(1)));
      st.bind[sid] = defaultBind(sid);
      commit();
    }
  };
  const delStation = (sid: string) => { st.stations = st.stations.filter(x => x !== sid); delete st.bind[sid]; commit(); };
  const restoreStation = (sid: string) => { if (st.bind[sid]) { st.bind[sid] = defaultBind(sid); commit(); } };
  const bind = (sid: string, kind: Kind, id: string) => {
    const b = st.bind[sid]; if (!b) return;
    if (kind === 'seat') { if (!b.seats.includes(id)) b.seats.push(id); b.tier = b.seats.map(x => SEAT_MAP[x]?.tier).filter(Boolean).join('×') || b.tier; }
    if (kind === 'skill' && !b.skills.includes(id)) b.skills.push(id);
    if (kind === 'know' && !b.knowledge.some(k => k.id === id)) b.knowledge.push({ id, version: KNOW_MAP[id]?.version || (id === '官方模板原件' ? '现行口径' : '') });
    if (kind === 'tool' && !b.tools.includes(id)) b.tools.push(id);
    commit();
  };
  const unbind = (sid: string, kind: Kind, id: string) => {
    const b = st.bind[sid]; if (!b) return;
    if (kind === 'seat') { b.seats = b.seats.filter(x => x !== id); b.tier = b.seats.map(x => SEAT_MAP[x]?.tier).filter(Boolean).join('×'); }
    if (kind === 'skill') b.skills = b.skills.filter(x => x !== id);
    if (kind === 'know') b.knowledge = b.knowledge.filter(k => k.id !== id);
    if (kind === 'tool') b.tools = b.tools.filter(x => x !== id);
    commit();
  };
  const applyScenario = (name: string) => {
    st.stations = [...SCENARIOS[name]];
    st.bind = {};
    for (const s of st.stations) st.bind[s] = defaultBind(s);
    commit();
  };
  const reset = () => { stRef.current = newState(); commit(); };

  // ---- 拖拽（站点级智能落点 + 画布自动滚动） ----
  const onDragStart = (e: React.DragEvent, d: Drag) => { e.dataTransfer.setData('text/plain', JSON.stringify(d)); e.dataTransfer.effectAllowed = 'copy'; setPicked(d); };
  const parseDrag = (e: React.DragEvent): Drag | null => {
    try { return JSON.parse(e.dataTransfer.getData('text/plain')); } catch { return picked; }
  };
  const dropOnStation = (e: React.DragEvent, sid: string) => {
    e.preventDefault(); e.stopPropagation(); setHover(null);
    const d = parseDrag(e);
    if (!d) return;
    if (d.kind === 'station') { addStation(d.id); return; }
    if (d.kind !== 'station') bind(sid, d.kind, d.id);
    setPicked(null);
  };
  const dropOnCanvas = (e: React.DragEvent) => {
    e.preventDefault(); setHover(null);
    const d = parseDrag(e);
    if (d?.kind === 'station') addStation(d.id);
    setPicked(null);
  };
  const canvasDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    const el = canvasRef.current;
    if (!el) return;
    const rect = el.getBoundingClientRect();
    const y = e.clientY;
    if (y - rect.top < 60) el.scrollTop -= 14;
    else if (rect.bottom - y < 60) el.scrollTop += 14;
  };

  const P = st.params;
  const setP = (k: keyof typeof P, val: string | number | null) => { (P as any)[k] = val; commit(); };
  const pickedKind = picked && picked.kind !== 'station' ? picked.kind : null;

  const chips = (sid: string, kind: Kind) => {
    const b = st.bind[sid];
    return (kind === 'seat' ? b.seats.map(x => ({ id: x, t: x }))
      : kind === 'skill' ? b.skills.map(x => ({ id: x, t: SKILL_MAP[x]?.name || x }))
        : kind === 'know' ? b.knowledge.map(k => ({ id: k.id, t: `${k.id}@${k.version || '?'}` }))
          : b.tools.map(x => ({ id: x, t: x })));
  };

  return (
    <div style={{ display: 'grid', gridTemplateColumns: cpOpen ? '210px 1fr 250px 336px' : '215px 1fr 262px', gap: 10, height: '100%', minHeight: 0 }}>
      {/* 左：资源库（分类型页签） */}
      <div className={`${styles.card} ${styles.scroll}`} style={{ overflowY: 'auto', padding: 10, display: 'flex', flexDirection: 'column', minHeight: 0 }}>
        <div className={styles.cardTitle} style={{ marginBottom: 6 }}>资源库<span className={styles.dim}>点击或拖拽</span></div>
        <div className={styles.tabs} style={{ marginBottom: 8 }}>
          {([['station', '工序'], ['seat', '席位'], ['skill', '技能'], ['know', '知识'], ['tool', '工具']] as [Kind, string][]).map(([k, label]) => {
            const n = k === 'station' ? WORKFLOWS.length : k === 'seat' ? SEATS.length : k === 'skill' ? SKILLS.length : k === 'know' ? KNOWS.length : TOOLS.length;
            return <button key={k} className={`${styles.tab} ${palTab === k ? styles.tabActive : ''}`} onClick={() => setPalTab(k)}>{label}·{n}</button>;
          })}
        </div>
        <div className={styles.palette} style={{ flex: 1, overflowY: 'auto', minHeight: 0 }}>
          {palTab === 'station' && WORKFLOWS.map(w => (
            <div key={w.id} draggable onDragStart={e => onDragStart(e, { kind: 'station', id: w.id })}
              onClick={() => addStation(w.id)} title="单击即建站，也可拖入画布"
              className={`${styles.palItem} ${st.stations.includes(w.id) ? styles.palUsed : ''}`}>
              <b>{w.id} {w.name}</b><div className={styles.dim} style={{ fontSize: 9.5 }}>{w.seats.join(',')} ｜ {w.tier}档 ｜ 点击建站</div>
            </div>
          ))}
          {palTab === 'seat' && seatGroups.map(g => (
            <div key={g}>
              <div className={styles.dim} style={{ margin: '6px 0 3px' }}>{GROUP_NAME[g] || g}</div>
              {SEATS.filter(x => x.role === g).map(x => (
                <div key={x.id} draggable onDragStart={e => onDragStart(e, { kind: 'seat', id: x.id })}
                  onClick={() => setPicked(p => (p && p.kind === 'seat' && p.id === x.id ? null : { kind: 'seat', id: x.id }))}
                  className={`${styles.palItem} ${picked?.kind === 'seat' && picked?.id === x.id ? styles.palPick : ''}`}>
                  <b>{x.id}</b><div className={styles.dim} style={{ fontSize: 9.5 }}>{x.name} ｜ {x.tier}档</div>
                </div>
              ))}
            </div>
          ))}
          {palTab === 'skill' && SKILLS.map(x => (
            <div key={x.id} draggable onDragStart={e => onDragStart(e, { kind: 'skill', id: x.id })}
              onClick={() => setPicked(p => (p && p.kind === 'skill' && p.id === x.id ? null : { kind: 'skill', id: x.id }))}
              className={`${styles.palItem} ${picked?.kind === 'skill' && picked?.id === x.id ? styles.palPick : ''}`}>
              <b>{x.name}</b><div className={styles.dim} style={{ fontSize: 9.5 }}>{x.id} ｜ {x.station.join('/')}</div>
            </div>
          ))}
          {palTab === 'know' && KNOWS.map(x => (
            <div key={x.id} draggable onDragStart={e => onDragStart(e, { kind: 'know', id: x.id })}
              onClick={() => setPicked(p => (p && p.kind === 'know' && p.id === x.id ? null : { kind: 'know', id: x.id }))}
              className={`${styles.palItem} ${picked?.kind === 'know' && picked?.id === x.id ? styles.palPick : ''}`}>
              <b>{x.name}</b><div className={styles.dim} style={{ fontSize: 9.5 }}>{x.id}@{x.version}</div>
            </div>
          ))}
          {palTab === 'tool' && TOOLS.map(x => (
            <div key={x.id} draggable onDragStart={e => onDragStart(e, { kind: 'tool', id: x.id })}
              onClick={() => setPicked(p => (p && p.kind === 'tool' && p.id === x.id ? null : { kind: 'tool', id: x.id }))}
              className={`${styles.palItem} ${picked?.kind === 'tool' && picked?.id === x.id ? styles.palPick : ''}`}>
              <b>{x.id} {x.name}</b><div className={styles.dim} style={{ fontSize: 9.5 }}>{x.use}</div>
            </div>
          ))}
        </div>
      </div>

      {/* 中：画布 */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: 10, minHeight: 0 }}>
        <div className={styles.card} style={{ padding: 10 }}>
          <div className={styles.inputRow} style={{ padding: 0, flexWrap: 'wrap' }}>
            <input className={styles.inp} style={{ minWidth: 130 }} value={st.task || ''} placeholder="任务名" onChange={e => { st.task = e.target.value || null; commit(); }} />
            <input className={styles.inp} style={{ width: 76 }} type="number" value={P.tables} placeholder="表数" onChange={e => setP('tables', Number(e.target.value) || 0)} />
            <select className={styles.inp} value={P.domain || ''} onChange={e => setP('domain', e.target.value || null)}>
              <option value="">域…</option>{DOMAINS.map(d => <option key={d} value={d}>{d}</option>)}
            </select>
            <input className={styles.inp} style={{ width: 60 }} type="number" value={P.shards} min={1} title="分片" onChange={e => setP('shards', Number(e.target.value) || 1)} />
            <input className={styles.inp} style={{ width: 130 }} type="date" value={P.deadline || ''} onChange={e => setP('deadline', e.target.value || null)} />
            {Object.keys(SCENARIOS).map(s => <button key={s} className={styles.qbtn} onClick={() => applyScenario(s)}>{s}</button>)}
            <button className={styles.undoBtn} onClick={undo} title="撤销最近操作">↩ 撤销</button>
            <button className={styles.qbtn} onClick={reset}>清空</button>
            <span className={styles.confBadge} style={{ background: st.status === 'published' ? '#10b981' : '#94a3b8' }} title={st.status === 'published' ? `发布于 ${st.pub?.at?.slice(0, 19).replace('T', ' ')} ｜ 生产跑此版` : '编辑中——发布后生产指针锁定'}>
              {st.status === 'published' ? `已发布 v${st.pub?.version}` : '草稿'}
            </span>
            <button className={styles.qbtn} style={{ fontWeight: 700 }} onClick={() => setCpOpen(v => !v)}>{cpOpen ? '✕ AI共创' : '🤝 AI共创'}</button>
          </div>
          <div className={styles.dim} style={{ marginTop: 4 }}>
            {picked ? `已拾取 ${picked.kind === 'station' ? '工序' : SLOT_LABEL[picked.kind as Kind]}「${picked.id}」——${picked.kind === 'station' ? '点击画布空白或直接单击左卡建站' : '点击发亮的槽位放置（Esc 取消）'}` : '单击工序卡即建站；资源卡单击进入挂载模式或直接拖到站点'} ｜ K19 估窗 {est.total_h}h
          </div>
        </div>
        {pickedKind ? (
          <div className={styles.attachBanner}>
            🧲 挂载模式：<b>{SLOT_LABEL[pickedKind]}「{picked?.id}」</b> —— 点击任意站点的「{SLOT_LABEL[pickedKind]}」槽位放置 ｜ 已选槽位高亮呼吸中 ｜ <button className={styles.xbtn} onClick={() => setPicked(null)}>取消(Esc)</button>
          </div>
        ) : null}
        <div ref={canvasRef} className={`${styles.card} ${styles.canvas} ${styles.scroll}`}
          onDragOver={e => canvasDragOver(e)}
          onDrop={e => dropOnCanvas(e)}
          onClick={e => { if (e.target === e.currentTarget) setPicked(null); }}>
          {st.stations.length === 0 ? (
            <div className={styles.canvasEmpty}>画布为空 —— 单击左侧任一工序卡立即建站（或拖入此处）</div>
          ) : st.stations.map((sid, i) => {
            const w = WORKFLOWS.find(x => x.id === sid)!;
            const b = st.bind[sid]; const cf = confOf(st, sid);
            return (
              <div key={sid} className={styles.stCard} data-idx={i + 1}
                onDragOver={e => { e.preventDefault(); setHover(sid); }}
                onDragLeave={() => setHover(null)}
                onDrop={e => dropOnStation(e, sid)}>
                <div className={styles.stHead} style={{ cursor: 'pointer' }} onClick={() => setSelSid(sid)} title="点击设为AI共创上下文（通道②）">
                  <b style={{ color: '#047857' }}>{sid} {w.name}</b>
                  <span className={styles.confBadge} style={{ background: confColor(cf.c) }}>{cf.label}</span>
                  <button className={styles.xbtn} title="还原默认五件套" onClick={() => restoreStation(sid)}>⟲</button>
                  <button className={styles.xbtn} title="删除站点" onClick={() => delStation(sid)}>✕</button>
                </div>
                <div className={styles.slotRow}>
                  {(['seat', 'skill', 'know', 'tool'] as Kind[]).map(kind => {
                    const list = chips(sid, kind);
                    const ready = pickedKind === kind;
                    return (
                      <div key={kind} className={`${styles.slot} ${hover === sid + kind ? styles.slotHot : ''} ${ready ? styles.slotReady : ''}`}
                        onClick={() => { if (picked && picked.kind === kind) { bind(sid, kind, picked.id); setPicked(null); } }}>
                        <div className={styles.dim} style={{ fontSize: 9.5, width: '100%' }}>{SLOT_LABEL[kind]}{list.length ? '' : ' ＋ 拖入/点选'}</div>
                        {list.map(chip => (
                          <span key={chip.id} className={styles.chipB}>
                            <span onClick={e => e.stopPropagation()}>{chip.t}</span>
                            <button className={styles.xbtn} style={{ padding: '0 2px' }} onClick={e => { e.stopPropagation(); unbind(sid, kind, chip.id); }}>✕</button>
                          </span>
                        ))}
                      </div>
                    );
                  })}
                </div>
                <div className={styles.dim} style={{ fontSize: 10 }}>规则锚: {b.rules.slice(0, 3).join(';') || '—'} ｜ 档: {b.tier || '—'}</div>
              </div>
            );
          })}
        </div>
      </div>

      {/* 右：验证与发布 */}
      <div className={`${styles.scroll}`} style={{ overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: 10 }}>
        <div className={styles.card} style={{ padding: 10 }}>
          <div className={styles.cardTitle} style={{ marginBottom: 6 }}>验证 <span style={{ color: v.percent === 100 ? '#059669' : '#d97706' }}>{v.percent}%（{v.passed}/8）</span></div>
          {v.gates.map(g => (
            <div key={g.id} style={{ fontSize: 10.5, padding: '3px 0', borderBottom: '1px dashed #e2e8f0' }}>
              {g.pass ? '✅' : '❌'} <b>{g.id}</b> <span className={styles.dim}>{g.detail}</span>
            </div>
          ))}
        </div>
        <div className={styles.card} style={{ padding: 10 }}>
          <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap' }}>
            <button className={styles.qbtn} onClick={() => setSim(simulate(st))}>▶ 沙盘</button>
            <button className={styles.qbtn} onClick={() => { const m = buildManifest(st); setMf(m.md); }}>📄 派发单</button>
            <button className={styles.qbtn} disabled={v.percent < 100} style={{ opacity: v.percent < 100 ? 0.4 : 1 }}
              onClick={() => setPubOut(buildPublishCmds(st).join('\n\n'))}>🧀 生成发布命令</button>
          </div>
          {sim ? (
            <div style={{ marginTop: 8, fontSize: 11 }}>
              <div className={styles.dim}>估窗 {sim.window.total_h}h ｜ K19实测带 {sim.baseline.low_h}~{sim.baseline.high_h}h</div>
              {sim.problems.map(p => <div key={p.id}>{p.level === 'red' ? '🔴' : '🟡'} {p.id} {p.title}</div>)}
              {!sim.problems.length && <div style={{ color: '#059669' }}>✅ 无预测问题</div>}
            </div>
          ) : null}
        </div>
        {mf ? <div className={styles.card} style={{ padding: 10 }}><div className={styles.cardTitle} style={{ marginBottom: 4 }}>派发单预览</div><div style={{ fontSize: 9.5, whiteSpace: 'pre-wrap', color: '#64748b', maxHeight: 220, overflow: 'auto' }} className={styles.scroll}>{mf}</div></div> : null}
        {pubOut ? <div className={styles.card} style={{ padding: 10 }}><div className={styles.cardTitle} style={{ marginBottom: 4 }}>multica 命令（{pubOut.split('\n\n').length}条）</div><div style={{ fontSize: 9, whiteSpace: 'pre-wrap', color: '#64748b', maxHeight: 200, overflow: 'auto' }} className={styles.scroll}>{pubOut}</div></div> : null}
      </div>

      {/* v2.4：AI共创侧栏（三通道/决策卡/发布固化/台账沉淀） */}
      <StudioCopilot
        st={st} ver={ver} ws={workspaceId || 'default'} open={cpOpen} onClose={() => setCpOpen(false)}
        commit={() => commit()} selSid={selSid} sim={sim}
        onRunSim={() => setSim(simulate(st))}
      />
    </div>
  );
}
