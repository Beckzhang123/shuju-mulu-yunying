// FlowCanvas.tsx — ProcessOn式自由画布（v3.1）：节点拖放定位＋锚点拖出连线＋缩放平移＋形状体系＋双击编辑＋连线标签
// 边界：业务真源仍是 stations/bind（八门/沙盘/copilot 照旧）；flow 层只承载坐标/连线/便签，随DSL固化
import type { ReactNode } from 'react';
import { useEffect, useRef, useState } from 'react';
import styles from '../libs/platform.module.css';
import type { OrchState, FlowEdge, FlowNode, FlowShape } from '../libs/engine.ts';
import { wfInfo } from '../libs/engine.ts';
import { reg } from '../libs/registry.ts';

const NW = 132, NH = 64, ANN_W = 118, ANN_H = 54, GAP_X = 186;
const FLOW_GATES: Record<string, string> = { S6: '闸①互证', S9: '闸②抽检', S10: '闸③终审' };
const cut = (s: string, n: number) => (s.length > n ? s.slice(0, n) + '…' : s);

function confOf(st: OrchState, sid: string): 'green' | 'yellow' | 'red' {
  const b = st.bind[sid];
  if (!b || !b.seats.length) return 'yellow';
  const models = b.seats.map(x => reg().seatMap[x]?.model).filter(Boolean);
  if (reg().wfMap[sid]?.dual && (new Set(models).size < models.length || models.length < 2)) return 'red';
  if (!b.rules.length) return 'yellow';
  return 'green';
}
const confColor = (c: string) => c === 'green' ? '#10b981' : c === 'yellow' ? '#f59e0b' : '#ef4444';

export default function FlowCanvas(props: { st: OrchState; commit: () => void; selSid: string | null; onSel: (sid: string | null) => void; extraTools?: ReactNode }) {
  const { st, commit, selSid, onSel } = props;
  const [zoom, setZoom] = useState(1);
  const [pan, setPan] = useState({ x: 20, y: 14 });
  const [grid, setGrid] = useState(true);
  const [hoverSid, setHoverSid] = useState<string | null>(null);
  const [drag, setDrag] = useState<{ sid: string; ox: number; oy: number } | null>(null);
  const [link, setLink] = useState<{ from: string; x: number; y: number } | null>(null);
  const [selEdge, setSelEdge] = useState<number>(-1);
  const [editing, setEditing] = useState<{ id: string; kind: 'text' | 'label'; idx: number; value: string } | null>(null);
  const wrapRef = useRef<HTMLDivElement>(null);
  const svgRef = useRef<SVGSVGElement>(null);

  // ---- 布局解析：flow坐标 ∪ 自动脊柱；edges空=自动相邻连线 ----
  const stations = st.stations;
  const annexes = Object.entries(st.flow?.nodes || {}).filter(([, n]) => n.shape === 'note' || n.shape === 'decision' || n.shape === 'start' || n.shape === 'end');
  const posOf = (sid: string, i: number): { x: number; y: number } => {
    const f = st.flow?.nodes?.[sid];
    return f ? { x: f.x, y: f.y } : { x: 70 + i * GAP_X, y: 90 };
  };
  const annPos = (id: string): { x: number; y: number } => ({ x: st.flow?.nodes?.[id]?.x ?? 300, y: st.flow?.nodes?.[id]?.y ?? 10 });
  const nodeBox = (sid: string): { x: number; y: number; w: number; h: number; cx: number; cy: number } => {
    const isAnnex = !stations.includes(sid);
    const p = isAnnex ? annPos(sid) : posOf(sid, stations.indexOf(sid));
    const w = isAnnex ? ANN_W : NW, h = isAnnex ? ANN_H : NH;
    return { x: p.x, y: p.y, w, h, cx: p.x + w / 2, cy: p.y + h / 2 };
  };
  const edges: FlowEdge[] = (st.flow?.edges || []).length ? st.flow!.edges! : stations.slice(0, -1).map((s, i) => ({ from: s, to: stations[i + 1], label: cut(wfInfo(st, s).outputs || '', 10) }));
  const allNodeIds = [...stations, ...annexes.map(([id]) => id)];

  const ensureFlow = () => (st.flow = st.flow || { nodes: {}, edges: [] });
  const svgPt = (e: { clientX: number; clientY: number }) => {
    const r = svgRef.current!.getBoundingClientRect();
    return { x: (e.clientX - r.left - pan.x) / zoom, y: (e.clientY - r.top - pan.y) / zoom };
  };
  const anchorPt = (b: { x: number; y: number; w: number; h: number; cx: number; cy: number }, toward: { cx: number; cy: number }) => {
    const dx = toward.cx - b.cx, dy = toward.cy - b.cy;
    if (Math.abs(dx) * b.h > Math.abs(dy) * b.w) return { x: dx > 0 ? b.x + b.w : b.x, y: b.cy };
    return { x: b.cx, y: dy > 0 ? b.y + b.h : b.y };
  };

  // ---- 交互 ----
  const onWheel = (e: React.WheelEvent) => {
    e.preventDefault();
    const factor = e.deltaY < 0 ? 1.1 : 0.9;
    const z = Math.min(2, Math.max(0.4, zoom * factor));
    const r = svgRef.current!.getBoundingClientRect();
    const mx = e.clientX - r.left, my = e.clientY - r.top;
    setPan({ x: mx - (mx - pan.x) * (z / zoom), y: my - (my - pan.y) * (z / zoom) });
    setZoom(Math.round(z * 100) / 100);
  };
  const panState = useRef<{ x: number; y: number; px: number; py: number } | null>(null);
  const onMouseMove = (e: React.MouseEvent) => {
    const p = svgPt(e);
    if (drag) {
      ensureFlow();
      st.flow!.nodes![drag.sid] = { ...(st.flow!.nodes![drag.sid] || { x: p.x - drag.ox, y: p.y - drag.oy }), x: p.x - drag.ox, y: p.y - drag.oy };
      props.commit(); // 拖动中实时重绘；快照粒度=每帧（撤销栈会挤压，落点时刻在下一次业务操作前可容忍）
    } else if (link) setLink({ ...link, x: p.x, y: p.y });
    else if (panState.current) setPan({ x: panState.current.x + (e.clientX - panState.current.px), y: panState.current.y + (e.clientY - panState.current.py) });
  };
  const endInteraction = (e: React.MouseEvent) => {
    if (drag) setDrag(null);
    panState.current = null;
    if (link) {
      const el = (e.target as Element).closest?.('[data-sid]');
      const to = el?.getAttribute('data-sid');
      if (to && to !== link.from) {
        ensureFlow();
        const es = st.flow!.edges!;
        if (!es.some(x => x.from === link.from && x.to === to)) { es.push({ from: link.from, to, label: null }); props.commit(); }
      }
      setLink(null);
    }
  };
  const addAnnex = (shape: FlowShape, text: string) => {
    ensureFlow();
    let n = 1; while (st.flow!.nodes![`N${n}`]) n++;
    const id = `N${n}`;
    st.flow!.nodes![id] = { x: 70 + (allNodeIds.length % 5) * 60, y: 190 + Math.floor(allNodeIds.length / 5) * 70, shape, text };
    props.commit();
  };
  const delAnnex = (id: string) => {
    if (!st.flow?.nodes) return;
    delete st.flow.nodes[id];
    if (st.flow.edges) st.flow.edges = st.flow.edges.filter(e => e.from !== id && e.to !== id);
    props.commit();
    onSel(null);
  };
  const autoLayout = () => { st.flow = null; props.commit(); }; // ⟲ 回归自动脊柱
  const fitView = () => {
    if (!allNodeIds.length) return;
    const boxes = allNodeIds.map(nodeBox);
    const x0 = Math.min(...boxes.map(b => b.x)) - 40, y0 = Math.min(...boxes.map(b => b.y)) - 30;
    const x1 = Math.max(...boxes.map(b => b.x + b.w)) + 40, y1 = Math.max(...boxes.map(b => b.y + b.h)) + 30;
    const r = wrapRef.current!.getBoundingClientRect();
    const z = Math.min(1.4, Math.max(0.4, Math.min((r.width - 20) / (x1 - x0), (r.height - 20) / (y1 - y0))));
    setZoom(Math.round(z * 100) / 100);
    setPan({ x: 10 - x0 * z, y: 10 - y0 * z });
  };
  const applyEdit = () => {
    if (!editing) return;
    ensureFlow();
    if (editing.kind === 'text') {
      const n = st.flow!.nodes![editing.id];
      if (n) n.text = editing.value || null;
    } else {
      const e0 = st.flow!.edges!;
      if (e0[editing.idx]) e0[editing.idx].label = editing.value || null;
    }
    props.commit();
    setEditing(null);
  };
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const tag = (e.target as HTMLElement)?.tagName;
      if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;
      if (e.key === 'Delete' || e.key === 'Backspace') {
        if (selEdge >= 0 && st.flow?.edges) { st.flow.edges.splice(selEdge, 1); commit(); setSelEdge(-1); }
        else if (selSid && !stations.includes(selSid)) delAnnex(selSid);
      }
      if (e.key === 'Escape') { setLink(null); setDrag(null); onSel(null); setSelEdge(-1); }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [selEdge, selSid, st.flow, stations]);

  const toolbarBtn = (label: string, title: string, fn: () => void) => <button className={styles.cpChip} title={title} onClick={fn}>{label}</button>;
  const edgeOverlayPos = (i: number) => {
    const e0 = edges[i]; const a = nodeBox(e0.from), b = nodeBox(e0.to);
    const mx = ((a.cx + b.cx) / 2) * zoom + pan.x, my = ((a.cy + b.cy) / 2 - 12) * zoom + pan.y;
    return { left: mx, top: my };
  };

  return (
    <div ref={wrapRef} className={styles.fcWrap} style={{ position: 'relative', height: '100%', display: 'flex', flexDirection: 'column' }}>
      <div className={styles.fcBar}>
        {props.extraTools}
        <span style={{ width: 8 }} />
        {toolbarBtn('＋便签', '自由注释节点（ProcessOn便签）', () => addAnnex('note', '双击编辑'))}
        {toolbarBtn('＋判断', '菱形判断/分支节点', () => addAnnex('decision', '判断'))}
        {toolbarBtn('＋开始', '开始胶囊', () => addAnnex('start', '开始'))}
        {toolbarBtn('＋结束', '结束胶囊', () => addAnnex('end', '结束'))}
        <span style={{ width: 8 }} />
        {toolbarBtn('−', '缩小', () => setZoom(z => Math.max(0.4, Math.round(z * 0.9 * 100) / 100)))}
        <span className={styles.dim} style={{ fontSize: 10, minWidth: 34, textAlign: 'center' }}>{Math.round(zoom * 100)}%</span>
        {toolbarBtn('＋', '放大', () => setZoom(z => Math.min(2, Math.round(z * 1.1 * 100) / 100)))}
        {toolbarBtn('⤢适应', '缩放到完整流程', fitView)}
        {toolbarBtn(grid ? '⊞网格' : '□网格', '网格吸附显示', () => setGrid(g => !g))}
        {toolbarBtn('⟲自动排列', '清空自定义坐标与连线，回归自动脊柱布局', autoLayout)}
        <span className={styles.dim} style={{ fontSize: 10, marginLeft: 'auto' }}>拖节点=定位 · 拉锚点=连线 · 双击=编辑 · 点线+Del=删线 · 滚轮=缩放 · 拖背景=平移</span>
      </div>
      <svg ref={svgRef} className={styles.fcSvg} style={{ width: '100%', flex: 1, minHeight: 0, display: 'block', background: grid ? 'radial-gradient(circle, #dbe3ec 1px, transparent 1px) 0 0/16px 16px' : '#f6f8fa', cursor: panState.current || drag ? 'grabbing' : 'default' }}
        onWheel={onWheel}
        onMouseDown={e => { if (e.target === e.currentTarget || (e.target as Element).getAttribute('data-bg') === '1') { panState.current = { x: pan.x, y: pan.y, px: e.clientX, py: e.clientY }; setSelEdge(-1); } }}
        onMouseMove={onMouseMove}
        onMouseUp={endInteraction}
        onMouseLeave={endInteraction}>
        <defs>
          <marker id="fc-arrow" markerWidth="8" markerHeight="8" refX="7" refY="3.5" orient="auto"><polygon points="0 0, 8 3.5, 0 7" fill="#94a3b8" /></marker>
          <marker id="fc-arrow-sel" markerWidth="8" markerHeight="8" refX="7" refY="3.5" orient="auto"><polygon points="0 0, 8 3.5, 0 7" fill="#ef4444" /></marker>
        </defs>
        <rect data-bg="1" x={-4000} y={-4000} width={12000} height={12000} fill="transparent" />
        <g transform={`translate(${pan.x},${pan.y}) scale(${zoom})`}>
          {/* 连线 */}
          {edges.map((e0, i) => {
            const a = nodeBox(e0.from), b = nodeBox(e0.to);
            const p1 = anchorPt(a, b), p2 = anchorPt(b, a);
            const on = selEdge === i;
            return (
              <g key={i} onClick={ev => { ev.stopPropagation(); setSelEdge(i); }} style={{ cursor: 'pointer' }}>
                <line x1={p1.x} y1={p1.y} x2={p2.x} y2={p2.y} stroke={on ? '#ef4444' : '#94a3b8'} strokeWidth={on ? 2 : 1.3} markerEnd={on ? 'url(#fc-arrow-sel)' : 'url(#fc-arrow)'} />
                <line x1={p1.x} y1={p1.y} x2={p2.x} y2={p2.y} stroke="transparent" strokeWidth={10} />
                {e0.label ? (
                  <text x={(p1.x + p2.x) / 2} y={(p1.y + p2.y) / 2 - 5} textAnchor="middle" fontSize={9} fill="#059669" onDoubleClick={ev => { ev.stopPropagation(); setEditing({ id: '', kind: 'label', idx: i, value: e0.label || '' }); }} style={{ cursor: 'text' }}>{e0.label}</text>
                ) : null}
              </g>
            );
          })}
          {/* 拉线橡皮筋 */}
          {link ? (() => { const a = nodeBox(link.from); const p1 = anchorPt(a, { cx: link.x, cy: link.y }); return <line x1={p1.x} y1={p1.y} x2={link.x} y2={link.y} stroke="#10b981" strokeDasharray="4 3" strokeWidth={1.6} />; })() : null}
          {/* 工序节点 */}
          {stations.map(sid => {
            const b = nodeBox(sid); const cf = confOf(st, sid); const w0 = wfInfo(st, sid); const bind = st.bind[sid]; const isSel = selSid === sid;
            const tip = [`${sid} ${w0.name}`, `席位：${(bind?.seats || []).join(',') || '—'}（${bind?.tier || '—'}档）`, `技能：${(bind?.skills || []).join(',') || '—'}`, `知识：${(bind?.knowledge || []).map(k => `${k.id}@${k.version || '?'}`).join(';') || '—'}`, `工具：${(bind?.tools || []).join(',') || '—'}`, `产物：${w0.outputs}`].join('\n');
            const anchors: [number, number][] = [[b.cx, b.y - 5], [b.x + b.w + 5, b.cy], [b.cx, b.y + b.h + 5], [b.x - 5, b.cy]];
            return (
              <g key={sid} data-sid={sid} transform={`translate(${b.x},${b.y})`}
                onMouseEnter={() => setHoverSid(sid)} onMouseLeave={() => setHoverSid(h => h === sid ? null : h)}
                onMouseDown={e => { e.stopPropagation(); const p = svgPt(e); setDrag({ sid, ox: p.x - b.x, oy: p.y - b.y }); }}
                onDoubleClick={e => { e.stopPropagation(); onSel(sid); }}
                onClick={e => { e.stopPropagation(); onSel(isSel ? null : sid); }}
                style={{ cursor: 'move' }}>
                <title>{tip}</title>
                {FLOW_GATES[sid] ? <g><rect x={b.w / 2 - 27} y={-16} width={54} height={14} rx={7} fill="#ecfdf5" stroke="#a7f3d0" /><text x={b.w / 2} y={-6} textAnchor="middle" fontSize={8.5} fill="#047857">{FLOW_GATES[sid]}</text></g> : null}
                <rect width={b.w} height={b.h} rx={10} fill="#fff" stroke={confColor(cf)} strokeWidth={isSel ? 2.4 : 1.2} />
                {isSel ? <rect x={-2} y={-2} width={b.w + 4} height={b.h + 4} rx={11} fill="none" stroke="#10b981" strokeDasharray="3 3" /> : null}
                <text x={8} y={17} fontSize={10.5} fontWeight={700} fill="#0f172a">{sid} {cut(w0.name, 5)}</text>
                <text x={8} y={31} fontSize={9} fill="#64748b">{cut((bind?.seats || [])[0] || '未配席', 14)} · {bind?.tier || '—'}</text>
                <text x={8} y={44} fontSize={8.5} fill="#94a3b8">技{(bind?.skills || []).length} 知{(bind?.knowledge || []).length} 工{(bind?.tools || []).length} 规{(bind?.rules || []).length} ｜ {cut(w0.outputs, 6)}</text>
                {hoverSid === sid ? anchors.map(([ax, ay], k) => (
                  <circle key={k} cx={ax} cy={ay} r={4.5} fill="#10b981" stroke="#fff" strokeWidth={1.2} style={{ cursor: 'crosshair' }}
                    onMouseDown={e => { e.stopPropagation(); const p = svgPt(e); setLink({ from: sid, x: p.x, y: p.y }); }} />
                )) : null}
              </g>
            );
          })}
          {/* 附属节点（便签/判断/开始/结束） */}
          {annexes.map(([id, n]) => {
            const b = nodeBox(id); const isSel = selSid === id;
            const shape = n.shape!;
            return (
              <g key={id} data-sid={id} transform={`translate(${b.x},${b.y})`}
                onMouseEnter={() => setHoverSid(id)} onMouseLeave={() => setHoverSid(h => h === id ? null : h)}
                onMouseDown={e => { e.stopPropagation(); const p = svgPt(e); setDrag({ sid: id, ox: p.x - b.x, oy: p.y - b.y }); }}
                onDoubleClick={e => { e.stopPropagation(); setEditing({ id, kind: 'text', idx: -1, value: n.text || '' }); }}
                onClick={e => { e.stopPropagation(); onSel(isSel ? null : id); }}
                style={{ cursor: 'move' }}>
                {shape === 'note' ? (
                  <g><rect width={b.w} height={b.h} rx={4} fill="#fef9c3" stroke="#eab308" strokeDasharray="4 2" /><text x={8} y={20} fontSize={10} fill="#713f12">{cut(n.text || '便签', 12)}</text><text x={8} y={34} fontSize={8.5} fill="#a16207">双击编辑·Del删除</text></g>
                ) : shape === 'decision' ? (
                  <g><polygon points={`${b.w / 2},0 ${b.w},${b.h / 2} ${b.w / 2},${b.h} 0,${b.h / 2}`} fill="#fffbeb" stroke="#f59e0b" strokeWidth={isSel ? 2.2 : 1.2} /><text x={b.w / 2} y={b.h / 2 + 3} textAnchor="middle" fontSize={10} fill="#92400e">{cut(n.text || '判断', 5)}</text></g>
                ) : (
                  <g><rect width={b.w} height={34} rx={17} fill={shape === 'start' ? '#ecfdf5' : '#f1f5f9'} stroke={shape === 'start' ? '#a7f3d0' : '#cbd5e1'} y={(b.h - 34) / 2} /><text x={b.w / 2} y={(b.h + 8) / 2} textAnchor="middle" fontSize={10.5} fill="#475569">{cut(n.text || (shape === 'start' ? '开始' : '结束'), 6)}</text></g>
                )}
                {isSel && shape !== 'note' ? <rect x={-2} y={(b.h - 38) / 2} width={b.w + 4} height={38} rx={19} fill="none" stroke="#10b981" strokeDasharray="3 3" /> : null}
                {hoverSid === id ? ([[b.w / 2, -5], [b.w + 5, b.h / 2], [b.w / 2, b.h + 5], [-5, b.h / 2]] as [number, number][]).map(([ax, ay], k) => (
                  <circle key={k} cx={ax} cy={ay} r={4.5} fill="#10b981" stroke="#fff" strokeWidth={1.2} style={{ cursor: 'crosshair' }}
                    onMouseDown={e => { e.stopPropagation(); const p = svgPt(e); setLink({ from: id, x: p.x, y: p.y }); }} />
                )) : null}
              </g>
            );
          })}
        </g>
      </svg>
      {editing ? (() => {
        const pos = editing.kind === 'text' ? (() => { const b = nodeBox(editing.id); return { left: b.x * zoom + pan.x, top: b.y * zoom + pan.y }; })() : edgeOverlayPos(editing.idx);
        return (
          <input autoFocus className={styles.fcInp} style={{ position: 'absolute', left: pos.left, top: pos.top, width: 150 }}
            value={editing.value}
            onChange={e => setEditing({ ...editing, value: e.target.value })}
            onBlur={applyEdit}
            onKeyDown={e => { if (e.key === 'Enter') applyEdit(); if (e.key === 'Escape') setEditing(null); }} />
        );
      })() : null}
    </div>
  );
}
