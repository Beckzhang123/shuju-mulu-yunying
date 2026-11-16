// Studio.tsx — 任务中心（拖拽可视化编排画布）v3.1：v2十项交互 + 流程编排可折叠 + 节点边框自适应
import { useEffect, useMemo, useRef, useState } from 'react';
import styles from '../libs/platform.module.css';
import { OrchState, newState, validate, simulate, estimateWindow, buildManifest, buildPublishCmds, scenarioMap, stationBind, wfInfo } from '../libs/engine';
import { reg } from '../libs/registry.ts';
import StudioCopilot from './StudioCopilot';
import PackEditor from './PackEditor';

type Kind = 'station' | 'seat' | 'skill' | 'know' | 'tool';
interface Drag { kind: Kind; id: string }

const GROUP_NAME: Record<string, string> = { 指挥: '指挥组', 专员: '工序组', 质检: '质检组', 修复: '修复组', 机动: '机动组', 前台: '服务组' };
const SLOT_LABEL: Record<Kind, string> = { station: '', seat: '席位', skill: '技能', know: '知识', tool: '工具' };

function confOf(st: OrchState, sid: string): { c: 'green' | 'yellow' | 'red'; label: string } {
  const b = st.bind[sid];
  if (!b || !b.seats.length) return { c: 'yellow', label: '未配席' };
  const models = b.seats.map(x => reg().seatMap[x]?.model).filter(Boolean);
  if (reg().workflows.find(w => w.id === sid)?.dual && (new Set(models).size < models.length || models.length < 2)) return { c: 'red', label: '<0.6 拦截' };
  if (!b.rules.length) return { c: 'yellow', label: '复核' };
  return { c: 'green', label: '>0.8' };
}
const confColor = (c: string) => c === 'green' ? '#10b981' : c === 'yellow' ? '#f59e0b' : '#ef4444';

// ---- v2.5: 流程编排模块（可编辑：增删节点/自建节点/重排/元数据全字段编辑，与画布·八门·沙盘·AI共创共用同一状态源联动） ----
// v3.1: ①整卡可折叠（折叠态标题显示摘要，选中节点自动展开检视器）②节点边框按三行文字实宽自适应（夹逼122~210px）
const FLOW_GATES: Record<string, string> = { S6: '闸①互证', S9: '闸②抽检', S10: '闸③终审' }; // 出处：编排链路三道质量闸
const NW = 122, NMAX = 210, NH = 64, FGAP = 64, FPAD = 10, FPILL = 58;
const cut = (s: string, n: number) => (s.length > n ? s.slice(0, n) + '…' : s);
// v3.1: 节点边框自适应——按文字实宽伸缩（CJK≈字号、ASCII≈0.58×字号）
const isCJK = (ch: string) => /[⺀-鿿豈-﫿！-～]/.test(ch);
const textW = (s: string, fs: number) => [...s].reduce((a, c) => a + (isCJK(c) ? fs : fs * 0.62), 0); // 0.62=浏览器实测校准（小写0.47/W0.94，取安全值）
const fitCut = (s: string, fs: number, maxW: number) => { if (!s || textW(s, fs) <= maxW) return s; let t = s; while (t.length && textW(t + '…', fs) > maxW) t = t.slice(0, -1); return t + '…'; };

function FlowEditor(props: {
  st: OrchState; selSid: string | null; onSel: (sid: string | null) => void; commit: () => void;
  onAdd: (sid: string) => void; onAddCustom: (name: string) => void; onDel: (sid: string) => void;
  onRestore: (sid: string) => void; onMove: (sid: string, dir: -1 | 1) => void;
}) {
  const { st, selSid, onSel, commit, onAdd, onAddCustom, onDel, onRestore, onMove } = props;
  const [palOpen, setPalOpen] = useState(false);
  const [newName, setNewName] = useState('');
  const [open, setOpen] = useState(true); // v3.1: 流程编排可折叠——折叠给画布让高，选中节点自动展开检视器
  useEffect(() => { if (selSid) setOpen(true); }, [selSid]);
  const nodes = st.stations;
  const sel = selSid && nodes.includes(selSid) ? selSid : null;
  const isCustom = !!sel && !reg().workflows.find(x => x.id === sel);
  const w = sel ? wfInfo(st, sel) : null;
  const b = sel ? (st.bind[sel] ||= stationBind(sel)) : null;
  // v3.1: 每站边框宽度=三行文字实宽最大值+左右内边距，夹逼 [NW, NMAX]；坐标按实际宽度累加（不再等距）
  const widths = nodes.map(sid => {
    const w0 = wfInfo(st, sid), bb = st.bind[sid];
    const l1 = `${sid} ${w0.name}`;
    const l2 = `${(bb?.seats || [])[0] || '未配席'} · ${bb?.tier || '—'}`;
    const l3 = `技${(bb?.skills || []).length} 知${(bb?.knowledge || []).length} 工${(bb?.tools || []).length} 规${(bb?.rules || []).length} ｜ ${w0.outputs || '—'}`;
    return Math.min(NMAX, Math.max(NW, Math.round(Math.max(textW(l1, 10.5), textW(l2, 9), textW(l3, 8.5)) + 16)));
  });
  const xs: number[] = [];
  let runX = FPAD + FPILL + FGAP;
  nodes.forEach((_, i) => { xs[i] = runX; runX += widths[i] + FGAP; });
  const endX = nodes.length ? runX : FPAD + FPILL + FGAP;
  const totalW = endX + FPILL + FPAD;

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
          <span>{cut(c.t, 12)}</span>
          <button className={styles.xbtn} style={{ padding: '0 2px' }} onClick={() => rmAsset(kind, c.id)}>✕</button>
        </span>
      ))}
      <select className={styles.feSel} value="" onChange={e => { if (e.target.value) addAsset(kind, e.target.value); }}>
        <option value="">＋</option>
        {all.filter(x => !(kind === 'seat' ? b!.seats : kind === 'skill' ? b!.skills : kind === 'know' ? b!.knowledge.map(k => k.id) : b!.tools).includes(x.id)).map(x => <option key={x.id} value={x.id}>{x.t}</option>)}
      </select>
    </div>
  );

  return (
    <div className={styles.card} style={{ padding: '8px 10px', flexShrink: 0 }}>
      <div className={styles.cardTitle} style={{ marginBottom: open ? 4 : 0, fontSize: 12, cursor: 'pointer', userSelect: 'none' }}
        onClick={() => setOpen(v => !v)} title={open ? '点击折叠流程编排（给画布让高）' : '点击展开流程编排'}>
        <span style={{ fontSize: 10 }}>{open ? '▾' : '▸'} 🔗 流程编排</span>
        <span className={styles.dim} style={{ fontWeight: 400 }}>
          {open ? '节点可增删/重排/编辑元数据 · 与画布·八门·沙盘·AI共创实时联动 · ↩撤销同栈'
            : nodes.length
              ? `${nodes.length} 站 · ${nodes[0]} → ${nodes[nodes.length - 1]} · 八门 ${validate(st).passed}/8 · K19 ${estimateWindow(st).total_h}h`
              : '流程为空'}
        </span>
        <span style={{ marginLeft: 'auto', position: 'relative' }} onClick={e => e.stopPropagation()}>
          <button className={styles.qbtn} onClick={() => setPalOpen(v => !v)}>＋节点</button>
          {palOpen ? (
            <div className={styles.fePal}>
              <div className={styles.dim} style={{ fontSize: 10, padding: '3px 0' }}>插入到{sel ? `「${sel}」之后` : '流程末尾'}</div>
              {reg().workflows.filter(x => !nodes.includes(x.id)).map(x => (
                <button key={x.id} className={styles.qbtn} style={{ textAlign: 'left' }} onClick={() => { onAdd(x.id); setPalOpen(false); }}>{x.id} {x.name}</button>
              ))}
              <div style={{ display: 'flex', gap: 4, borderTop: '1px dashed #e2e8f0', paddingTop: 4, marginTop: 4 }}>
                <input className={styles.feInp} style={{ flex: 1 }} placeholder="自建节点名…" value={newName} onChange={e => setNewName(e.target.value)} />
                <button className={styles.qbtn} disabled={!newName.trim()} onClick={() => { onAddCustom(newName.trim()); setNewName(''); setPalOpen(false); }}>＋自建</button>
              </div>
            </div>
          ) : null}
        </span>
      </div>
      {open && !nodes.length ? (
        <div className={styles.dim} style={{ fontSize: 11, padding: '6px 0' }}>流程为空——点「＋节点」添加工序或自建节点</div>
      ) : open ? (
        <div className={styles.scroll} style={{ overflowX: 'auto' }}>
          <svg width={totalW} height={96} style={{ display: 'block' }}>
            <defs>
              <marker id="fl-arrow" markerWidth="7" markerHeight="7" refX="6" refY="3" orient="auto"><polygon points="0 0, 7 3, 0 6" fill="#94a3b8" /></marker>
            </defs>
            <g><title>入口三路：@Mika 分拣 / Autopilot 定时建单 / 看板哨兵催办</title>
              <rect x={FPAD} y={30} width={FPILL} height={24} rx={12} fill="#f1f5f9" stroke="#cbd5e1" />
              <text x={FPAD + FPILL / 2} y={45} textAnchor="middle" fontSize={9.5} fill="#475569">入口三路</text>
            </g>
            <line x1={FPAD + FPILL} y1={42} x2={xs[0] ?? FPAD + FPILL + FGAP} y2={42} stroke="#94a3b8" strokeWidth={1.2} markerEnd="url(#fl-arrow)" />
            {nodes.map((sid, i) => {
              const w0 = wfInfo(st, sid);
              const bb = st.bind[sid]; const cf = confOf(st, sid);
              const nx = xs[i]; const nw = widths[i]; const isSel = sel === sid; // v3.1: 逐站变宽坐标
              const tip = [
                `${sid} ${w0.name}`, `席位：${(bb?.seats || []).join(',') || '—'}（${bb?.tier || '—'}档）`,
                `技能：${(bb?.skills || []).join(',') || '—'}`,
                `知识：${(bb?.knowledge || []).map(k => `${k.id}@${k.version || '?'}`).join(';') || '—'}`,
                `工具：${(bb?.tools || []).join(',') || '—'}`, `规则锚：${(bb?.rules || []).slice(0, 3).join(';') || '—'}`, `产物：${w0.outputs}`,
              ].join('\n');
              const arrow = i < nodes.length - 1 ? (() => {
                const ax1 = nx + nw, ax2 = xs[i + 1];
                return (
                  <g>
                    <line x1={ax1} y1={42} x2={ax2} y2={42} stroke="#94a3b8" strokeWidth={1.2} markerEnd="url(#fl-arrow)" />
                    <text x={(ax1 + ax2) / 2} y={34} textAnchor="middle" fontSize={8.5} fill="#059669">{cut(w0.outputs, 8)}</text>
                  </g>
                );
              })() : null;
              return (
                <g key={sid} onClick={() => onSel(isSel ? null : sid)} style={{ cursor: 'pointer' }}>
                  <title>{tip}</title>
                  {FLOW_GATES[sid] ? (
                    <g><rect x={nx + nw / 2 - 27} y={2} width={54} height={14} rx={7} fill="#ecfdf5" stroke="#a7f3d0" />
                      <text x={nx + nw / 2} y={12} textAnchor="middle" fontSize={8.5} fill="#047857">{FLOW_GATES[sid]}</text></g>
                  ) : null}
                  <rect x={nx} y={20} width={nw} height={NH} rx={10} fill="#fff" stroke={confColor(cf.c)} strokeWidth={isSel ? 2.4 : 1.2} />
                  {isSel ? <rect x={nx - 2} y={18} width={nw + 4} height={NH + 4} rx={11} fill="none" stroke="#10b981" strokeDasharray="3 3" /> : null}
                  <text x={nx + 8} y={37} fontSize={10.5} fontWeight={700} fill="#0f172a">{fitCut(`${sid} ${w0.name}`, 10.5, nw - 16)}</text>
                  <text x={nx + 8} y={51} fontSize={9} fill="#64748b">{fitCut(`${(bb?.seats || [])[0] || '未配席'} · ${bb?.tier || '—'}`, 9, nw - 16)}</text>
                  <text x={nx + 8} y={64} fontSize={8.5} fill="#94a3b8">{fitCut(`技${(bb?.skills || []).length} 知${(bb?.knowledge || []).length} 工${(bb?.tools || []).length} 规${(bb?.rules || []).length} ｜ ${w0.outputs || '—'}`, 8.5, nw - 16)}</text>
                  {arrow}
                </g>
              );
            })}
            <g>
              <line x1={endX - FGAP} y1={42} x2={endX} y2={42} stroke="#94a3b8" strokeWidth={1.2} markerEnd="url(#fl-arrow)" />
              <text x={endX - FGAP / 2} y={34} textAnchor="middle" fontSize={8.5} fill="#059669">{cut(wfInfo(st, nodes[nodes.length - 1]).outputs || '交付包', 8)}</text>
            </g>
            <rect x={endX} y={30} width={FPILL} height={24} rx={12} fill="#ecfdf5" stroke="#a7f3d0" />
            <text x={endX + FPILL / 2} y={45} textAnchor="middle" fontSize={9.5} fill="#047857">发布交付</text>
          </svg>
        </div>
      ) : null}
      {open && sel && w && b ? (
        <div className={styles.feBox}>
          <div style={{ display: 'flex', gap: 5, alignItems: 'center', marginBottom: 5 }}>
            <b style={{ fontSize: 12 }}>{sel} · 元数据编辑</b>
            <span className={styles.dim} style={{ fontSize: 10 }}>{isCustom ? '自建节点' : '内置工序（编辑存覆盖，⟲还原默认）'}</span>
            <span style={{ marginLeft: 'auto', display: 'flex', gap: 3 }}>
              <button className={styles.qbtn} title="前移" onClick={() => onMove(sel, -1)}>◀</button>
              <button className={styles.qbtn} title="后移" onClick={() => onMove(sel, 1)}>▶</button>
              {!isCustom ? <button className={styles.qbtn} title="还原默认五件套" onClick={() => onRestore(sel)}>⟲</button> : null}
              <button className={styles.qbtn} title="删除节点" onClick={() => { onDel(sel); onSel(null); }}>✕删</button>
              <button className={styles.qbtn} title="收起检视器" onClick={() => onSel(null)}>收起</button>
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
      ) : null}
    </div>
  );
}
const defaultBind = (sid: string) => stationBind(sid);

export default function Studio({ workspaceId }: { workspaceId?: string }) {
  const KEY = `dgp-studio-${workspaceId || 'default'}`;
  const stRef = useRef<OrchState>(newState());
  const histRef = useRef<string[]>([]);
  const prevSnapRef = useRef<string>(''); // v2.4：撤销栈存"变更前"快照（修off-by-one），AI批量落图=一次快照
  const [selSid, setSelSid] = useState<string | null>(null);
  const [packOpen, setPackOpen] = useState(false);
  const seatGroups = Array.from(new Set(reg().seats.map(s => s.role)));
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

  // ---- 编排操作（v2.5: 插入到选中节点之后，顺序=流程顺序，重排在流程编排模块） ----
  const addStation = (sid: string) => {
    if (reg().workflows.find(w => w.id === sid) && !st.stations.includes(sid)) {
      const at = selSid && st.stations.includes(selSid) ? st.stations.indexOf(selSid) + 1 : st.stations.length;
      st.stations.splice(at, 0, sid);
      st.bind[sid] = defaultBind(sid);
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
  const restoreStation = (sid: string) => { if (st.bind[sid]) { st.bind[sid] = defaultBind(sid); commit(); } };
  const bind = (sid: string, kind: Kind, id: string) => {
    const b = st.bind[sid]; if (!b) return;
    if (kind === 'seat') { if (!b.seats.includes(id)) b.seats.push(id); b.tier = b.seats.map(x => reg().seatMap[x]?.tier).filter(Boolean).join('×') || b.tier; }
    if (kind === 'skill' && !b.skills.includes(id)) b.skills.push(id);
    if (kind === 'know' && !b.knowledge.some(k => k.id === id)) b.knowledge.push({ id, version: reg().knowMap[id]?.version || (id === '官方模板原件' ? '现行口径' : '') });
    if (kind === 'tool' && !b.tools.includes(id)) b.tools.push(id);
    commit();
  };
  const unbind = (sid: string, kind: Kind, id: string) => {
    const b = st.bind[sid]; if (!b) return;
    if (kind === 'seat') { b.seats = b.seats.filter(x => x !== id); b.tier = b.seats.map(x => reg().seatMap[x]?.tier).filter(Boolean).join('×'); }
    if (kind === 'skill') b.skills = b.skills.filter(x => x !== id);
    if (kind === 'know') b.knowledge = b.knowledge.filter(k => k.id !== id);
    if (kind === 'tool') b.tools = b.tools.filter(x => x !== id);
    commit();
  };
  const applyScenario = (name: string) => {
    st.stations = [...(scenarioMap()[name] || [])];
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
      : kind === 'skill' ? b.skills.map(x => ({ id: x, t: reg().skillMap[x]?.name || x }))
        : kind === 'know' ? b.knowledge.map(k => ({ id: k.id, t: `${k.id}@${k.version || '?'}` }))
          : b.tools.map(x => ({ id: x, t: x })));
  };

  return (
    <div style={{ display: 'grid', gridTemplateColumns: cpOpen ? '210px 1fr 250px 336px' : '215px 1fr 262px', gap: 10, height: '100%', minHeight: 0 }}>
      {/* 左：资源库（分类型页签） */}
      <div className={`${styles.card} ${styles.scroll}`} style={{ overflowY: 'auto', padding: 10, display: 'flex', flexDirection: 'column', minHeight: 0 }}>
        <div className={styles.cardTitle} style={{ marginBottom: 6 }}>资源库<span className={styles.dim}>点击或拖拽</span>
          <button className={styles.qbtn} style={{ marginLeft: 'auto', padding: '2px 8px' }} title="工序/席位/技能/知识/工具/场景 全可编辑（平台不再限定S0-S12）" onClick={() => setPackOpen(true)}>🧩资源包</button>
        </div>
        <div className={styles.tabs} style={{ marginBottom: 8 }}>
          {([['station', '工序'], ['seat', '席位'], ['skill', '技能'], ['know', '知识'], ['tool', '工具']] as [Kind, string][]).map(([k, label]) => {
            const n = k === 'station' ? reg().workflows.length : k === 'seat' ? reg().seats.length : k === 'skill' ? reg().skills.length : k === 'know' ? reg().knows.length : reg().tools.length;
            return <button key={k} className={`${styles.tab} ${palTab === k ? styles.tabActive : ''}`} onClick={() => setPalTab(k)}>{label}·{n}</button>;
          })}
        </div>
        <div className={styles.palette} style={{ flex: 1, overflowY: 'auto', minHeight: 0 }}>
          {palTab === 'station' && reg().workflows.map(w => (
            <div key={w.id} draggable onDragStart={e => onDragStart(e, { kind: 'station', id: w.id })}
              onClick={() => addStation(w.id)} title="单击即建站，也可拖入画布"
              className={`${styles.palItem} ${st.stations.includes(w.id) ? styles.palUsed : ''}`}>
              <b>{w.id} {w.name}</b><div className={styles.dim} style={{ fontSize: 9.5 }}>{w.seats.join(',')} ｜ {w.tier}档 ｜ 点击建站</div>
            </div>
          ))}
          {palTab === 'seat' && seatGroups.map(g => (
            <div key={g}>
              <div className={styles.dim} style={{ margin: '6px 0 3px' }}>{GROUP_NAME[g] || g}</div>
              {reg().seats.filter(x => x.role === g).map(x => (
                <div key={x.id} draggable onDragStart={e => onDragStart(e, { kind: 'seat', id: x.id })}
                  onClick={() => setPicked(p => (p && p.kind === 'seat' && p.id === x.id ? null : { kind: 'seat', id: x.id }))}
                  className={`${styles.palItem} ${picked?.kind === 'seat' && picked?.id === x.id ? styles.palPick : ''}`}>
                  <b>{x.id}</b><div className={styles.dim} style={{ fontSize: 9.5 }}>{x.name} ｜ {x.tier}档</div>
                </div>
              ))}
            </div>
          ))}
          {palTab === 'skill' && reg().skills.map(x => (
            <div key={x.id} draggable onDragStart={e => onDragStart(e, { kind: 'skill', id: x.id })}
              onClick={() => setPicked(p => (p && p.kind === 'skill' && p.id === x.id ? null : { kind: 'skill', id: x.id }))}
              className={`${styles.palItem} ${picked?.kind === 'skill' && picked?.id === x.id ? styles.palPick : ''}`}>
              <b>{x.name}</b><div className={styles.dim} style={{ fontSize: 9.5 }}>{x.id} ｜ {x.station.join('/')}</div>
            </div>
          ))}
          {palTab === 'know' && reg().knows.map(x => (
            <div key={x.id} draggable onDragStart={e => onDragStart(e, { kind: 'know', id: x.id })}
              onClick={() => setPicked(p => (p && p.kind === 'know' && p.id === x.id ? null : { kind: 'know', id: x.id }))}
              className={`${styles.palItem} ${picked?.kind === 'know' && picked?.id === x.id ? styles.palPick : ''}`}>
              <b>{x.name}</b><div className={styles.dim} style={{ fontSize: 9.5 }}>{x.id}@{x.version}</div>
            </div>
          ))}
          {palTab === 'tool' && reg().tools.map(x => (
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
              <option value="">域…</option>{reg().domains.map(d => <option key={d} value={d}>{d}</option>)}
            </select>
            <input className={styles.inp} style={{ width: 60 }} type="number" value={P.shards} min={1} title="分片" onChange={e => setP('shards', Number(e.target.value) || 1)} />
            <input className={styles.inp} style={{ width: 130 }} type="date" value={P.deadline || ''} onChange={e => setP('deadline', e.target.value || null)} />
            {Object.keys(scenarioMap()).map(s => <button key={s} className={styles.qbtn} onClick={() => applyScenario(s)}>{s}</button>)}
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
        {/* v2.5.1: 流程编排模块（画布上方：可编辑节点链×信息流×检视器，与画布/八门/沙盘/AI共创联动） */}
        <FlowEditor st={st} selSid={selSid} onSel={setSelSid} commit={() => commit()}
          onAdd={addStation} onAddCustom={addCustomNode} onDel={delStation} onRestore={restoreStation} onMove={moveStation} />
        <div ref={canvasRef} className={`${styles.card} ${styles.canvas} ${styles.scroll}`}
          onDragOver={e => canvasDragOver(e)}
          onDrop={e => dropOnCanvas(e)}
          onClick={e => { if (e.target === e.currentTarget) setPicked(null); }}>
          {st.stations.length === 0 ? (
            <div className={styles.canvasEmpty}>画布为空 —— 单击左侧任一工序卡立即建站（或拖入此处）</div>
          ) : st.stations.map((sid, i) => {
            const w = wfInfo(st, sid);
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

      <PackEditor open={packOpen} onClose={() => setPackOpen(false)} onSaved={() => setVer(v => v + 1)} />

      {/* AI共创侧栏（三通道/决策卡/发布固化/台账沉淀） */}
      <StudioCopilot
        st={st} ver={ver} ws={workspaceId || 'default'} open={cpOpen} onClose={() => setCpOpen(false)}
        commit={() => commit()} selSid={selSid} sim={sim}
        onRunSim={() => setSim(simulate(st))}
      />
    </div>
  );
}
