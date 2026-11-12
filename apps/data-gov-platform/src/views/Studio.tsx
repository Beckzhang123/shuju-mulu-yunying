// Studio.tsx — 拖拽式可视化资源编排画布（HTML5 DnD + 点选兜底）
import { useEffect, useMemo, useRef, useState } from 'react';
import styles from '../libs/platform.module.css';
import { OrchState, newState, validate, simulate, estimateWindow, buildManifest, buildPublishCmds, SCENARIOS } from '../libs/engine';
import { SEATS, SKILLS, KNOWS, TOOLS, WORKFLOWS, SEAT_MAP, SKILL_MAP, KNOW_MAP, DOMAINS } from '../libs/elements';

type Kind = 'station' | 'seat' | 'skill' | 'know' | 'tool';
interface Drag { kind: Kind; id: string }

const seatGroups = Array.from(new Set(SEATS.map(s => s.role)));
const GROUP_NAME: Record<string, string> = { 指挥: '指挥组', 专员: '工序组', 质检: '质检组', 修复: '修复组', 机动: '机动组', 前台: '服务组' };

function confOf(st: OrchState, sid: string): { c: 'green' | 'yellow' | 'red'; label: string } {
  const b = st.bind[sid];
  if (!b || !b.seats.length) return { c: 'yellow', label: '未配席' };
  const models = b.seats.map(x => SEAT_MAP[x]?.model).filter(Boolean);
  if (WORKFLOWS.find(w => w.id === sid)?.dual && (new Set(models).size < models.length || models.length < 2)) return { c: 'red', label: '<0.6 拦截' };
  if (!b.rules.length) return { c: 'yellow', label: '复核' };
  return { c: 'green', label: '>0.8' };
}
const confColor = (c: string) => c === 'green' ? '#37e05a' : c === 'yellow' ? '#ffc94d' : '#ff5d5d';

export default function Studio({ workspaceId }: { workspaceId?: string }) {
  const KEY = `dgp-studio-${workspaceId || 'default'}`;
  const stRef = useRef<OrchState>(newState());
  const [ver, setVer] = useState(0);
  const [picked, setPicked] = useState<Drag | null>(null);
  const [palTab, setPalTab] = useState<Kind>('station');
  const [hover, setHover] = useState<string | null>(null);
  const [mf, setMf] = useState<string>('');
  const [pubOut, setPubOut] = useState<string>('');
  const [sim, setSim] = useState<ReturnType<typeof simulate> | null>(null);

  useEffect(() => {
    try {
      const raw = localStorage.getItem(KEY);
      if (raw) stRef.current = { ...newState(), ...JSON.parse(raw) };
    } catch { /* 忽略 */ }
    setVer(v => v + 1);
  }, [KEY]);
  const st = stRef.current;
  const commit = () => { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch { /* */ } setVer(v => v + 1); };
  const v = useMemo(() => validate(st), [ver, st]);
  const est = estimateWindow(st);

  // ---- 编排操作 ----
  const addStation = (sid: string) => {
    if (WORKFLOWS.find(w => w.id === sid) && !st.stations.includes(sid)) {
      st.stations.push(sid);
      st.stations.sort((a, b) => Number(a.slice(1)) - Number(b.slice(1)));
      const w = WORKFLOWS.find(x => x.id === sid)!;
      st.bind[sid] = { seats: [...w.seats], skills: [...w.skills], knowledge: w.knowledge.map(k => ({ ...k })), rules: [...w.rules], tools: [...w.tools], tier: w.tier };
      commit();
    }
  };
  const delStation = (sid: string) => { st.stations = st.stations.filter(x => x !== sid); delete st.bind[sid]; commit(); };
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
    for (const s of st.stations) {
      const w = WORKFLOWS.find(x => x.id === s)!;
      st.bind[s] = { seats: [...w.seats], skills: [...w.skills], knowledge: w.knowledge.map(k => ({ ...k })), rules: [...w.rules], tools: [...w.tools], tier: w.tier };
    }
    commit();
  };
  const reset = () => { stRef.current = newState(); commit(); };

  // ---- 拖拽 ----
  const onDragStart = (e: React.DragEvent, d: Drag) => { e.dataTransfer.setData('text/plain', JSON.stringify(d)); setPicked(d); };
  const dropOn = (e: React.DragEvent, sid?: string, kind?: Kind) => {
    e.preventDefault(); setHover(null);
    let d = picked;
    try { d = JSON.parse(e.dataTransfer.getData('text/plain')); } catch { /* */ }
    if (!d) return;
    if (d.kind === 'station') { addStation(d.id); return; }
    if (sid && kind && d.kind === kind) bind(sid, kind, d.id);
    setPicked(null);
  };
  const slotClick = (sid: string, kind: Kind) => { if (picked && picked.kind === kind) { bind(sid, kind, picked.id); setPicked(null); } };

  const P = st.params;
  const setP = (k: keyof typeof P, val: string | number) => { (P as any)[k] = val; commit(); };

  return (
    <div style={{ display: 'grid', gridTemplateColumns: '215px 1fr 262px', gap: 10, height: '100%', minHeight: 0 }}>
      {/* 左：资源库（按类型分页签） */}
      <div className={`${styles.card} ${styles.scroll}`} style={{ overflowY: 'auto', padding: 10, display: 'flex', flexDirection: 'column', minHeight: 0 }}>
        <div className={styles.cardTitle} style={{ marginBottom: 6 }}>资源库<span className={styles.dim}>拖到画布/槽位</span></div>
        <div className={styles.tabs} style={{ marginBottom: 8 }}>
          {([['station', '工序'], ['seat', '席位'], ['skill', '技能'], ['know', '知识'], ['tool', '工具']] as [Kind, string][]).map(([k, label]) => {
            const n = k === 'station' ? WORKFLOWS.length : k === 'seat' ? SEATS.length : k === 'skill' ? SKILLS.length : k === 'know' ? KNOWS.length : TOOLS.length;
            return <button key={k} className={`${styles.tab} ${palTab === k ? styles.tabActive : ''}`} onClick={() => setPalTab(k)}>{label}·{n}</button>;
          })}
        </div>
        <div className={styles.palette} style={{ flex: 1, overflowY: 'auto', minHeight: 0 }}>
          {palTab === 'station' && WORKFLOWS.map(w => (
            <div key={w.id} draggable onDragStart={e => onDragStart(e, { kind: 'station', id: w.id })}
              onClick={() => setPicked(p => (p ? null : { kind: 'station', id: w.id }))}
              className={`${styles.palItem} ${picked?.kind === 'station' && picked.id === w.id ? styles.palPick : ''} ${st.stations.includes(w.id) ? styles.palUsed : ''}`}>
              <b>{w.id} {w.name}</b><div className={styles.dim} style={{ fontSize: 9.5 }}>{w.seats.join(',')} ｜ {w.tier}档 ｜ {w.outputs}</div>
            </div>
          ))}
          {palTab === 'seat' && seatGroups.map(g => (
            <div key={g}>
              <div className={styles.dim} style={{ margin: '6px 0 3px' }}>{GROUP_NAME[g] || g}</div>
              {SEATS.filter(x => x.role === g).map(x => (
                <div key={x.id} draggable onDragStart={e => onDragStart(e, { kind: 'seat', id: x.id })}
                  onClick={() => setPicked(p => (p && p.kind === 'seat' && p.id === x.id ? null : { kind: 'seat', id: x.id }))}
                  className={`${styles.palItem} ${picked?.kind === 'seat' && picked?.id === x.id ? styles.palPick : ''}`}>
                  <b>{x.id}</b><div className={styles.dim} style={{ fontSize: 9.5 }}>{x.name} ｜ {x.tier}档{x.model ? '·' + x.model.replace('Qwen', 'Q') : ''}</div>
                </div>
              ))}
            </div>
          ))}
          {palTab === 'skill' && SKILLS.map(x => (
            <div key={x.id} draggable onDragStart={e => onDragStart(e, { kind: 'skill', id: x.id })}
              onClick={() => setPicked(p => (p && p.kind === 'skill' && p.id === x.id ? null : { kind: 'skill', id: x.id }))}
              className={`${styles.palItem} ${picked?.kind === 'skill' && picked?.id === x.id ? styles.palPick : ''}`}>
              <b>{x.name}</b><div className={styles.dim} style={{ fontSize: 9.5 }}>{x.id} ｜ {x.station.join('/')} ｜ {x.out}</div>
            </div>
          ))}
          {palTab === 'know' && KNOWS.map(x => (
            <div key={x.id} draggable onDragStart={e => onDragStart(e, { kind: 'know', id: x.id })}
              onClick={() => setPicked(p => (p && p.kind === 'know' && p.id === x.id ? null : { kind: 'know', id: x.id }))}
              className={`${styles.palItem} ${picked?.kind === 'know' && picked?.id === x.id ? styles.palPick : ''}`}>
              <b>{x.name}</b><div className={styles.dim} style={{ fontSize: 9.5 }}>{x.id}@{x.version} ｜ {x.scale}</div>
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
            <button className={styles.qbtn} onClick={reset}>清空</button>
          </div>
          <div className={styles.dim} style={{ marginTop: 4 }}>
            {picked ? `已拾取：${picked.kind === 'station' ? '工序 ' : ''}${picked.id} —— 拖到目标或点击槽位放置` : '拖"工序模板"入下方画布建站；再拖 席位/技能/知识/工具 到站点槽位'} ｜ K19 估窗 {est.total_h}h
          </div>
        </div>
        <div className={`${styles.card} ${styles.canvas} ${styles.scroll}`}
          onDragOver={e => e.preventDefault()}
          onDrop={e => dropOn(e)}>
          {st.stations.length === 0 ? (
            <div className={styles.canvasEmpty}>画布为空 —— 从左侧拖一张工序模板到这里（或点击它再点画布）</div>
          ) : st.stations.map(sid => {
            const w = WORKFLOWS.find(x => x.id === sid)!;
            const b = st.bind[sid]; const cf = confOf(st, sid);
            return (
              <div key={sid} className={styles.stCard}>
                <div className={styles.stHead}>
                  <b style={{ color: '#37e05a' }}>{sid} {w.name}</b>
                  <span className={styles.confBadge} style={{ background: confColor(cf.c) }}>{cf.label}</span>
                  <span style={{ marginLeft: 'auto' }} />
                  <button className={styles.xbtn} onClick={() => delStation(sid)}>✕</button>
                </div>
                <div className={styles.slotRow}>
                  {([['seat', '席位'], ['skill', '技能'], ['know', '知识'], ['tool', '工具']] as [Kind, string][]).map(([kind, label]) => (
                    <div key={kind} className={`${styles.slot} ${hover === sid + kind ? styles.slotHot : ''}`}
                      onDragOver={e => { e.preventDefault(); setHover(sid + kind); }}
                      onDragLeave={() => setHover(null)}
                      onDrop={e => { e.stopPropagation(); dropOn(e, sid, kind); }}
                      onClick={() => slotClick(sid, kind)}>
                      <div className={styles.dim} style={{ fontSize: 9.5 }}>{label}+</div>
                      {(kind === 'seat' ? b.seats.map(x => ({ id: x, t: x }))
                        : kind === 'skill' ? b.skills.map(x => ({ id: x, t: SKILL_MAP[x]?.name || x }))
                          : kind === 'know' ? b.knowledge.map(k => ({ id: k.id, t: `${k.id}@${k.version || '?'}` }))
                            : b.tools.map(x => ({ id: x, t: x }))).map(chip => (
                        <span key={chip.id} className={styles.chipB}>
                          <span onClick={e => e.stopPropagation()}>{chip.t}</span>
                          <button className={styles.xbtn} style={{ padding: '0 2px' }} onClick={e => { e.stopPropagation(); unbind(sid, kind, chip.id); }}>✕</button>
                        </span>
                      ))}
                    </div>
                  ))}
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
          <div className={styles.cardTitle} style={{ marginBottom: 6 }}>验证 <span style={{ color: v.percent === 100 ? '#37e05a' : '#ffc94d' }}>{v.percent}%（{v.passed}/8）</span></div>
          {v.gates.map(g => (
            <div key={g.id} style={{ fontSize: 10.5, padding: '3px 0', borderBottom: '1px dashed #1c2b23' }}>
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
              {!sim.problems.length && <div style={{ color: '#37e05a' }}>✅ 无预测问题</div>}
            </div>
          ) : null}
        </div>
        {mf ? <div className={styles.card} style={{ padding: 10 }}><div className={styles.cardTitle} style={{ marginBottom: 4 }}>派发单预览</div><div style={{ fontSize: 9.5, whiteSpace: 'pre-wrap', color: '#9fb3a9', maxHeight: 220, overflow: 'auto' }}>{mf}</div></div> : null}
        {pubOut ? <div className={styles.card} style={{ padding: 10 }}><div className={styles.cardTitle} style={{ marginBottom: 4 }}>multica 命令（{pubOut.split('\n\n').length}条）</div><div style={{ fontSize: 9, whiteSpace: 'pre-wrap', color: '#9fb3a9', maxHeight: 200, overflow: 'auto' }}>{pubOut}</div></div> : null}
      </div>
    </div>
  );
}
