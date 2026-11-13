// FlowDraw.tsx — 任务中心 v5.0 FlowDraw：ProcessOn 能力复刻（形状库×自由画布×属性面板×完整编辑器交互）
// 推翻令②：AI共创/八门/沙盘/资源包/检视器全部退场——任务中心就是一块专业流程图绘制器
import { useEffect, useRef, useState } from 'react';
import type { ReactNode } from 'react';
import styles from '../libs/platform.module.css';
import { nlToCmds, parseCmdLine, DRAW_CLI_HELP, parseGenDiagram, layoutComplete, isAgentIntent, agentProtocol } from '../libs/drawcmd.ts';
import type { DrawCmd } from '../libs/drawcmd.ts';

// ---------------- 数据模型 ----------------
type Shape = 'terminator' | 'process' | 'decision' | 'data' | 'document' | 'predefined' | 'preparation' | 'manual' | 'note' | 'database' | 'connector';
export interface DNode { id: string; shape: Shape; x: number; y: number; w: number; h: number; text: string; fill: string; stroke: string; fontSize: number }
export interface DEdge { id: string; from: string; to: string; label: string; style: 'straight' | 'poly'; color: string }
export interface Diagram { title: string; nodes: DNode[]; edges: DEdge[] }

const SHAPES: { id: Shape; label: string; w: number; h: number; fill: string; stroke: string; fs?: number }[] = [
  { id: 'terminator', label: '开始/结束', w: 110, h: 44, fill: '#ecfdf5', stroke: '#6ee7b7' },
  { id: 'process', label: '流程', w: 130, h: 60, fill: '#ffffff', stroke: '#64748b' },
  { id: 'decision', label: '判定', w: 120, h: 76, fill: '#fffbeb', stroke: '#f59e0b' },
  { id: 'data', label: '数据', w: 130, h: 58, fill: '#f0f9ff', stroke: '#38bdf8' },
  { id: 'document', label: '文档', w: 130, h: 64, fill: '#fefce8', stroke: '#eab308' },
  { id: 'predefined', label: '预定义流程', w: 134, h: 60, fill: '#f8fafc', stroke: '#94a3b8' },
  { id: 'preparation', label: '准备', w: 130, h: 62, fill: '#fdf2f8', stroke: '#ec4899' },
  { id: 'manual', label: '手动输入', w: 130, h: 58, fill: '#f0fdf4', stroke: '#4ade80' },
  { id: 'database', label: '数据库', w: 110, h: 74, fill: '#eef2ff', stroke: '#818cf8' },
  { id: 'note', label: '注释', w: 130, h: 60, fill: '#fef9c3', stroke: '#eab308' },
  { id: 'connector', label: '连接点', w: 44, h: 44, fill: '#eef2ff', stroke: '#818cf8', fs: 10 },
];
const SHAPE_MAP = Object.fromEntries(SHAPES.map(s => [s.id, s]));
let seq = 1;
const nid = (p: string) => `${p}${Date.now().toString(36).slice(-4)}${seq++}`;

function newDiagram(): Diagram { return { title: '未命名流程图', nodes: [], edges: [] }; }

// 内置示例：造导弹流程图（14节点15连线，⇧JSON同款；首开预置/🎁按钮重载）
const SAMPLE_DIAGRAM: Diagram = {
 "title": "造导弹流程图",
 "nodes": [
  {
   "id": "N1",
   "shape": "terminator",
   "x": 341,
   "y": 30,
   "w": 110,
   "h": 44,
   "text": "开始",
   "fill": "#ecfdf5",
   "stroke": "#6ee7b7",
   "fontSize": 12
  },
  {
   "id": "N2",
   "shape": "process",
   "x": 330,
   "y": 108,
   "w": 132,
   "h": 58,
   "text": "需求论证\n(作战需求)",
   "fill": "#ffffff",
   "stroke": "#64748b",
   "fontSize": 12
  },
  {
   "id": "N3",
   "shape": "process",
   "x": 330,
   "y": 196,
   "w": 132,
   "h": 58,
   "text": "方案设计\n(总体/弹道/结构)",
   "fill": "#ffffff",
   "stroke": "#64748b",
   "fontSize": 12
  },
  {
   "id": "N4",
   "shape": "decision",
   "x": 334,
   "y": 284,
   "w": 124,
   "h": 76,
   "text": "技术评审\n通过?",
   "fill": "#fffbeb",
   "stroke": "#f59e0b",
   "fontSize": 12
  },
  {
   "id": "N5",
   "shape": "process",
   "x": 330,
   "y": 398,
   "w": 132,
   "h": 58,
   "text": "零部件采购\n(发动机/制导/战斗部)",
   "fill": "#ffffff",
   "stroke": "#64748b",
   "fontSize": 12
  },
  {
   "id": "N6",
   "shape": "process",
   "x": 330,
   "y": 486,
   "w": 132,
   "h": 58,
   "text": "部件制造\n与加工",
   "fill": "#ffffff",
   "stroke": "#64748b",
   "fontSize": 12
  },
  {
   "id": "N7",
   "shape": "decision",
   "x": 334,
   "y": 574,
   "w": 124,
   "h": 76,
   "text": "来料检验\n合格?",
   "fill": "#fffbeb",
   "stroke": "#f59e0b",
   "fontSize": 12
  },
  {
   "id": "N8",
   "shape": "process",
   "x": 330,
   "y": 696,
   "w": 132,
   "h": 58,
   "text": "总装集成",
   "fill": "#ffffff",
   "stroke": "#64748b",
   "fontSize": 12
  },
  {
   "id": "N9",
   "shape": "process",
   "x": 330,
   "y": 784,
   "w": 132,
   "h": 58,
   "text": "地面测试\n(电气/环境)",
   "fill": "#ffffff",
   "stroke": "#64748b",
   "fontSize": 12
  },
  {
   "id": "N10",
   "shape": "decision",
   "x": 334,
   "y": 872,
   "w": 124,
   "h": 76,
   "text": "试飞验证\n通过?",
   "fill": "#fffbeb",
   "stroke": "#f59e0b",
   "fontSize": 12
  },
  {
   "id": "N11",
   "shape": "process",
   "x": 560,
   "y": 884,
   "w": 132,
   "h": 58,
   "text": "返工检修",
   "fill": "#ffffff",
   "stroke": "#64748b",
   "fontSize": 12
  },
  {
   "id": "N12",
   "shape": "process",
   "x": 330,
   "y": 1006,
   "w": 132,
   "h": 58,
   "text": "质量验收\n(军代表)",
   "fill": "#ffffff",
   "stroke": "#64748b",
   "fontSize": 12
  },
  {
   "id": "N13",
   "shape": "terminator",
   "x": 341,
   "y": 1100,
   "w": 110,
   "h": 44,
   "text": "交付列装",
   "fill": "#ecfdf5",
   "stroke": "#6ee7b7",
   "fontSize": 12
  },
  {
   "id": "N14",
   "shape": "note",
   "x": 540,
   "y": 120,
   "w": 150,
   "h": 56,
   "text": "注：评审/检验节点须\n双签确认（设计+质量）",
   "fill": "#fef9c3",
   "stroke": "#eab308",
   "fontSize": 12
  }
 ],
 "edges": [
  {
   "id": "E1",
   "from": "N1",
   "to": "N2",
   "label": "",
   "style": "straight",
   "color": "#94a3b8"
  },
  {
   "id": "E2",
   "from": "N2",
   "to": "N3",
   "label": "",
   "style": "straight",
   "color": "#94a3b8"
  },
  {
   "id": "E3",
   "from": "N3",
   "to": "N4",
   "label": "",
   "style": "straight",
   "color": "#94a3b8"
  },
  {
   "id": "E4",
   "from": "N4",
   "to": "N5",
   "label": "通过",
   "style": "straight",
   "color": "#94a3b8"
  },
  {
   "id": "E5",
   "from": "N5",
   "to": "N6",
   "label": "",
   "style": "straight",
   "color": "#94a3b8"
  },
  {
   "id": "E6",
   "from": "N6",
   "to": "N7",
   "label": "",
   "style": "straight",
   "color": "#94a3b8"
  },
  {
   "id": "E7",
   "from": "N7",
   "to": "N8",
   "label": "合格",
   "style": "straight",
   "color": "#94a3b8"
  },
  {
   "id": "E8",
   "from": "N8",
   "to": "N9",
   "label": "",
   "style": "straight",
   "color": "#94a3b8"
  },
  {
   "id": "E9",
   "from": "N9",
   "to": "N10",
   "label": "",
   "style": "straight",
   "color": "#94a3b8"
  },
  {
   "id": "E10",
   "from": "N10",
   "to": "N12",
   "label": "通过",
   "style": "straight",
   "color": "#94a3b8"
  },
  {
   "id": "E11",
   "from": "N12",
   "to": "N13",
   "label": "",
   "style": "straight",
   "color": "#94a3b8"
  },
  {
   "id": "E12",
   "from": "N4",
   "to": "N3",
   "label": "不通过·修改设计",
   "style": "poly",
   "color": "#94a3b8"
  },
  {
   "id": "E13",
   "from": "N7",
   "to": "N5",
   "label": "不合格·退回",
   "style": "poly",
   "color": "#94a3b8"
  },
  {
   "id": "E14",
   "from": "N10",
   "to": "N11",
   "label": "不通过",
   "style": "poly",
   "color": "#94a3b8"
  },
  {
   "id": "E15",
   "from": "N11",
   "to": "N8",
   "label": "修复后重总装",
   "style": "poly",
   "color": "#94a3b8"
  }
 ]
};

// ---------------- 形状渲染 ----------------
function ShapeBody(props: { n: DNode }) {
  const { n } = props;
  const { w, h, fill, stroke } = n;
  const common = { fill, stroke, strokeWidth: 1.4 };
  switch (n.shape) {
    case 'terminator': return <rect width={w} height={h} rx={h / 2} {...common} />;
    case 'decision': return <polygon points={`${w / 2},0 ${w},${h / 2} ${w / 2},${h} 0,${h / 2}`} {...common} />;
    case 'data': return <polygon points={`14,0 ${w},0 ${w - 14},${h} 0,${h}`} {...common} />;
    case 'document': return <path d={`M0,0 H${w} V${h - 10} Q${w * 0.75},${h - 22} ${w / 2},${h - 10} T0,${h - 10} Z`} {...common} />;
    case 'predefined': return (<g><rect width={w} height={h} {...common} /><line x1={14} y1={0} x2={14} y2={h} stroke={stroke} strokeWidth={1.2} /><line x1={w - 14} y1={0} x2={w - 14} y2={h} stroke={stroke} strokeWidth={1.2} /></g>);
    case 'preparation': return <polygon points={`22,0 ${w - 22},0 ${w},${h / 2} ${w - 22},${h} 22,${h} 0,${h / 2}`} {...common} />;
    case 'manual': return <polygon points={`0,14 ${w},0 ${w},${h} 0,${h}`} {...common} />;
    case 'database': return (<g><path d={`M0,12 A${w / 2},12 0 0 1 ${w},12 V${h - 12} A${w / 2},12 0 0 1 0,${h - 12} Z`} {...common} /><ellipse cx={w / 2} cy={12} rx={w / 2} ry={12} fill={fill} stroke={stroke} strokeWidth={1.4} /></g>);
    case 'note': return <rect width={w} height={h} rx={4} {...common} strokeDasharray="5 3" />;
    case 'connector': return <ellipse cx={w / 2} cy={h / 2} rx={w / 2} ry={h / 2} {...common} />;
    default: return <rect width={w} height={h} rx={2} {...common} />;
  }
}
function textLines(n: DNode): string[] {
  const max = Math.max(4, Math.floor(n.w / (n.fontSize + 2)));
  const out: string[] = [];
  let cur = '';
  for (const ch of n.text || '') {
    cur += ch;
    if (cur.length >= max) { out.push(cur); cur = ''; }
  }
  if (cur) out.push(cur);
  return out.slice(0, 4);
}
function ShapeText(props: { n: DNode }) {
  const { n } = props;
  const fs = n.fontSize || 12;
  const lines = textLines(n);
  const y0 = n.h / 2 - ((lines.length - 1) * fs) / 2 + fs * 0.36;
  return (
    <g pointerEvents="none">
      {lines.map((ln, i) => (
        <text key={i} x={n.w / 2} y={y0 + i * fs} textAnchor="middle" fontSize={fs} fill="#0f172a">{ln}</text>
      ))}
    </g>
  );
}

// ---------------- 主编辑器 ----------------
export default function FlowDraw({ workspaceId }: { workspaceId?: string }) {
  const KEY = `dgp-diagram-${workspaceId || 'default'}`;
  const [d, setD] = useState<Diagram>(newDiagram());
  const [sel, setSel] = useState<{ nodes: string[]; edges: string[] }>({ nodes: [], edges: [] });
  const [zoom, setZoom] = useState(1);
  const [pan, setPan] = useState({ x: 24, y: 18 });
  const [grid, setGrid] = useState(true);
  const [hoverId, setHoverId] = useState<string | null>(null);
  const [editing, setEditing] = useState<{ kind: 'node' | 'edge'; id: string; value: string } | null>(null);
  const [menu, setMenu] = useState<{ x: number; y: number; target: { kind: 'node' | 'edge' | 'canvas'; id?: string } } | null>(null);
  const svgRef = useRef<SVGSVGElement>(null);
  const wrapRef = useRef<HTMLDivElement>(null);
  const docRef = useRef<Diagram>(d);
  const undoRef = useRef<string[]>([]);
  const redoRef = useRef<string[]>([]);
  const clipRef = useRef<{ nodes: DNode[]; edges: DEdge[] } | null>(null);
  const [, force] = useState(0);
  const rerender = () => force(x => x + 1);

  // 交互中的瞬态（refs 避免 re-render 抖动）
  const dragRef = useRef<{ ox: number; oy: number; moved: { id: string; x: number; y: number }[] } | null>(null);
  const panRef = useRef<{ x: number; y: number; px: number; py: number } | null>(null);
  const linkRef = useRef<{ from: string; x: number; y: number } | null>(null);
  const [linkGhost, setLinkGhost] = useState<{ x1: number; y1: number; x2: number; y2: number } | null>(null);
  const marqRef = useRef<{ x0: number; y0: number } | null>(null);
  const [marq, setMarq] = useState<{ x: number; y: number; w: number; h: number } | null>(null);

  useEffect(() => {
    try {
      const raw = localStorage.getItem(KEY);
      if (raw) setD(docRef.current = JSON.parse(raw));
      else { docRef.current = JSON.parse(JSON.stringify(SAMPLE_DIAGRAM)); setD({ ...docRef.current }); persist(); }
    } catch { /* */ }
  }, [KEY]);
  const persist = () => { try { localStorage.setItem(KEY, JSON.stringify(docRef.current)); } catch { /* */ } };
  const commit = (snapshot = true) => {
    if (snapshot) { undoRef.current.push(JSON.stringify(docRef.current)); if (undoRef.current.length > 40) undoRef.current.shift(); redoRef.current = []; }
    persist();
    rerender();
  };
  const setDoc = (fn: (doc: Diagram) => void, snapshot = true) => { fn(docRef.current); setD({ ...docRef.current }); commit(snapshot); };

  const svgPt = (e: { clientX: number; clientY: number }) => {
    const r = svgRef.current!.getBoundingClientRect();
    return { x: (e.clientX - r.left - pan.x) / zoom, y: (e.clientY - r.top - pan.y) / zoom };
  };
  const node = (id?: string) => docRef.current.nodes.find(n => n.id === id);
  const selNodes = () => docRef.current.nodes.filter(n => sel.nodes.includes(n.id));
  const isSel = (id: string) => sel.nodes.includes(id);
  const toggleSel = (id: string, additive?: boolean) => {
    setSel(s => {
      const has = s.nodes.includes(id);
      const nodes = additive ? (has ? s.nodes.filter(x => x !== id) : [...s.nodes, id]) : has && s.nodes.length === 1 ? [id] : [id];
      return { nodes, edges: additive ? s.edges : [] };
    });
  };

  // ---- 增删改 ----
  const addShape = (shape: Shape, at?: { x: number; y: number }) => {
    const def = SHAPE_MAP[shape];
    const n: DNode = {
      id: nid('N'), shape, x: at ? at.x : 90 + Math.random() * 120, y: at ? at.y : 70 + Math.random() * 90,
      w: def.w, h: def.h, text: def.label, fill: def.fill, stroke: def.stroke, fontSize: def.fs || 12,
    };
    setDoc(doc => { doc.nodes.push(n); });
    setSel({ nodes: [n.id], edges: [] });
  };
  const delSel = () => {
    setDoc(doc => {
      doc.nodes = doc.nodes.filter(n => !sel.nodes.includes(n.id));
      doc.edges = doc.edges.filter(e => !sel.edges.includes(e.id) && !sel.nodes.includes(e.from) && !sel.nodes.includes(e.to));
    });
    setSel({ nodes: [], edges: [] });
  };
  const dupSel = () => {
    const olds = selNodes();
    if (!olds.length) return;
    const map = new Map<string, string>();
    const news = olds.map(n => { const id = nid('N'); map.set(n.id, id); return { ...n, id, x: n.x + 24, y: n.y + 24 }; });
    const es = docRef.current.edges.filter(e => map.has(e.from) && map.has(e.to)).map(e => ({ ...e, id: nid('E'), from: map.get(e.from)!, to: map.get(e.to)! }));
    setDoc(doc => { doc.nodes.push(...news); doc.edges.push(...es); });
    setSel({ nodes: news.map(n => n.id), edges: [] });
  };
  const copySel = () => { clipRef.current = { nodes: JSON.parse(JSON.stringify(selNodes())), edges: JSON.parse(JSON.stringify(docRef.current.edges.filter(e => isSel(e.from) && isSel(e.to)))) }; };
  const paste = () => {
    const c = clipRef.current; if (!c) return;
    const map = new Map<string, string>();
    const news = c.nodes.map(n => { const id = nid('N'); map.set(n.id, id); return { ...n, id, x: n.x + 30, y: n.y + 30 }; });
    const es = c.edges.map(e => ({ ...e, id: nid('E'), from: map.get(e.from)!, to: map.get(e.to)! }));
    setDoc(doc => { doc.nodes.push(...news); doc.edges.push(...es); });
    setSel({ nodes: news.map(n => n.id), edges: [] });
  };
  const addEdge = (from: string, to: string) => {
    if (from === to || docRef.current.edges.some(e => e.from === from && e.to === to)) return;
    setDoc(doc => { doc.edges.push({ id: nid('E'), from, to, label: '', style: 'straight', color: '#94a3b8' }); });
  };

  // ---- 撤销/重做/视图 ----
  const undo = () => {
    const prev = undoRef.current.pop();
    if (!prev) return;
    redoRef.current.push(JSON.stringify(docRef.current));
    docRef.current = JSON.parse(prev);
    setD({ ...docRef.current });
    persist();
    rerender();
  };
  const redo = () => {
    const next = redoRef.current.pop();
    if (!next) return;
    undoRef.current.push(JSON.stringify(docRef.current));
    docRef.current = JSON.parse(next);
    setD({ ...docRef.current });
    persist();
    rerender();
  };
  const zoomBy = (f: number) => setZoom(z => Math.min(2.5, Math.max(0.35, Math.round(z * f * 100) / 100)));
  const fit = () => {
    const ns = docRef.current.nodes;
    if (!ns.length) return;
    const x0 = Math.min(...ns.map(n => n.x)) - 50, y0 = Math.min(...ns.map(n => n.y)) - 40;
    const x1 = Math.max(...ns.map(n => n.x + n.w)) + 50, y1 = Math.max(...ns.map(n => n.y + n.h)) + 40;
    const r = wrapRef.current!.getBoundingClientRect();
    const z = Math.min(1.5, Math.max(0.35, Math.min((r.width - 16) / (x1 - x0), (r.height - 16) / (y1 - y0))));
    setZoom(Math.round(z * 100) / 100);
    setPan({ x: 8 - x0 * z, y: 8 - y0 * z });
  };
  const clearAll = () => { if (docRef.current.nodes.length && confirm('清空画板？')) { setDoc(doc => { doc.nodes = []; doc.edges = []; }); setSel({ nodes: [], edges: [] }); } };

  // ---- 对齐（多选） ----
  const align = (mode: 'l' | 't' | 'sameW' | 'sameH') => {
    const ns = selNodes();
    if (ns.length < 2) return;
    const x0 = Math.min(...ns.map(n => n.x)), y0 = Math.min(...ns.map(n => n.y));
    const w0 = ns[0].w, h0 = ns[0].h;
    setDoc(doc => {
      for (const n of doc.nodes) if (sel.nodes.includes(n.id)) {
        if (mode === 'l') n.x = x0;
        if (mode === 't') n.y = y0;
        if (mode === 'sameW') n.w = w0;
        if (mode === 'sameH') n.h = h0;
      }
    });
  };

  // ---- 导入导出 ----
  const exportSVG = () => {
    const ns = docRef.current.nodes;
    const x0 = Math.min(...ns.map(n => n.x), 0) - 40, y0 = Math.min(...ns.map(n => n.y), 0) - 40;
    const x1 = Math.max(...ns.map(n => n.x + n.w), 400) + 40, y1 = Math.max(...ns.map(n => n.y + n.h), 300) + 40;
    const inner = svgRef.current!.querySelector('g[data-world]')!.outerHTML;
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${x0} ${y0} ${x1 - x0} ${y1 - y0}" width="${x1 - x0}" height="${y1 - y0}"><rect x="${x0}" y="${y0}" width="${x1 - x0}" height="${y1 - y0}" fill="#fff"/><g>${inner.replace(/ stroke-dasharray="3 3"/g, '')}</g></svg>`;
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([svg], { type: 'image/svg+xml' }));
    a.download = `${docRef.current.title || 'flow'}.svg`;
    a.click();
  };
  const exportJSON = () => {
    const a = document.createElement('a');
    a.href = URL.createObjectURL(new Blob([JSON.stringify(docRef.current, null, 2)], { type: 'application/json' }));
    a.download = `${docRef.current.title || 'flow'}.fdraw.json`;
    a.click();
  };
  const importJSON = (f: File) => {
    const rd = new FileReader();
    rd.onload = () => {
      try {
        const doc = JSON.parse(String(rd.result));
        if (!Array.isArray(doc.nodes)) throw new Error('不是画板JSON');
        docRef.current = { title: doc.title || '导入流程图', nodes: doc.nodes, edges: doc.edges || [] };
        setD({ ...docRef.current });
        commit();
      } catch (e) { alert(`导入失败: ${(e as Error).message}`); }
    };
    rd.readAsText(f);
  };

  // ---- 锚点/连线几何 ----
  const box = (n: DNode) => ({ x: n.x, y: n.y, w: n.w, h: n.h, cx: n.x + n.w / 2, cy: n.y + n.h / 2 });
  const anchorPt = (b: { x: number; y: number; w: number; h: number; cx: number; cy: number }, t: { cx: number; cy: number }) => {
    const dx = t.cx - b.cx, dy = t.cy - b.cy;
    if (Math.abs(dx) * b.h > Math.abs(dy) * b.w) return { x: dx > 0 ? b.x + b.w : b.x, y: b.cy };
    return { x: b.cx, y: dy > 0 ? b.y + b.h : b.y };
  };
  const edgePath = (e: DEdge) => {
    const a = node(e.from), b = node(e.to);
    if (!a || !b) return null;
    const ba = box(a), bb = box(b);
    const p1 = anchorPt(ba, bb), p2 = anchorPt(bb, ba);
    if (e.style === 'straight') return { p1, p2, d: `M${p1.x},${p1.y} L${p2.x},${p2.y}` };
    const midX = (p1.x + p2.x) / 2;
    return { p1, p2, d: `M${p1.x},${p1.y} L${midX},${p1.y} L${midX},${p2.y} L${p2.x},${p2.y}` };
  };

  // ---- 键盘 ----
  useEffect(() => {
    const onKey = (ev: KeyboardEvent) => {
      const tag = (ev.target as HTMLElement)?.tagName;
      if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;
      const meta = ev.ctrlKey || ev.metaKey;
      if (meta && ev.key.toLowerCase() === 'z' && !ev.shiftKey) { ev.preventDefault(); undo(); }
      else if (meta && (ev.key.toLowerCase() === 'y' || (ev.shiftKey && ev.key.toLowerCase() === 'z'))) { ev.preventDefault(); redo(); }
      else if (meta && ev.key.toLowerCase() === 'd') { ev.preventDefault(); dupSel(); }
      else if (meta && ev.key.toLowerCase() === 'c') { ev.preventDefault(); copySel(); }
      else if (meta && ev.key.toLowerCase() === 'v') { ev.preventDefault(); paste(); }
      else if (meta && ev.key.toLowerCase() === 'a') { ev.preventDefault(); setSel({ nodes: docRef.current.nodes.map(n => n.id), edges: [] }); }
      else if (ev.key === 'Delete' || ev.key === 'Backspace') { if (sel.nodes.length || sel.edges.length) { ev.preventDefault(); delSel(); } }
      else if (ev.key === 'Escape') { setSel({ nodes: [], edges: [] }); setMenu(null); }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  });

  // ---- 指针交互 ----
  const onWheel = (e: React.WheelEvent) => {
    e.preventDefault();
    const r = svgRef.current!.getBoundingClientRect();
    const z = Math.min(2.5, Math.max(0.35, zoom * (e.deltaY < 0 ? 1.1 : 0.9)));
    const mx = e.clientX - r.left, my = e.clientY - r.top;
    setPan(p => ({ x: mx - (mx - p.x) * (z / zoom), y: my - (my - p.y) * (z / zoom) }));
    setZoom(Math.round(z * 100) / 100);
  };
  const snap = (v: number) => (grid ? Math.round(v / 16) * 16 : Math.round(v));
  const onMove = (e: React.MouseEvent) => {
    const p = svgPt(e);
    if (dragRef.current) {
      const nx = snap(p.x - dragRef.current.ox), ny = snap(p.y - dragRef.current.oy);
      const first = dragRef.current.moved[0];
      const dx = nx - first.x, dy = ny - first.y;
      for (const m of dragRef.current.moved) {
        const n = node(m.id);
        if (n) { n.x = m.x + dx; n.y = m.y + dy; }
      }
      rerender();
    } else if (linkRef.current) {
      linkRef.current = { ...linkRef.current, x: p.x, y: p.y };
      const a = box(node(linkRef.current.from)!);
      setLinkGhost({ x1: anchorPt(a, { cx: p.x, cy: p.y }).x, y1: anchorPt(a, { cx: p.x, cy: p.y }).y, x2: p.x, y2: p.y });
    } else if (panRef.current) {
      setPan({ x: panRef.current.x + (e.clientX - panRef.current.px), y: panRef.current.y + (e.clientY - panRef.current.py) });
    } else if (marqRef.current) {
      setMarq({ x: Math.min(marqRef.current.x0, p.x), y: Math.min(marqRef.current.y0, p.y), w: Math.abs(p.x - marqRef.current.x0), h: Math.abs(p.y - marqRef.current.y0) });
    }
  };
  const onUp = (e: React.MouseEvent) => {
    if (dragRef.current) { dragRef.current = null; commit(); }
    panRef.current = null;
    if (linkRef.current) {
      const el = (e.target as Element).closest?.('[data-nid]');
      const to = el?.getAttribute('data-nid');
      if (to) addEdge(linkRef.current.from, to);
      linkRef.current = null;
      setLinkGhost(null);
    }
    if (marqRef.current) {
      const m = marq;
      if (m && (m.w > 6 || m.h > 6)) {
        const hit = docRef.current.nodes.filter(n => n.x < m.x + m.w && n.x + n.w > m.x && n.y < m.y + m.h && n.y + n.h > m.y);
        setSel({ nodes: hit.map(n => n.id), edges: [] });
      }
      marqRef.current = null;
      setMarq(null);
    }
  };

  const applyEdit = () => {
    if (!editing) return;
    setDoc(doc => {
      if (editing.kind === 'node') { const n = doc.nodes.find(x => x.id === editing.id); if (n) n.text = editing.value; }
      else { const ed = doc.edges.find(x => x.id === editing.id); if (ed) ed.label = editing.value; }
    }, false);
    setEditing(null);
  };
  const menuBtn = (label: string, fn: () => void, hint?: string): ReactNode => (
    <button className={styles.fdMenuItem} onClick={() => { fn(); setMenu(null); }} title={hint}>{label}</button>
  );
  const one = selNodes().length === 1 ? selNodes()[0] : null;
  const oneEdge = sel.edges.length === 1 ? docRef.current.edges.find(e => e.id === sel.edges[0]) : undefined;

  // ---- AI改图：命令执行器（一批=一次撤销点） ----
  const resolveNode = (token: string): DNode | null => {
    const doc = docRef.current;
    const byId = doc.nodes.find(n => n.id === token);
    if (byId) return byId;
    const t = token.replace(/["'\u201c\u201d]/g, '').trim();
    if (!t) return null;
    return doc.nodes.find(n => (n.text || '').includes(t)) || null;
  };
  const applyCmds = (cmds: DrawCmd[]): string[] => {
    const out: string[] = [];
    let changed = false;
    const touch = () => { if (!changed) { changed = true; undoRef.current.push(JSON.stringify(docRef.current)); if (undoRef.current.length > 40) undoRef.current.shift(); redoRef.current = []; } };
    for (const c of cmds) {
      switch (c.op) {
        case 'add': {
          touch();
          const def = SHAPES.find(x => x.id === c.shape)!;
          const last = docRef.current.nodes[docRef.current.nodes.length - 1];
          const n: DNode = { id: nid('N'), shape: c.shape as Shape, x: c.x ?? (last ? last.x + 176 : 90), y: c.y ?? (last ? last.y + 112 : 70), w: def.w, h: def.h, text: c.text, fill: def.fill, stroke: def.stroke, fontSize: def.fs || 12 };
          docRef.current.nodes.push(n);
          out.push(`+ ${n.id} ${def.label}「${c.text}」@${Math.round(n.x)},${Math.round(n.y)}`);
          break;
        }
        case 'connect': {
          const a = resolveNode(c.from), b = resolveNode(c.to);
          if (!a || !b) { out.push(`⚠ 连线跳过：找不到「${!a ? c.from : c.to}」`); break; }
          if (docRef.current.edges.some(e => e.from === a.id && e.to === b.id)) { out.push(`· ${a.id}→${b.id} 已存在`); break; }
          touch();
          const e = { id: nid('E'), from: a.id, to: b.id, label: c.label || '', style: c.style || 'straight', color: '#94a3b8' };
          docRef.current.edges.push(e);
          out.push(`+ ${e.id} ${a.id}→${b.id}${c.label ? ` 标签「${c.label}」` : ''}${c.style === 'poly' ? ' 折线' : ''}`);
          break;
        }
        case 'text': { const n = resolveNode(c.id); if (!n) { out.push(`⚠ 找不到「${c.id}」`); break; } touch(); n.text = c.text; out.push(`~ ${n.id} 文字→「${c.text}」`); break; }
        case 'move': { const n = resolveNode(c.id); if (!n) { out.push(`⚠ 找不到「${c.id}」`); break; } touch(); n.x = c.x; n.y = c.y; out.push(`~ ${n.id} 移到 ${c.x},${c.y}`); break; }
        case 'style': {
          const n = resolveNode(c.id); if (!n) { out.push(`⚠ 找不到「${c.id}」`); break; }
          touch();
          if (c.fill) n.fill = c.fill;
          if (c.stroke) n.stroke = c.stroke;
          if (c.fontSize) n.fontSize = c.fontSize;
          if (c.w) n.w = c.w;
          if (c.h) n.h = c.h;
          if (c.shape) { const def = SHAPES.find(x => x.id === c.shape)!; n.shape = c.shape as Shape; if (!c.w) n.w = def.w; if (!c.h) n.h = def.h; }
          out.push(`~ ${n.id} 样式更新`);
          break;
        }
        case 'del': {
          const gone: string[] = [];
          for (const t0 of c.ids) {
            const n = resolveNode(t0);
            const e0 = docRef.current.edges.find(x => x.id === t0);
            if (n) { touch(); docRef.current.nodes = docRef.current.nodes.filter(x => x.id !== n.id); docRef.current.edges = docRef.current.edges.filter(x => x.from !== n.id && x.to !== n.id); gone.push(n.id); }
            else if (e0) { touch(); docRef.current.edges = docRef.current.edges.filter(x => x.id !== e0.id); gone.push(e0.id); }
            else out.push(`⚠ 找不到「${t0}」`);
          }
          if (gone.length) out.push(`- 删除 ${gone.join(',')}`);
          break;
        }
        case 'clear': { touch(); docRef.current.nodes = []; docRef.current.edges = []; out.push('🧹 已清空'); break; }
        case 'sample': { touch(); docRef.current.title = SAMPLE_DIAGRAM.title; docRef.current.nodes = JSON.parse(JSON.stringify(SAMPLE_DIAGRAM.nodes)); docRef.current.edges = JSON.parse(JSON.stringify(SAMPLE_DIAGRAM.edges)); out.push('🎁 已载入示例图'); break; }
        case 'undo': out.push('(撤销请点工具条 ↩)'); break;
        case 'redo': out.push('(重做请点工具条 ↪)'); break;
      }
    }
    if (changed) { persist(); setD({ ...docRef.current }); rerender(); }
    return out;
  };
  // ---- 聊天状态与发送 ----
  const [chat, setChat] = useState<{ role: 'u' | 'a' | 'sys'; text: string }[]>([
    { role: 'a', text: '🎨 直接说话就行：描述你要的流程（如"画一个造房子的流程"），AI 会跟你聊清楚需求，再把完整图画上画布；有疑问直接问（"造房子要哪些流程"）。\n微调可敲命令：/加 菱形 xxx、/连 A 到 B（help 查表）；也可粘贴完整图JSON。' },
  ]);
  const [ctext, setCtext] = useState('');
  const pushC = (m: { role: 'u' | 'a' | 'sys'; text: string }) => setChat(cs => [...cs, m].slice(-120));
  // ---- v5.3 真·大模型对话桥：chat.send 直达专职智能体，回复经文件回声 ----
  const CONV_KEY = `dgp-diagram-conv-${workspaceId || 'default'}`;
  const REPLY_PATH = 'apps/data-gov-platform/示例图/画布对话.fdraw.json';
  const pendingRef = useRef(false);
  const lastTsRef = useRef<string>(localStorage.getItem(`dgp-diagram-replyts-${workspaceId || 'default'}`) || '');
  const sendToAgent = (t: string) => {
    const bridge = (globalThis as unknown as { __KNODO_API__?: { chat?: { send?: (s: string, o?: Record<string, unknown>) => void } } }).__KNODO_API__;
    if (!bridge?.chat?.send) { pushC({ role: 'sys', text: '当前环境无宿主对话桥（预览态）——请到工作空间对话里找助手说明需求，并让它写 示例图/画布同步.fdraw.json，再点🔄成图。' }); return; }
    const convId = localStorage.getItem(CONV_KEY) || undefined;
    const msg = (convId ? '' : agentProtocol() + '\n\n') + '用户：' + t;
    bridge.chat.send(msg, {
      conversationId: convId,
      onConversationCreated: (id: string) => { try { localStorage.setItem(CONV_KEY, id); } catch { /* */ } },
    });
    pendingRef.current = true;
    pushC({ role: 'sys', text: 'AI 思考中…' });
  };
  const pollReply = async () => {
    try {
      const r = await fetch(`/api/v1/workspaces/${workspaceId || 'default'}/files/content?filePath=${encodeURIComponent(REPLY_PATH)}`, { credentials: 'include' });
      if (!r.ok) return;
      const o = JSON.parse(await r.text());
      const ts = String(o.ts || '');
      if (!ts || ts === lastTsRef.current) return;
      lastTsRef.current = ts;
      try { localStorage.setItem(`dgp-diagram-replyts-${workspaceId || 'default'}`, ts); } catch { /* */ }
      const reply = String(o.reply || '');
      if (!reply) return;
      setChat(cs => {
        let out = cs;
        if (pendingRef.current) { pendingRef.current = false; out = out.filter(m => !(m.role === 'sys' && m.text === 'AI 思考中…')); }
        return [...out, { role: 'a' as const, text: reply }].slice(-120);
      });
      if (o.diagramReady) syncNow(true);
    } catch { /* */ }
  };
  const sendChat = () => {
    const t = ctext.trim();
    if (!t) return;
    setCtext('');
    pushC({ role: 'u', text: t });
    try {
      if (t === 'help') { pushC({ role: 'a', text: DRAW_CLI_HELP }); return; }
      if (t.startsWith('{') && /"nodes"\s*:/.test(t)) { renderComplete(t); return; }
      if (isAgentIntent(t)) { sendToAgent(t); return; }
      const reply = t.startsWith('/')
        ? { cmds: t.split('\n').map(l => parseCmdLine(l)).filter((c): c is DrawCmd => !!c && c !== 'help'), summary: 'CLI 直执', unknown: [] as string[] }
        : nlToCmds(t);
      if (!reply.cmds.length) { sendToAgent(t); return; }
      const res = applyCmds(reply.cmds);
      pushC({ role: 'a', text: `${reply.summary || ''}\n${res.join('\n')}` + (reply.unknown.length ? `\n⚠ 未识别：${reply.unknown.join('；')}` : '') });
    } catch (e) { pushC({ role: 'a', text: `⚠ ${(e as Error).message}` }); }
  };
  // ---- v5.2 对话成图：同步文件拉取 → 整图渲染 ----
  const SYNC_PATH = 'apps/data-gov-platform/示例图/画布同步.fdraw.json';
  const SYNC_HASH_KEY = `dgp-diagram-sync-${workspaceId || 'default'}`;
  const renderComplete = (jsonText: string) => {
    try {
      const gen = parseGenDiagram(jsonText);
      const pos = layoutComplete(gen.nodes, gen.edges);
      setDoc(doc => {
        doc.title = gen.title;
        doc.nodes = gen.nodes.map(n => {
          const def = SHAPES.find(x => x.id === n.shape)!;
          const p = pos[n.id] || { x: 90, y: 70 };
          return { id: n.id, shape: n.shape as Shape, x: p.x, y: p.y, w: def.w, h: def.h, text: n.text, fill: def.fill, stroke: def.stroke, fontSize: def.fs || 12 } as DNode;
        });
        doc.edges = gen.edges.map((e, i) => ({ id: `E${i + 1}`, from: e.from, to: e.to, label: e.label, style: e.style, color: '#94a3b8' }));
      });
      setSel({ nodes: [], edges: [] });
      pushC({ role: 'a', text: `🎨 完整图已上画布：《${gen.title}》 ${gen.nodes.length}节点 ${gen.edges.length}连线（↩ 可撤销找回原画板）` });
      setTimeout(fit, 60);
    } catch (e) { pushC({ role: 'a', text: `⚠ 成图失败: ${(e as Error).message}` }); }
  };
  const syncNow = async (silent = false) => {
    try {
      const r = await fetch(`/api/v1/workspaces/${workspaceId || 'default'}/files/content?filePath=${encodeURIComponent(SYNC_PATH)}`, { credentials: 'include' });
      if (!r.ok) { if (!silent) pushC({ role: 'sys', text: `同步文件尚未就绪（http ${r.status}）——先把需求发给AI，让它写入 示例图/画布同步.fdraw.json` }); return; }
      const text = await r.text();
      let h = 0; for (let i = 0; i < text.length; i++) h = (h * 31 + text.charCodeAt(i)) >>> 0;
      const last = localStorage.getItem(SYNC_HASH_KEY);
      if (String(h) === last) { if (!silent) pushC({ role: 'sys', text: '同步文件无变化' }); return; }
      localStorage.setItem(SYNC_HASH_KEY, String(h));
      renderComplete(text);
    } catch (e) { if (!silent) pushC({ role: 'sys', text: `⚠ 拉取失败: ${(e as Error).message}` }); }
  };
  useEffect(() => {
    const a = setInterval(() => { pollReply(); }, 2500);
    const b = setInterval(() => { syncNow(true); }, 6000);
    return () => { clearInterval(a); clearInterval(b); };
  }, []);

  return (
    <div style={{ display: 'grid', gridTemplateColumns: '172px 1fr 276px', gap: 10, height: '100%', minHeight: 0 }}>
      {/* 左：形状库 */}
      <div className={styles.card} style={{ padding: 8, overflowY: 'auto', minHeight: 0 }}>
        <div className={styles.cardTitle} style={{ fontSize: 12, marginBottom: 6 }}>形状库<span className={styles.dim}>拖/点到画布</span></div>
        {SHAPES.map(s => (
          <div key={s.id} className={styles.fdLibItem} title={`${s.label}（拖入或点击添加）`}
            draggable
            onDragStart={e => e.dataTransfer.setData('text/plain', s.id)}
            onClick={() => addShape(s.id)}>
            <svg width={72} height={34} viewBox="-6 -4 84 42" style={{ pointerEvents: 'none' }}>
              <ShapeBody n={{ id: 'x', shape: s.id, x: 0, y: 0, w: 72, h: 32, text: '', fill: s.fill, stroke: s.stroke, fontSize: 10 }} />
            </svg>
            <span className={styles.dim} style={{ fontSize: 9.5 }}>{s.label}</span>
          </div>
        ))}
      </div>

      {/* 中：工具条 + 画布 */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: 8, minHeight: 0 }}>
        <div className={styles.card} style={{ padding: '6px 8px', display: 'flex', flexWrap: 'wrap', gap: 5, alignItems: 'center', flexShrink: 0 }}>
          <input className={styles.inp} style={{ minWidth: 96, padding: '4px 8px' }} value={d.title} onChange={e => { docRef.current.title = e.target.value; setD({ ...docRef.current }); persist(); }} placeholder="流程图名" />
          <span style={{ width: 6 }} />
          <button className={styles.qbtn} onClick={undo} title="撤销 Ctrl+Z">↩</button>
          <button className={styles.qbtn} onClick={redo} title="重做 Ctrl+Y">↪</button>
          <span style={{ width: 6 }} />
          <button className={styles.qbtn} onClick={() => zoomBy(0.9)}>−</button>
          <span className={styles.dim} style={{ fontSize: 10, minWidth: 32, textAlign: 'center' }}>{Math.round(zoom * 100)}%</span>
          <button className={styles.qbtn} onClick={() => zoomBy(1.1)}>＋</button>
          <button className={styles.qbtn} onClick={fit} title="适应画布">⤢</button>
          <button className={styles.qbtn} onClick={() => setGrid(g => !g)}>{grid ? '⊞网格' : '□网格'}</button>
          <span style={{ width: 6 }} />
          <button className={styles.qbtn} disabled={sel.nodes.length < 2} style={{ opacity: sel.nodes.length < 2 ? .4 : 1 }} onClick={() => align('l')} title="左对齐">⇤</button>
          <button className={styles.qbtn} disabled={sel.nodes.length < 2} style={{ opacity: sel.nodes.length < 2 ? .4 : 1 }} onClick={() => align('t')} title="顶对齐">⇧</button>
          <button className={styles.qbtn} disabled={sel.nodes.length < 2} style={{ opacity: sel.nodes.length < 2 ? .4 : 1 }} onClick={() => align('sameW')} title="同宽">↔</button>
          <button className={styles.qbtn} disabled={sel.nodes.length < 2} style={{ opacity: sel.nodes.length < 2 ? .4 : 1 }} onClick={() => align('sameH')} title="同高">↕</button>
          <span style={{ width: 6 }} />
          <button className={styles.qbtn} onClick={dupSel} title="创建副本 Ctrl+D">⧉</button>
          <button className={styles.qbtn} onClick={copySel} title="复制 Ctrl+C">复制</button>
          <button className={styles.qbtn} onClick={paste} title="粘贴 Ctrl+V">粘贴</button>
          <button className={styles.qbtn} onClick={delSel} title="删除 Del">🗑</button>
          <span style={{ width: 6 }} />
          <button className={styles.qbtn} onClick={exportSVG} title="导出SVG图片">⇩SVG</button>
          <button className={styles.qbtn} onClick={exportJSON} title="导出画板JSON">⇩JSON</button>
          <label className={styles.qbtn} style={{ cursor: 'pointer' }} title="导入画板JSON">⇧JSON
            <input type="file" accept=".json" style={{ display: 'none' }} onChange={e => { const f = e.target.files?.[0]; if (f) importJSON(f); e.currentTarget.value = ''; }} />
          </label>
          <button className={styles.qbtn} title="重载内置示例图（当前画板可撤销找回）" onClick={() => { if (confirm('载入示例图《造导弹流程图》？当前画板可用↩撤销找回')) { setDoc(doc => { doc.title = SAMPLE_DIAGRAM.title; doc.nodes = JSON.parse(JSON.stringify(SAMPLE_DIAGRAM.nodes)); doc.edges = JSON.parse(JSON.stringify(SAMPLE_DIAGRAM.edges)); }); setSel({ nodes: [], edges: [] }); } }}>🎁示例图</button>
          <button className={styles.qbtn} onClick={clearAll}>🧹清空</button>
        </div>
        <div ref={wrapRef} className={styles.fcWrap} style={{ position: 'relative', flex: 1, minHeight: 0, display: 'flex', flexDirection: 'column' }}>
          <svg ref={svgRef} className={styles.fcSvg} style={{ width: '100%', flex: 1, minHeight: 0, display: 'block', cursor: panRef.current || dragRef.current ? 'grabbing' : 'default', background: grid ? 'radial-gradient(circle, #dbe3ec 1px, transparent 1px) 0 0/16px 16px' : '#f6f8fa' }}
            onWheel={onWheel}
            onDragOver={e => e.preventDefault()}
            onDrop={e => { e.preventDefault(); const s = e.dataTransfer.getData('text/plain') as Shape; if (SHAPE_MAP[s]) addShape(s, svgPt(e)); }}
            onMouseDown={e => { if (e.target === e.currentTarget || (e.target as Element).getAttribute('data-bg') === '1') { panRef.current = { x: pan.x, y: pan.y, px: e.clientX, py: e.clientY }; marqRef.current = svgPt(e); setSel({ nodes: [], edges: [] }); } }}
            onMouseMove={onMove}
            onMouseUp={onUp}
            onMouseLeave={onUp}
            onContextMenu={e => { e.preventDefault(); const r = wrapRef.current!.getBoundingClientRect(); const el = (e.target as Element).closest?.('[data-nid],[data-eid]'); const nid0 = el?.getAttribute('data-nid'); const eid = el?.getAttribute('data-eid'); setMenu({ x: e.clientX - r.left, y: e.clientY - r.top, target: nid0 ? { kind: 'node', id: nid0 } : eid ? { kind: 'edge', id: eid! } : { kind: 'canvas' } }); }}>
            <defs>
              <marker id="fd-a" markerWidth="8" markerHeight="8" refX="7" refY="3.5" orient="auto"><polygon points="0 0, 8 3.5, 0 7" fill="#94a3b8" /></marker>
              <marker id="fd-a-on" markerWidth="8" markerHeight="8" refX="7" refY="3.5" orient="auto"><polygon points="0 0, 8 3.5, 0 7" fill="#ef4444" /></marker>
            </defs>
            <rect data-bg="1" x={-6000} y={-6000} width={16000} height={16000} fill="transparent" />
            <g data-world transform={`translate(${pan.x},${pan.y}) scale(${zoom})`}>
              {docRef.current.edges.map(e => {
                const ep = edgePath(e);
                if (!ep) return null;
                const on = sel.edges.includes(e.id);
                return (
                  <g key={e.id} data-eid={e.id} style={{ cursor: 'pointer' }}
                    onClick={ev => { ev.stopPropagation(); setSel({ nodes: [], edges: [e.id] }); }}
                    onDoubleClick={ev => { ev.stopPropagation(); setEditing({ kind: 'edge', id: e.id, value: e.label }); }}>
                    <path d={ep.d} fill="none" stroke={on ? '#ef4444' : e.color} strokeWidth={on ? 2 : 1.4} markerEnd={on ? 'url(#fd-a-on)' : 'url(#fd-a)'} />
                    <path d={ep.d} fill="none" stroke="transparent" strokeWidth={10} />
                    {e.label ? <text x={(ep.p1.x + ep.p2.x) / 2} y={(ep.p1.y + ep.p2.y) / 2 - 5} textAnchor="middle" fontSize={9.5} fill="#475569" pointerEvents="none">{e.label}</text> : null}
                  </g>
                );
              })}
              {linkGhost ? <line x1={linkGhost.x1} y1={linkGhost.y1} x2={linkGhost.x2} y2={linkGhost.y2} stroke="#10b981" strokeDasharray="4 3" strokeWidth={1.6} pointerEvents="none" /> : null}
              {docRef.current.nodes.map(n => {
                const on = isSel(n.id);
                const anchors: [number, number][] = [[n.w / 2, -6], [n.w + 6, n.h / 2], [n.w / 2, n.h + 6], [-6, n.h / 2]];
                return (
                  <g key={n.id} data-nid={n.id} transform={`translate(${n.x},${n.y})`} style={{ cursor: 'move' }}
                    onMouseEnter={() => setHoverId(n.id)} onMouseLeave={() => setHoverId(h => h === n.id ? null : h)}
                    onMouseDown={e => {
                      e.stopPropagation();
                      if (!on) toggleSel(n.id, e.shiftKey);
                      else if (e.shiftKey) toggleSel(n.id, true);
                      const p = svgPt(e);
                      const selNow = on || isSel(n.id) ? sel.nodes : [n.id];
                      dragRef.current = { ox: p.x - n.x, oy: p.y - n.y, moved: docRef.current.nodes.filter(x => selNow.includes(x.id) || x.id === n.id).map(x => ({ id: x.id, x: x.x, y: x.y })) };
                    }}
                    onDoubleClick={e => { e.stopPropagation(); setEditing({ kind: 'node', id: n.id, value: n.text }); }}>
                    <ShapeBody n={n} />
                    <ShapeText n={n} />
                    {on ? <rect x={-4} y={-4} width={n.w + 8} height={n.h + 8} rx={6} fill="none" stroke="#10b981" strokeDasharray="4 3" strokeWidth={1.4} pointerEvents="none" /> : null}
                    {hoverId === n.id ? anchors.map(([ax, ay], k) => (
                      <circle key={k} cx={ax} cy={ay} r={5} fill="#10b981" stroke="#fff" strokeWidth={1.4} style={{ cursor: 'crosshair' }}
                        onMouseDown={e => { e.stopPropagation(); const p = svgPt(e); linkRef.current = { from: n.id, x: p.x, y: p.y }; setLinkGhost({ x1: ax + n.x, y1: ay + n.y, x2: p.x, y2: p.y }); }} />
                    )) : null}
                  </g>
                );
              })}
              {marq ? <rect x={marq.x} y={marq.y} width={marq.w} height={marq.h} fill="rgba(16,185,129,.08)" stroke="#10b981" strokeDasharray="4 3" pointerEvents="none" /> : null}
            </g>
          </svg>
          <div className={styles.dim} style={{ fontSize: 10, padding: '3px 8px', background: '#f8fafc', borderTop: '1px solid #e2e8f0' }}>
            拖形状入库 · 拉绿点连线 · 双击改字 · 框选/Shift多选 · 右键菜单 · 滚轮缩放 · 拖背景平移 · Del删 · Ctrl+Z/Y/D/C/V/A
          </div>
          {menu ? (
            <div className={styles.fdMenu} style={{ left: menu.x, top: menu.y }}>
              {menu.target.kind === 'node' ? (<>
                {menuBtn('✏️ 编辑文字', () => setEditing({ kind: 'node', id: menu.target.id!, value: node(menu.target.id)?.text || '' }))}
                {menuBtn('⧉ 创建副本', () => { setSel({ nodes: [menu.target.id!], edges: [] }); setTimeout(dupSel, 0); })}
                {menuBtn('🗑 删除', () => { setSel({ nodes: [menu.target.id!], edges: [] }); setTimeout(delSel, 0); })}
              </>) : menu.target.kind === 'edge' ? (<>
                {menuBtn('✏️ 编辑标签', () => setEditing({ kind: 'edge', id: menu.target.id!, value: docRef.current.edges.find(x => x.id === menu.target.id)?.label || '' }))}
                {menuBtn('🔁 反转方向', () => setDoc(doc => { const e0 = doc.edges.find(x => x.id === menu.target.id); if (e0) { const t = e0.from; e0.from = e0.to; e0.to = t; } }))}
                {menuBtn('📐 直线↔折线', () => setDoc(doc => { const e0 = doc.edges.find(x => x.id === menu.target.id); if (e0) e0.style = e0.style === 'straight' ? 'poly' : 'straight'; }))}
                {menuBtn('🗑 删除连线', () => setDoc(doc => { doc.edges = doc.edges.filter(x => x.id !== menu.target.id); }))}
              </>) : (<>
                {menuBtn('🔲 全选', () => setSel({ nodes: docRef.current.nodes.map(n => n.id), edges: [] }))}
                {menuBtn('📋 粘贴', paste)}
                {menuBtn('⤢ 适应画布', fit)}
              </>)}
            </div>
          ) : null}
          {editing ? (() => {
            const left = editing.kind === 'node'
              ? (node(editing.id)!.x + pan.x) * zoom
              : (() => { const e0 = docRef.current.edges.find(x => x.id === editing.id); if (!e0) return 0; const a = box(node(e0.from)!), b = box(node(e0.to)!); return ((a.cx + b.cx) / 2 - 40) * zoom + pan.x; })();
            const top = editing.kind === 'node'
              ? (node(editing.id)!.y + node(editing.id)!.h / 2 - 10) * zoom + pan.y
              : (() => { const e0 = docRef.current.edges.find(x => x.id === editing.id); if (!e0) return 0; const a = box(node(e0.from)!), b = box(node(e0.to)!); return ((a.cy + b.cy) / 2 - 10) * zoom + pan.y; })();
            return (
              <input autoFocus className={styles.fcInp} style={{ position: 'absolute', left, top, width: 160, zIndex: 50 }}
                value={editing.value} onChange={e => setEditing({ ...editing, value: e.target.value })}
                onBlur={applyEdit} onKeyDown={e => { if (e.key === 'Enter') applyEdit(); if (e.key === 'Escape') setEditing(null); }} />
            );
          })() : null}
        </div>
      </div>

      {/* 右：属性面板 + 💬AI改图对话框 */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: 10, minHeight: 0 }}>
        <div className={styles.card} style={{ padding: 10, overflowY: 'auto', flexShrink: 0, maxHeight: '38%' }}>
          <div className={styles.cardTitle} style={{ fontSize: 12, marginBottom: 6 }}>属性<span className={styles.dim}>{sel.nodes.length + sel.edges.length ? `已选 ${sel.nodes.length}节点 ${sel.edges.length}连线` : '未选择'}</span></div>
          {one ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 7 }}>
              <div className={styles.feRow}><span className={styles.feLabel}>文字</span>
                <input className={styles.feInp} style={{ flex: 1 }} defaultValue={one.text} key={`t-${one.id}`} onBlur={e => setDoc(doc => { const n = doc.nodes.find(x => x.id === one.id); if (n) n.text = e.target.value; })} /></div>
              <div className={styles.feRow}><span className={styles.feLabel}>形状</span>
                <select className={styles.feSel} value={one.shape} onChange={e => setDoc(doc => { const n = doc.nodes.find(x => x.id === one.id); if (n) n.shape = e.target.value as Shape; })}>
                  {SHAPES.map(sp => <option key={sp.id} value={sp.id}>{sp.label}</option>)}
                </select></div>
              <div className={styles.feRow}><span className={styles.feLabel}>填充</span>
                <input type="color" className={styles.fdColor} value={one.fill} onChange={e => setDoc(doc => { const n = doc.nodes.find(x => x.id === one.id); if (n) n.fill = e.target.value; }, false)} /></div>
              <div className={styles.feRow}><span className={styles.feLabel}>边框</span>
                <input type="color" className={styles.fdColor} value={one.stroke} onChange={e => setDoc(doc => { const n = doc.nodes.find(x => x.id === one.id); if (n) n.stroke = e.target.value; }, false)} /></div>
              <div className={styles.feRow}><span className={styles.feLabel}>字号</span>
                <input className={styles.feInp} type="number" style={{ width: 60 }} defaultValue={one.fontSize} key={`fs-${one.id}`} onBlur={e => setDoc(doc => { const n = doc.nodes.find(x => x.id === one.id); if (n) n.fontSize = Number(e.target.value) || 12; })} /></div>
              <div className={styles.feRow}><span className={styles.feLabel}>宽/高</span>
                <input className={styles.feInp} type="number" style={{ width: 56 }} defaultValue={one.w} key={`w-${one.id}`} onBlur={e => setDoc(doc => { const n = doc.nodes.find(x => x.id === one.id); if (n) n.w = Math.max(30, Number(e.target.value) || 100); })} />
                <input className={styles.feInp} type="number" style={{ width: 56 }} defaultValue={one.h} key={`h-${one.id}`} onBlur={e => setDoc(doc => { const n = doc.nodes.find(x => x.id === one.id); if (n) n.h = Math.max(24, Number(e.target.value) || 60); })} /></div>
            </div>
          ) : oneEdge ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 7 }}>
              <div className={styles.feRow}><span className={styles.feLabel}>标签</span>
                <input className={styles.feInp} style={{ flex: 1 }} defaultValue={oneEdge.label} key={`l-${oneEdge.id}`} onBlur={e => setDoc(doc => { const ed = doc.edges.find(x => x.id === oneEdge.id); if (ed) ed.label = e.target.value; })} /></div>
              <div className={styles.feRow}><span className={styles.feLabel}>线型</span>
                <select className={styles.feSel} value={oneEdge.style} onChange={e => setDoc(doc => { const ed = doc.edges.find(x => x.id === oneEdge.id); if (ed) ed.style = e.target.value as 'straight' | 'poly'; })}>
                  <option value="straight">直线</option><option value="poly">折线</option>
                </select></div>
              <div className={styles.feRow}><span className={styles.feLabel}>颜色</span>
                <input type="color" className={styles.fdColor} value={oneEdge.color} onChange={e => setDoc(doc => { const ed = doc.edges.find(x => x.id === oneEdge.id); if (ed) ed.color = e.target.value; }, false)} /></div>
              <button className={styles.qbtn} onClick={() => setDoc(doc => { const t0 = doc.edges.find(x => x.id === oneEdge.id); if (t0) { const f = t0.from; t0.from = t0.to; t0.to = f; } })}>🔁 反转方向</button>
            </div>
          ) : (
            <div className={styles.dim} style={{ fontSize: 11 }}>选中节点或连线编辑属性；多选可对齐。也可以直接在下方对话框里说人话改图。</div>
          )}
        </div>
        <div className={styles.card} style={{ padding: 8, flex: 1, minHeight: 0, display: 'flex', flexDirection: 'column' }}>
          <div className={styles.cardTitle} style={{ fontSize: 12, marginBottom: 4 }}>🎨 对话成图<span className={styles.dim}>聊清楚 → AI 画完整图上画布</span></div>
          <div className={styles.cpMsgs} style={{ flex: 1, minHeight: 0, background: '#fff', padding: '6px 8px', paddingBottom: 8 }}>
            {chat.map((m, i) => m.role === 'u'
              ? <div key={i} className={styles.cpUser}>{m.text}</div>
              : <div key={i} className={m.role === 'sys' ? styles.cpSys : styles.cpAI} style={{ maxWidth: '100%' }}>{m.text}</div>)}
          </div>
          <div style={{ display: 'flex', gap: 4, marginTop: 6 }}>
            <input className={styles.cpInp} style={{ flex: 1 }} value={ctext} placeholder="直接说话：画一个造房子的流程 ／ 追问 ／ /命令微调"
              onChange={e => setCtext(e.target.value)} onKeyDown={e => { if (e.key === 'Enter') sendChat(); }} />
            <button className={styles.cpChip} onClick={() => syncNow(false)} title="从 示例图/画布同步.fdraw.json 立即拉取AI画好的完整图">🔄成图</button>
            <button className={styles.cpSend} onClick={sendChat}>发送</button>
          </div>
        </div>
      </div>
    </div>
  );
}
