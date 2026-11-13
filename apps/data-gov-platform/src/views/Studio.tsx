// Studio.tsx — 任务中心 v4.0 ChatCanvas：一个聊天框 + 一块自由画布（ProcessOn AI绘图模式）
// 推翻令落地：撤左列资源库/槽位拖拽画布/右列验证/参数卡——讨论·拆解·图形化表达全在聊天×画布双核完成
// 内核保留：OrchState 单源/撤销栈/八门/沙盘/注册表/copilot大脑/决策卡/发布固化（经聊天流与画布工具条呈现）
import { useEffect, useMemo, useRef, useState } from 'react';
import styles from '../libs/platform.module.css';
import { OrchState, newState, validate, simulate, scenarioMap, stationBind, wfInfo } from '../libs/engine';
import type { Sim } from '../libs/engine';
import { reg } from '../libs/registry.ts';
import StudioCopilot from './StudioCopilot';
import PackEditor from './PackEditor';
import FlowCanvas from './FlowCanvas';

type Kind = 'seat' | 'skill' | 'know' | 'tool';

// ---------------- 节点检视器（业务五件套 ∪ 附属便签）——画布选中即出 ----------------
function NodeInspector(props: {
  st: OrchState; selSid: string | null; onSel: (sid: string | null) => void; commit: () => void;
  onDel: (sid: string) => void; onRestore: (sid: string) => void; onMove: (sid: string, dir: -1 | 1) => void;
}) {
  const { st, selSid, onSel, commit, onDel, onRestore, onMove } = props;
  const nodes = st.stations;
  const isAnnexSel = !!selSid && !nodes.includes(selSid!);
  const sel = selSid && !isAnnexSel ? selSid : null;
  const isCustom = !!sel && !reg().workflows.find(x => x.id === sel);
  const w = sel ? wfInfo(st, sel) : null;
  const b = sel ? (st.bind[sel] ||= stationBind(sel)) : null;
  const setMetaField = (field: 'name' | 'outputs', v: string) => {
    if (!sel || !v.trim()) return;
    if (isCustom) st.custom[sel] = { ...st.custom[sel], [field]: v };
    else st.meta[sel] = { ...(st.meta[sel] || {}), [field]: v };
    commit();
  };
  const addAsset = (kind: Kind, id: string) => {
    if (!b) return;
    if (kind === 'seat' && !b.seats.includes(id)) { b.seats.push(id); b.tier = b.seats.map(x => reg().seatMap[x]?.tier).filter(Boolean).join('×') || b.tier; }
    if (kind === 'skill' && !b.skills.includes(id)) b.skills.push(id);
    if (kind === 'know' && !b.knowledge.some(k => k.id === id)) b.knowledge.push({ id, version: reg().knowMap[id]?.version || '' });
    if (kind === 'tool' && !b.tools.includes(id)) b.tools.push(id);
    commit();
  };
  const rmAsset = (kind: Kind, id: string) => {
    if (!b) return;
    if (kind === 'seat') { b.seats = b.seats.filter(x => x !== id); b.tier = b.seats.map(x => reg().seatMap[x]?.tier).filter(Boolean).join('×'); }
    if (kind === 'skill') b.skills = b.skills.filter(x => x !== id);
    if (kind === 'know') b.knowledge = b.knowledge.filter(k => k.id !== id);
    if (kind === 'tool') b.tools = b.tools.filter(x => x !== id);
    commit();
  };
  const chipRow = (kind: Kind, label: string, all: { id: string; t: string }[]) => (
    <div className={styles.feRow}>
      <span className={styles.feLabel}>{label}</span>
      {(kind === 'seat' ? b!.seats.map(x => ({ id: x, t: x }))
        : kind === 'skill' ? b!.skills.map(x => ({ id: x, t: reg().skillMap[x]?.name || x }))
          : kind === 'know' ? b!.knowledge.map(k => ({ id: k.id, t: `${k.id}@${k.version || '?'}` }))
            : b!.tools.map(x => ({ id: x, t: x }))).map(c => (
        <span key={c.id} className={styles.chipB}>
          <span>{c.t.length > 12 ? c.t.slice(0, 12) + '…' : c.t}</span>
          <button className={styles.xbtn} style={{ padding: '0 2px' }} onClick={() => rmAsset(kind, c.id)}>✕</button>
        </span>
      ))}
      <select className={styles.feSel} value="" onChange={e => { if (e.target.value) addAsset(kind, e.target.value); }}>
        <option value="">＋</option>
        {all.filter(x => !(kind === 'seat' ? b!.seats : kind === 'skill' ? b!.skills : kind === 'know' ? b!.knowledge.map(k => k.id) : b!.tools).includes(x.id)).map(x => <option key={x.id} value={x.id}>{x.t}</option>)}
      </select>
    </div>
  );

  if (isAnnexSel && selSid && st.flow?.nodes?.[selSid]) {
    const nd = st.flow.nodes[selSid];
    return (
      <div className={styles.card} style={{ padding: '8px 10px', flexShrink: 0 }}>
        <div style={{ display: 'flex', gap: 5, alignItems: 'center', marginBottom: 5 }}>
          <b style={{ fontSize: 12 }}>{selSid} · 附属节点</b>
          <span className={styles.dim} style={{ fontSize: 10 }}>{nd.shape === 'note' ? '便签' : nd.shape === 'decision' ? '判断' : nd.shape === 'start' ? '开始' : '结束'}（画布可拖动/连线，双击改字）</span>
          <span style={{ marginLeft: 'auto' }}><button className={styles.qbtn} title="删除附属节点及其连线" onClick={() => { delete st.flow!.nodes![selSid]; st.flow!.edges = (st.flow!.edges || []).filter(e => e.from !== selSid && e.to !== selSid); commit(); onSel(null); }}>✕删节点</button></span>
        </div>
        <div className={styles.feRow}>
          <span className={styles.feLabel}>文字</span>
          <input className={styles.feInp} key={`t-${selSid}-${nd.text}`} style={{ flex: 1 }} defaultValue={nd.text || ''} onBlur={e => { nd.text = e.target.value || null; commit(); }} />
        </div>
      </div>
    );
  }
  if (!sel || !w || !b) return null;
  return (
    <div className={styles.card} style={{ padding: '8px 10px', flexShrink: 0 }}>
      <div style={{ display: 'flex', gap: 5, alignItems: 'center', marginBottom: 5, flexWrap: 'wrap' }}>
        <b style={{ fontSize: 12 }}>{sel} · 元数据编辑</b>
        <span className={styles.dim} style={{ fontSize: 10 }}>{isCustom ? '自建工序' : '内置工序（编辑存覆盖，⟲还原默认）'}</span>
        <span style={{ marginLeft: 'auto', display: 'flex', gap: 3 }}>
          <button className={styles.qbtn} title="业务顺序前移" onClick={() => onMove(sel, -1)}>◀</button>
          <button className={styles.qbtn} title="业务顺序后移" onClick={() => onMove(sel, 1)}>▶</button>
          {!isCustom ? <button className={styles.qbtn} title="还原默认五件套" onClick={() => onRestore(sel)}>⟲</button> : null}
          <button className={styles.qbtn} title="删除节点" onClick={() => { onDel(sel); onSel(null); }}>✕删</button>
          <button className={styles.qbtn} onClick={() => onSel(null)}>收起</button>
        </span>
      </div>
      <div className={styles.feRow}>
        <span className={styles.feLabel}>名称</span>
        <input className={styles.feInp} key={`n-${sel}-${w.name}`} style={{ width: 150 }} defaultValue={w.name} onBlur={e => setMetaField('name', e.target.value)} />
        <span className={styles.feLabel}>产物</span>
        <input className={styles.feInp} key={`o-${sel}-${w.outputs}`} style={{ width: 150 }} defaultValue={w.outputs} placeholder="→ 下游的信息流" onBlur={e => setMetaField('outputs', e.target.value)} />
        <span className={styles.feLabel}>档位</span>
        <select className={styles.feSel} value={b.tier.includes('重') ? '重' : b.tier.includes('省') ? '省' : '中'} onChange={e => { b.tier = e.target.value; commit(); }}>
          {['重', '中', '省'].map(x => <option key={x} value={x}>{x}</option>)}
        </select>
      </div>
      {chipRow('seat', '席位', reg().seats.map(x => ({ id: x.id, t: `${x.id} ${x.name}` })))}
      {chipRow('skill', '技能', reg().skills.map(x => ({ id: x.id, t: x.name })))}
      {chipRow('know', '知识', reg().knows.map(x => ({ id: x.id, t: `${x.id}@${x.version}` })))}
      {chipRow('tool', '工具', reg().tools.map(x => ({ id: x.id, t: `${x.id} ${x.name}` })))}
      <div className={styles.feRow}>
        <span className={styles.feLabel}>规则锚</span>
        <input className={styles.feInp} key={`r-${sel}-${(b.rules || []).join(',')}`} style={{ flex: 1 }} defaultValue={(b.rules || []).join(', ')} placeholder="逗号分隔，如 SP1, AS-01"
          onBlur={e => { b.rules = e.target.value.split(/[,，]/).map(x => x.trim()).filter(Boolean); commit(); }} />
      </div>
    </div>
  );
}

// ---------------- ChatCanvas 主组件 ----------------
export default function Studio({ workspaceId }: { workspaceId?: string }) {
  const KEY = `dgp-studio-${workspaceId || 'default'}`;
  const stRef = useRef<OrchState>(newState());
  const histRef = useRef<string[]>([]);
  const prevSnapRef = useRef<string>('');
  const [selSid, setSelSid] = useState<string | null>(null);
  const [packOpen, setPackOpen] = useState(false);
  const [ver, setVer] = useState(0);
  const [sim, setSim] = useState<Sim | null>(null);
  const [palOpen, setPalOpen] = useState(false);
  const [newName, setNewName] = useState('');

  useEffect(() => {
    try {
      const raw = localStorage.getItem(KEY);
      if (raw) stRef.current = { ...newState(), ...JSON.parse(raw) };
    } catch { /* */ }
    prevSnapRef.current = JSON.stringify(stRef.current);
    setVer(v => v + 1);
  }, [KEY]);
  useEffect(() => {
    const esc = (e: KeyboardEvent) => { if (e.key === 'Escape') setSelSid(null); };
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

  // ---- 编排内核（业务真源操作，供检视器/聊天AI共用） ----
  const addStation = (sid: string) => {
    if (reg().workflows.find(w => w.id === sid) && !st.stations.includes(sid)) {
      const at = selSid && st.stations.includes(selSid) ? st.stations.indexOf(selSid) + 1 : st.stations.length;
      st.stations.splice(at, 0, sid);
      st.bind[sid] = stationBind(sid);
      commit();
    }
  };
  const addCustomNode = (name: string) => {
    let n = 1; while (st.custom && st.custom[`CX-${n}`]) n++;
    const id = `CX-${n}`;
    (st.custom = st.custom || {})[id] = { id, name, outputs: '待定产物', duration_min: 45 };
    const at = selSid && st.stations.includes(selSid) ? st.stations.indexOf(selSid) + 1 : st.stations.length;
    st.stations.splice(at, 0, id);
    st.bind[id] = stationBind(id);
    commit();
  };
  const moveStation = (sid: string, dir: -1 | 1) => {
    const i = st.stations.indexOf(sid), j = i + dir;
    if (i < 0 || j < 0 || j >= st.stations.length) return;
    [st.stations[i], st.stations[j]] = [st.stations[j], st.stations[i]];
    commit();
  };
  const delStation = (sid: string) => { st.stations = st.stations.filter(x => x !== sid); delete st.bind[sid]; commit(); };
  const restoreStation = (sid: string) => { if (st.bind[sid]) { st.bind[sid] = stationBind(sid); commit(); } };
  const applyScenario = (name: string) => {
    st.stations = [...(scenarioMap()[name] || [])];
    st.bind = {};
    if (st.flow) st.flow = { ...st.flow, edges: [] };
    for (const s of st.stations) st.bind[s] = stationBind(s);
    commit();
  };
  const reset = () => { stRef.current = newState(); commit(); };
  const setP = (k: string, val: string | number | null) => { (st.params as any)[k] = val; commit(); };

  const P = st.params;
  return (
    <div style={{ display: 'grid', gridTemplateColumns: '390px 1fr', gap: 10, height: '100%', minHeight: 0 }}>
      {/* 左核：聊天框（讨论·拆解·改图指令·diff确认·决策卡·沙盘回流·发布台账） */}
      <div className={styles.chatCol}>
        <StudioCopilot st={st} ver={ver} ws={workspaceId || 'default'} commit={() => commit()}
          selSid={selSid} sim={sim} onRunSim={() => setSim(simulate(st))} />
      </div>

      {/* 右核：自由画布（ProcessOn式）+ 顶条 + 选中检视器 */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: 10, minHeight: 0 }}>
        <div className={styles.card} style={{ padding: '7px 10px', display: 'flex', flexWrap: 'wrap', gap: 6, alignItems: 'center', flexShrink: 0 }}>
          <span className={styles.confBadge} style={{ background: st.status === 'published' ? '#10b981' : '#94a3b8' }}>
            {st.status === 'published' ? `已发布 v${st.pub?.version}` : '草稿'}
          </span>
          <span className={styles.confBadge} style={{ background: v.percent === 100 ? '#10b981' : v.percent >= 60 ? '#f59e0b' : '#ef4444' }} title={v.gates.filter(g => !g.pass).map(g => `${g.id} ${g.detail}`).join('\n') || '八门全绿'}>
            八门 {v.percent}%
          </span>
          <input className={styles.inp} style={{ minWidth: 110, padding: '4px 8px' }} value={st.task || ''} placeholder="任务名" onChange={e => { st.task = e.target.value || null; commit(); }} />
          <input className={styles.inp} style={{ width: 66, padding: '4px 8px' }} type="number" value={P.tables} title="表数" onChange={e => setP('tables', Number(e.target.value) || 0)} />
          <select className={styles.inp} style={{ padding: '4px 6px' }} value={P.domain || ''} onChange={e => setP('domain', e.target.value || null)}>
            <option value="">域…</option>{reg().domains.map(d => <option key={d} value={d}>{d}</option>)}
          </select>
          <input className={styles.inp} style={{ width: 108, padding: '4px 8px' }} type="date" value={P.deadline || ''} onChange={e => setP('deadline', e.target.value || null)} />
          {Object.keys(scenarioMap()).map(s => <button key={s} className={styles.qbtn} onClick={() => applyScenario(s)}>{s}</button>)}
          <button className={styles.qbtn} onClick={() => setSim(simulate(st))}>▶沙盘</button>
          <button className={styles.undoBtn} onClick={undo} title="撤销">↩</button>
          <button className={styles.qbtn} onClick={reset}>🧹清空</button>
          <button className={styles.qbtn} onClick={() => setPackOpen(true)}>🧩资源包</button>
        </div>

        <NodeInspector st={st} selSid={selSid} onSel={setSelSid} commit={() => commit()}
          onDel={delStation} onRestore={restoreStation} onMove={moveStation} />

        <div style={{ flex: 1, minHeight: 0 }}>
          <FlowCanvas st={st} commit={() => commit()} selSid={selSid} onSel={setSelSid}
            extraTools={(
              <span style={{ position: 'relative', display: 'inline-block' }}>
                <button className={styles.cpChip} onClick={() => setPalOpen(o => !o)}>＋工序</button>
                {palOpen ? (
                  <div className={styles.fePal}>
                    <div className={styles.dim} style={{ fontSize: 10, padding: '3px 0' }}>加入流程（{reg().workflows.filter(x => !st.stations.includes(x.id)).length} 个在册）</div>
                    {reg().workflows.filter(x => !st.stations.includes(x.id)).map(x => (
                      <button key={x.id} className={styles.qbtn} style={{ textAlign: 'left' }} onClick={() => { addStation(x.id); setPalOpen(false); }}>{x.id} {x.name}</button>
                    ))}
                    <div style={{ display: 'flex', gap: 4, borderTop: '1px dashed #e2e8f0', paddingTop: 4, marginTop: 4 }}>
                      <input className={styles.feInp} style={{ flex: 1 }} placeholder="自建工序名…" value={newName} onChange={e => setNewName(e.target.value)} />
                      <button className={styles.qbtn} disabled={!newName.trim()} onClick={() => { addCustomNode(newName.trim()); setNewName(''); setPalOpen(false); }}>＋自建</button>
                    </div>
                  </div>
                ) : null}
              </span>
            )} />
        </div>
      </div>

      <PackEditor open={packOpen} onClose={() => setPackOpen(false)} onSaved={() => setVer(v => v + 1)} />
    </div>
  );
}
