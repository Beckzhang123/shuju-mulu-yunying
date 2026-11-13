// drawcmd.ts — 画布 CLI（v5.1）：自然语言/命令行 → 画布操作命令；AI对话框的执行层
// 设计：命令可见（AI产出即CLI行，可复制/修改/直敲）；每批命令=一次撤销点
export type Shape = 'terminator' | 'process' | 'decision' | 'data' | 'document' | 'predefined' | 'preparation' | 'manual' | 'note' | 'database' | 'connector';

export type DrawCmd =
  | { op: 'add'; shape: Shape; text: string; x?: number; y?: number }
  | { op: 'connect'; from: string; to: string; label?: string; style?: 'straight' | 'poly' }
  | { op: 'text'; id: string; text: string }
  | { op: 'move'; id: string; x: number; y: number }
  | { op: 'style'; id: string; fill?: string; stroke?: string; fontSize?: number; w?: number; h?: number; shape?: Shape }
  | { op: 'del'; ids: string[] }
  | { op: 'clear' } | { op: 'sample' } | { op: 'undo' } | { op: 'redo' };


export const SHAPE_WORDS: { shape: Shape; words: string[] }[] = [
  { shape: 'terminator', words: ['开始', '结束', '终止', '胶囊', '起止'] },
  { shape: 'process', words: ['流程', '矩形', '方框', '处理'] },
  { shape: 'decision', words: ['菱形', '判断', '判定', '分支'] },
  { shape: 'data', words: ['数据', '平行四边形'] },
  { shape: 'document', words: ['文档', '文件'] },
  { shape: 'predefined', words: ['预定义', '子流程'] },
  { shape: 'preparation', words: ['准备', '六边形'] },
  { shape: 'manual', words: ['手动输入'] },
  { shape: 'database', words: ['数据库', '圆柱', '存储'] },
  { shape: 'note', words: ['注释', '便签', '备注'] },
  { shape: 'connector', words: ['连接点'] },
];
const COLOR_WORDS: Record<string, [string, string]> = {
  红: ['#fee2e2', '#ef4444'], 黄: ['#fef9c3', '#eab308'], 绿: ['#ecfdf5', '#10b981'], 蓝: ['#eff6ff', '#3b82f6'],
  粉: ['#fdf2f8', '#ec4899'], 紫: ['#eef2ff', '#818cf8'], 橙: ['#fff7ed', '#f97316'], 灰: ['#f1f5f9', '#94a3b8'], 白: ['#ffffff', '#64748b'],
};
export function shapeOf(token: string): Shape | null {
  for (const s of SHAPE_WORDS) if (s.words.some(w => token.includes(w))) return s.shape;
  return null;
}
export function colorOf(token: string): { fill: string; stroke: string } | null {
  for (const k of Object.keys(COLOR_WORDS)) if (token.includes(k)) { const [f, s] = COLOR_WORDS[k]; return { fill: f, stroke: s }; }
  const hex = token.match(/#[0-9a-fA-F]{6}/);
  return hex ? { fill: hex[0], stroke: hex[0] } : null;
}
const coord = (t: string) => { const m = t.match(/(\d{1,4})\s*[,，]\s*(\d{1,4})/); return m ? { x: +m[1], y: +m[2] } : null; };

// ---------------- CLI 行解析 ----------------
export function parseCmdLine(line: string): DrawCmd | null | 'help' {
  const t = line.trim().replace(/^\//, '');
  if (!t) return null;
  if (/^(帮助|help|\?)$/.test(t)) return 'help';
  if (/^清空$/.test(t)) return { op: 'clear' };
  if (/^撤销$/.test(t)) return { op: 'undo' };
  if (/^重做$/.test(t)) return { op: 'redo' };
  if (/^(示例|示例图)$/.test(t)) return { op: 'sample' };
  let m: RegExpMatchArray | null;
  // 加 <形状> <文字> [在 x,y]
  if ((m = t.match(/^(?:加|添加|新增|画一个|画|新建)\s*(.+)$/))) {
    const rest = m[1];
    const shape = shapeOf(rest) || 'process';
    const at = coord(rest);
    let text = rest
      .replace(new RegExp(SHAPE_WORDS.find(s => s.shape === shape)!.words.join('|'), 'g'), '')
      .replace(/一个|一块|个|在.*$/g, '').replace(/^[\s'"“”·]+|[\s'"“”·]+$/g, '');
    return { op: 'add', shape, text: text || '节点', x: at?.x, y: at?.y };
  }
  // 连 A 到 B [标签 x] [折线]
  if ((m = t.match(/^(?:连|连接|连线)\s*(.+?)\s*(?:到|和|与|→|->)\s*(.+)$/))) {
    const [a, bRaw] = [m[1], m[2]];
    const label = bRaw.match(/标签\s*(.+)$/)?.[1] || a.match(/标签\s*(.+)$/)?.[1] || '';
    const style = /折线/.test(t) ? 'poly' as const : 'straight' as const;
    const clean = (s: string) => s.replace(/标签.*$/, '').replace(/折线|直线/g, '').replace(/^[\s'"“”·]+|[\s'"“”·]+$/g, '');
    return { op: 'connect', from: clean(a), to: clean(bRaw), label: label.replace(/折线|直线/g, '').trim(), style };
  }
  // 删
  if ((m = t.match(/^(?:删掉|删除|移除|去掉|删)\s*(.+)$/))) {
    const ids = m[1].split(/和|、|，|,/).map(x => x.trim().replace(/^[\s'"“”·]+|[\s'"“”·]+$/g, '')).filter(Boolean);
    return { op: 'del', ids };
  }
  // 移 A 到 x,y
  if ((m = t.match(/^(?:移|移动)\s*(.+?)\s*(?:到|至)\s*(\d{1,4})\s*[,，]\s*(\d{1,4})$/))) {
    return { op: 'move', id: m[1].trim(), x: +m[2], y: +m[3] };
  }
  // 改 A k=v... / 变成<形状> / 染成<色>
  if ((m = t.match(/^(?:改|修改|设置)\s*(.+)$/))) {
    const rest = m[1];
    const idM = rest.match(/^(N\d+|E\d+|[^ ]+?)(?=\s|$)/);
    const id = idM ? idM[1] : rest;
    const body = rest.slice(id.length);
    const style: Extract<DrawCmd, { op: 'style' }> = { op: 'style', id: id.trim() };
    const kv: Record<string, string> = {};
    for (const pair of body.match(/[一-龥A-Za-z]+=[^\s]+/g) || []) {
      const [k, v] = pair.split('=');
      kv[k] = v;
    }
    if (kv.文字 !== undefined || kv.文本 !== undefined) return { op: 'text', id: id.trim(), text: kv.文字 ?? kv.文本 };
    if (kv.填充) { const c = colorOf(kv.填充) || { fill: kv.填充, stroke: kv.填充 }; style.fill = c.fill; style.stroke = c.stroke; }
    if (kv.边框) style.stroke = colorOf(kv.边框)?.stroke || kv.边框;
    if (kv.字号) style.fontSize = +kv.字号 || 12;
    if (kv.宽) style.w = +kv.宽 || 100;
    if (kv.高) style.h = +kv.高 || 60;
    const become = body.match(/变成|改为|换成为?\s*(.+)$/)?.[1] || '';
    const sh = shapeOf(become) || shapeOf(rest);
    if (sh) style.shape = sh;
    return style;
  }
  return null;
}

// ---------------- 自然语言 → 命令（内置规则脑） ----------------
export interface DrawReply { cmds: DrawCmd[]; summary: string; unknown: string[] }
export function nlToCmds(input: string): DrawReply {
  const segs = input.split(/[；;\n。]+/).map(s => s.trim()).filter(Boolean);
  const cmds: DrawCmd[] = [];
  const unknown: string[] = [];
  for (const seg of segs) {
    // 语序规整：把"在x,y"提前的加法等由 parseCmdLine 兜住；修饰语补齐
    let s = seg
      .replace(/帮我|请|麻烦|一下|我想|先/g, '')
      .replace(/(.)个/g, '$1个') // 保留量词
      .trim();
    const c = parseCmdLine(s);
    if (c === 'help') { unknown.push(seg); continue; }
    if (c) { cmds.push(c); continue; }
    // 变形语序："把X变成菱形" / "将X染成红色" / "X的文字改成Y"
    let m: RegExpMatchArray | null;
    if ((m = s.match(/^(?:把|将)?\s*(.+?)(?:的文字|文本)?(?:改成|改为|换成|修改成|变成|变为|更名成)\s*(.+)$/))) {
      const [a, b] = [m[1].trim(), m[2].trim()];
      const sh = shapeOf(b);
      const co = colorOf(b);
      if (sh) { cmds.push({ op: 'style', id: a, shape: sh }); continue; }
      if (co) { cmds.push({ op: 'style', id: a, fill: co.fill, stroke: co.stroke }); continue; }
      cmds.push({ op: 'text', id: a, text: b }); continue;
    }
    if ((m = s.match(/^(?:把|将)?\s*(.+?)\s*(?:染成|上色|涂成|标成)\s*(.+)$/))) {
      const co = colorOf(m[2]);
      if (co) { cmds.push({ op: 'style', id: m[1].trim(), fill: co.fill, stroke: co.stroke }); continue; }
    }
    if ((m = s.match(/(?:连接|连|加上?连线)\s*(.+?)\s*(?:和|与|到|→)\s*(.+)$/))) {
      cmds.push({ op: 'connect', from: m[1].trim(), to: m[2].trim() }); continue;
    }
    if ((m = s.match(/(?:删除|删掉|去掉|移除)\s*(.+)$/))) { cmds.push({ op: 'del', ids: [m[1].trim()] }); continue; }
    unknown.push(seg);
  }
  return { cmds, summary: cmds.length ? `已生成 ${cmds.length} 条画布命令` : '', unknown };
}

// ---------------- 宿主AI代驾提示词（外部对话大脑 + 本地CLI执行） ----------------
export const DRAW_CLI_HELP = [
  '加 <形状> <文字> [在 x,y]   形状：开始/流程/菱形/数据/文档/预定义/准备/手动输入/数据库/注释/连接点',
  '连 <节点> 到 <节点> [标签 文字] [折线]   节点可用编号(如N3)或文字片段',
  '删 <节点>[和<节点>]',
  '改 <节点> 文字=新文字 ｜ 填充=红/黄/绿/蓝/粉/紫/橙/灰/#rrggbb ｜ 字号=14 ｜ 宽=140 ｜ 变成菱形',
  '移 <节点> 到 x,y   ｜ 清空 ｜ 撤销 ｜ 重做 ｜ 示例',
].join('\n');
export function buildDrawHostPrompt(diagramDigest: string, userText: string): string {
  return [
    '你是流程图画布的改图助手。把用户的自然语言转译为画布CLI命令（只转译不决策）。',
    '## 命令语法（只能用这些命令，每行一条）：', DRAW_CLI_HELP,
    '## 当前画布：', diagramDigest,
    '## 用户原话：', userText,
    '## 输出契约：只输出一个JSON对象 {"commands":["命令行",...],"summary":"一句话"}，不要其他文字。',
  ].join('\n');
}
export function parseHostDrawJson(raw: string): { cmds: DrawCmd[]; summary: string } {
  const m = raw.match(/\{[\s\S]*\}/);
  if (!m) throw new Error('回复不含JSON');
  const o = JSON.parse(m[0]);
  const lines: string[] = Array.isArray(o.commands) ? o.commands.map(String) : [];
  const cmds: DrawCmd[] = [];
  const bad: string[] = [];
  for (const ln of lines) { const c = parseCmdLine(ln); if (c && c !== 'help') cmds.push(c); else bad.push(ln); }
  if (!cmds.length && !bad.length) throw new Error('commands为空');
  return { cmds, summary: String(o.summary || '') + (bad.length ? `（${bad.length}条无法识别已忽略）` : '') };
}

// ---------------- v5.2 对话成图：完整图接收 + 自动布局 ----------------
export interface GenNode { id?: string; shape?: string; text?: string; x?: number; y?: number }
export interface GenEdge { from?: string; to?: string; label?: string; style?: string }
export interface GenDiagram { title?: string; nodes?: GenNode[]; edges?: GenEdge[]; diagram?: { title?: string; nodes?: GenNode[]; edges?: GenEdge[] } }
const VALID_SHAPES = ['terminator', 'process', 'decision', 'data', 'document', 'predefined', 'preparation', 'manual', 'note', 'database', 'connector'];
/** 解析AI产出的完整图JSON（容忍 {diagram:{...}} 包裹、无id、shape别称），返回规范画板数据；不合法抛错 */
export function parseGenDiagram(raw: string): { title: string; nodes: { id: string; shape: Shape; text: string; x?: number; y?: number }[]; edges: { from: string; to: string; label: string; style: 'straight' | 'poly' }[] } {
  const m = raw.match(/\{[\s\S]*\}/);
  if (!m) throw new Error('内容不含JSON');
  const o: GenDiagram = JSON.parse(m[0]);
  const d = o.diagram || o;
  const nodesIn = Array.isArray(d.nodes) ? d.nodes : [];
  const edgesIn = Array.isArray(d.edges) ? d.edges : [];
  if (!nodesIn.length) throw new Error('nodes为空');
  const nodes = nodesIn.map((n, i) => {
    let sh = String(n.shape || 'process');
    if (!VALID_SHAPES.includes(sh)) sh = shapeOf(sh) || 'process';
    return { id: String(n.id || `N${i + 1}`), shape: sh as Shape, text: String(n.text || n.id || '节点'), x: typeof n.x === 'number' ? n.x : undefined, y: typeof n.y === 'number' ? n.y : undefined };
  });
  const idSet = new Set(nodes.map(n => n.id));
  const edges: { from: string; to: string; label: string; style: 'straight' | 'poly' }[] = [];
  for (const e of edgesIn) {
    const f = String(e.from || ''), t = String(e.to || '');
    if (!idSet.has(f) || !idSet.has(t) || f === t) continue;
    if (edges.some(x => x.from === f && x.to === t)) continue;
    edges.push({ from: f, to: t, label: String(e.label || ''), style: e.style === 'poly' ? 'poly' : 'straight' });
  }
  return { title: String(d.title || 'AI生成流程图'), nodes, edges };
}
/** 无坐标节点自动布局：入度0为根 BFS 分层；同层横向排开；回路边改折线 */
export function layoutComplete(nodes: { id: string; x?: number; y?: number }[], edges: { from: string; to: string }[], cx = 340): Record<string, { x: number; y: number }> {
  const indeg = new Map(nodes.map(n => [n.id, 0]));
  for (const e of edges) if (indeg.has(e.to)) indeg.set(e.to, (indeg.get(e.to) || 0) + 1);
  const next = new Map<string, string[]>();
  for (const e of edges) { if (!next.has(e.from)) next.set(e.from, []); next.get(e.from)!.push(e.to); }
  const depth = new Map<string, number>();
  const queue = nodes.filter(n => (indeg.get(n.id) || 0) === 0).map(n => n.id);
  queue.forEach(id => depth.set(id, 0));
  let head = 0;
  const listed = nodes.map(n => n.id);
  if (!queue.length && listed.length) { queue.push(listed[0]); depth.set(listed[0], 0); }
  while (head < queue.length) {
    const cur = queue[head++];
    const d = depth.get(cur) || 0;
    for (const nx of next.get(cur) || []) if (!depth.has(nx)) { depth.set(nx, d + 1); queue.push(nx); }
  }
  for (const id of listed) if (!depth.has(id)) depth.set(id, Math.max(0, ...[...depth.values()]) + 1); // 环上节点垫底
  const byDepth = new Map<number, string[]>();
  for (const n of nodes) { const d = depth.get(n.id) || 0; if (!byDepth.has(d)) byDepth.set(d, []); byDepth.get(d)!.push(n.id); }
  const pos: Record<string, { x: number; y: number }> = {};
  for (const [d, ids] of byDepth) {
    const w = 186;
    ids.forEach((id, i) => { pos[id] = { x: cx + (i - (ids.length - 1) / 2) * w, y: 36 + d * 116 } as never; });
  }
  // 已有坐标者保留
  for (const n of nodes) if (typeof n.x === 'number' && typeof n.y === 'number') pos[n.id] = { x: n.x, y: n.y };
  return pos;
}

// ---------------- v5.3 意图路由：整图/咨询/闲聊 → 交给大模型；明确编辑命令 → CLI ----------------
const CLI_VERB = /^(\/|help$)|^(加|添加|新增|画一个|连|连接|连线|删|删除|移除|去掉|移|移动|改|修改|清空|撤销|重做|示例)/;
export function isAgentIntent(t: string): boolean {
  const x = t.trim();
  if (x.startsWith('{')) return false;          // 整图JSON直渲染
  if (x.startsWith('/')) return false;          // / 前缀强制CLI
  if (/(流程图|流程|架构图|示意图|拓扑图|思维导图|哪些|什么|怎么|为什么|如何)/.test(x)) return true; // 整图/咨询 → 大模型
  if (CLI_VERB.test(x)) return false;           // 明确编辑命令 → CLI
  return true;                                   // 拿不准也交大模型（宁可对话不蠢）
}
// 首轮注入给智能体的协作协议（每轮覆盖写回复文件；成图写同步文件）
export function agentProtocol(): string {
  return [
    '【你是"数据工作台·任务中心"画布AI，正在与用户对话成图。协议：】',
    '1) 每轮回复前，先把给用户的话写入工作区文件 apps/data-gov-platform/示例图/画布对话.fdraw.json（覆盖，UTF-8，严格JSON：{"reply":"给用户的话(口语短句)","status":"thinking|done","diagramReady":false,"ts":"ISO时间戳"}）——先写文件再在对话里说同样内容。',
    '2) 需求不清楚就追问（一次最多2问，口语化）；搞清楚后生成完整流程图并写入 apps/data-gov-platform/示例图/画布同步.fdraw.json（覆盖，格式 {"title":"...","nodes":[{"id":"N1","shape":"process","text":"..."}],"edges":[{"from":"N1","to":"N2","label":"..."}]}；shape∈terminator/process/decision/data/document/predefined/preparation/manual/database/note；分支语义用decision+edge.label；坐标省略由画布自动布局），写完把对话文件更新为 diagramReady:true 并告诉用户"已上画布"。',
    '3) 用户后续微调诉求（加节点/改字/连线）也由你改同步文件重发整图。',
    '4) 全程中文、简短、不许输出代码给用户。',
  ].join('\n');
}
