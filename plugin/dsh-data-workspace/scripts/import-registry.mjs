#!/usr/bin/env node
/**
 * 数据工作台 · 数据集导入器（P0）
 *
 * 从 catalog-mount-agent 源仓库导入「业务数据目录挂载智能体」的真实资源，
 * 生成确定性的 src/dataset/registry.json（canonical）与 src/dataset/registry.cjs（模块）。
 *
 * 用法:
 *   node scripts/import-registry.mjs --source /Users/apple/catalog-mount-agent
 *   node scripts/import-registry.mjs --source <root> --out <dir>
 *   node scripts/import-registry.mjs --source <root> --out <dir> --check   # 只校验可重复导入，不写文件
 *
 * 权威口径:
 *   - 节点/门/技能挂载: app/terms.py（S1..S19、STATION_SKILLS、HUMAN_STATIONS）
 *   - 门的放行规则: skills/shared/gates.md（门一 S4 永不自动、门二 S9 可自动留审计、
 *     门三 S15 可自动留审计、门四 S17 永不自动双签）
 *   - 工具 17 项: app/tools.py（TOOLS/E_LEVEL/LAYER_ALLOWED）；工具中文描述取
 *     design/03详细设计文档 V6.0 §8.2 工具总表（TL-01..TL-16），TL-17 取 docstring
 *   - 模型 4 项: app/models.py（MODEL_LABEL/NODE_MODEL），环境键名 CM_LLM_GENERAL/SMALL/EMBED
 *   - 知识 20 项: knowledge/kn-01..kn-20.yaml；模板 19 项: templates/tp-01..tp-19.json
 *   - 配置: model.env 只记键名（值不外泄）
 */
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync, existsSync, readdirSync, statSync, mkdirSync } from 'node:fs';
import { join, relative, basename } from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { dirname } from 'node:path';

const __dirname = dirname(fileURLToPath(import.meta.url));
const DEFAULTS = {
  source: '/Users/apple/catalog-mount-agent',
  out: join(__dirname, '..', 'src', 'dataset'),
};

// ---------- 参数 ----------
const args = process.argv.slice(2);
function flag(name) {
  const i = args.indexOf(name);
  return i >= 0 ? args[i + 1] : undefined;
}
const SOURCE_ROOT = flag('--source') || DEFAULTS.source;
const OUT_DIR = flag('--out') || DEFAULTS.out;
const CHECK_ONLY = args.includes('--check');

// ---------- 工具 ----------
const sha3_24 = (s) => createHash('sha3-256').update(s, 'utf8').digest('hex').slice(0, 24);
const read = (p) => readFileSync(p, 'utf8');
const exists = (p) => existsSync(p);
const dirs = (p) =>
  exists(p) ? readdirSync(p).filter((n) => statSync(join(p, n)).isDirectory()).sort() : [];

// ---------- 1. Python 事实提取 ----------
mkdirSync(OUT_DIR, { recursive: true });
const factsPath = '/tmp/dw-import-facts.json';
execFileSync('python3', [join(__dirname, 'extract-facts.py'), SOURCE_ROOT, factsPath], {
  stdio: ['ignore', 'inherit', 'inherit'],
});
const facts = JSON.parse(read(factsPath));
const T = facts.terms;
const TOOL_FACTS = facts.tools;
const MODEL_FACTS = facts.models;

// ---------- 2. YAML 极简解析（frontmatter 与 kn yaml） ----------
/** 解析 SKILL.md frontmatter: 返回 { name, description(折行已合并), version, license, compatibility } */
function parseFrontmatter(text) {
  const m = text.match(/^---\s*\n([\s\S]*?)\n---\s*\n/);
  const fm = {};
  if (!m) return fm;
  const lines = m[1].split('\n');
  let key = null;
  let buf = [];
  const flush = () => {
    if (!key) return;
    fm[key] = buf.join(' ');
    key = null;
    buf = [];
  };
  for (const line of lines) {
    const kv = line.match(/^([A-Za-z_][\w-]*):\s*(.*)$/);
    if (kv && !line.startsWith('  ') && !line.startsWith('\t')) {
      flush();
      key = kv[1];
      const v = kv[2].trim();
      if (v === '>' || v === '>-' || v === '|' || v === '|-' || v === '') buf = [];
      else if (v) buf = [v];
    } else {
      if (key) buf.push(line.trim());
    }
  }
  flush();
  return fm;
}

/** 解析 kn-*.yaml 顶层的简单位置: id/title/scope/owner/source/version/review/tags/body */
function parseKnYaml(text) {
  const out = {};
  let key = null;
  let buf = [];
  const flush = () => {
    if (!key) return;
    out[key] = buf.join(' ');
    key = null;
    buf = [];
  };
  for (const line of text.split('\n')) {
    if (line.startsWith('- ')) {
      if (key === 'tags') (out.tags = out.tags || []).push(line.slice(2).trim());
      continue;
    }
    const kv = line.match(/^([A-Za-z_][\w-]*):\s*(.*)$/);
    if (kv) {
      flush();
      key = kv[1];
      if (kv[2].trim()) buf = [kv[2].trim()];
      else buf = [];
    } else {
      const t = line.trim();
      if (key && t && t !== '#') buf.push(t);
    }
  }
  flush();
  return out;
}

// ---------- 3. 门：gates.md 与 terms.py 交叉 ----------
// 行的第四单元格可能带 ** 与 （说明），只判断是否含「永不自动」；signers 以 terms.py 为准
const gatesMd = read(join(SOURCE_ROOT, 'skills', 'shared', 'gates.md'));
const gateRows = [...gatesMd.matchAll(/^\|\s*\*\*(门[一二三四])\*\*\s*\|\s*(S\d+)\s+[^|]*\|\s*([^|]+)\|\s*(.+?)\s*\|\s*$/gm)];
const HUMAN = T.HUMAN_STATIONS; // {S4:{decision,signers},...}
const gateNodes = ['S4', 'S9', 'S15', 'S17'];
const gates = gateNodes.map((node, i) => {
  const row = gateRows.find((r) => r[2] === node) || null;
  const autoTxt = row ? row[4] : '';
  const never = autoTxt.includes('永不自动');
  const signers = HUMAN[node]?.signers || [];
  return {
    id: `gate-${i + 1}`,
    label: `门${'一二三四'[i]}`,
    node,
    nodeLabel: T.S[node],
    signers,
    policy: never ? 'never' : 'conditional',
    rule: never ? '永不自动，必须人工签署' : '客观条件全满足时可自动放行，留审计、可撤销',
    sourcePath: 'skills/shared/gates.md',
    docHash: sha3_24(gatesMd),
  };
});

// ---------- 4. 技能资源 ----------
const SKILL_DIRS = dirs(join(SOURCE_ROOT, 'skills'));
const skDirs = SKILL_DIRS.filter((n) => /^sk-\d{2}-[a-z0-9-]+$/.test(n));
const chainDirs = SKILL_DIRS.filter((n) => n.startsWith('chain-'));
const knowledgeIds = readdirSync(join(SOURCE_ROOT, 'knowledge'))
  .filter((n) => /^kn-\d{2}\.yaml$/.test(n))
  .map((n) => n.replace('.yaml', ''))
  .sort();
const templateIds = readdirSync(join(SOURCE_ROOT, 'templates'))
  .filter((n) => /^tp-\d{2}\.json$/.test(n))
  .map((n) => n.replace('.json', ''))
  .sort();
const toolIds = Object.keys(TOOL_FACTS.FUNCTIONS).sort(); // TL-01..TL-17

// 链 → 节点范围（依据 chain-mount-pipeline SKILL.md 总览图，确定性）
const FLOW_NODE_RANGES = {
  'chain-mount-pipeline': { l5: null, from: 1, to: 19, label: '挂载全流程总编排' },
  'chain-L5-1-mount-task': { l5: 'L5-1', from: 1, to: 4, label: 'L5-1 挂载任务确定' },
  'chain-L5-2-plan-build': { l5: 'L5-2', from: 5, to: 12, label: 'L5-2 挂载方案生成' },
  'chain-L5-3-acceptance': { l5: 'L5-3', from: 13, to: 15, label: 'L5-3 挂载方案验收' },
  'chain-L5-4-release': { l5: 'L5-4', from: 16, to: 19, label: 'L5-4 执行上线发布' },
};

const REF_RE = /(sk-\d{2}-[a-z0-9-]+|KN-\d{1,2}|TL-\d{1,2}|TP-\d{1,2}|chain-[a-z0-9-]+|decision-card)/g;
const refsOf = (text) => [...new Set(text.match(REF_RE) || [])];
const refKinds = (ref) =>
  /^KN-\d+$/.test(ref) ? 'knowledge' : /^TL-\d+$/.test(ref) ? 'tool' : /^TP-\d+$/.test(ref) ? 'template' : ref.startsWith('chain-') ? 'flow' : 'skill';

// ---------- 清退类别（V5：资源库只保留技能 / 知识 / 模型 / 工具）----------
// 模板 / 规范 / 配置 三类不进底库；其编号引用（TP-xx）随之清退，不计未解析。
const RETIRED_KINDS = new Set(['template', 'convention', 'config']);
const RETIRED_REF_RE = /^TP-\d{1,2}$/;
const stripRetiredRefs = (r) => (r && Array.isArray(r.refs) ? { ...r, refs: r.refs.filter((x) => !RETIRED_REF_RE.test(x)) } : r);

function parseSkillResource(dir) {
  const srcPath = `skills/${dir}/SKILL.md`;
  const text = read(join(SOURCE_ROOT, srcPath));
  const fm = parseFrontmatter(text);
  const m = text.match(/^#\s+(.+)$/m);
  const h1 = m ? m[1].trim() : dir;
  const compat = fm.compatibility || '';
  const chainM = compat.match(/链位置[：:]\s*([^；;,\n]+)/);
  const chain = chainM ? (chainM[1].includes('顶层') ? '顶层' : chainM[1].trim()) : '';
  const up = compat.match(/上家\s+([\w-]+(?:[、,，]\s*[\w-]+)*)/);
  const down = compat.match(/下家\s+([\w-]+(?:[、,，]\s*[\w-]+)*)/);
  return {
    kind: 'skill',
    id: fm.name || dir,
    seq: parseInt(dir.replace(/\D/g, ''), 10) || 0,
    label: h1,
    dir,
    description: (fm.description || '').trim(),
    version: fm.version || '',
    license: fm.license || '',
    chain,
    prev: up ? up[1].split(/[、,，]/).map((s) => s.trim()).filter(Boolean) : [],
    next: down ? down[1].split(/[、,，]/).map((s) => s.trim()).filter(Boolean) : [],
    refs: refsOf(text),
    docHash: sha3_24(text),
    sourcePath: srcPath,
  };
}

const skillResources = [];
for (const dir of [...skDirs.filter((d) => /^sk-\d{2}-/.test(d)).sort(), 'decision-card']) {
  if (!exists(join(SOURCE_ROOT, 'skills', dir, 'SKILL.md'))) continue;
  skillResources.push(parseSkillResource(dir));
}
// 反向映射：terms.py STATION_SKILLS → 技能的「覆盖节点」；decision-card 支撑全部四道门（gates.md 卡面要求）
for (const r of skillResources) {
  r.stations = Object.entries(T.STATION_SKILLS)
    .filter(([, sk]) => sk.includes(r.id))
    .map(([s]) => s);
  r.gates = r.id === 'decision-card' ? gates.map((g) => g.id) : gates.filter((g) => r.stations.includes(g.node)).map((g) => g.id);
  // 站技能 H1 里若带站号，以 terms.py 权威站号为准纠正（例：sk-04 H1 写「S3」，实际站 S4）
  const m = r.label.match(/^S(\d+)\s*[·,，:：\-—]?\s*(.+)$/);
  if (m && r.stations.length) {
    const minStation = Math.min(...r.stations.map((s) => parseInt(s.slice(1), 10)));
    r.label = `S${minStation} ${m[2]}`;
  }
}

// ---------- 5. 工具 ----------
// design V6.0 §8.2 工具总表（TL-01..TL-16）
const designDocPath = join(SOURCE_ROOT, 'design/03详细设计文档/业务数据目录挂载智能体_详细设计_V6.0.md');
const designDoc = exists(designDocPath) ? read(designDocPath) : '';
const designTools = new Map();
for (const row of designDoc.matchAll(/^\|\s*(TL-\d{2})\s*\|\s*`?([a-z_0-9]+)`?\s*\|\s*([^|]+)\|\s*(E[0-9][^|]*?)\s*\|\s*([^|]+)\|\s*([^|]*)\|\s*([^|]*)\|\s*([^|]*)\|\s*([^|]*)\|\s*$/gm)) {
  designTools.set(row[1], { fn: row[2], layer: row[3].trim(), level: row[4].trim(), contract: row[5].trim() });
}
const toolSrc = read(join(SOURCE_ROOT, 'app', 'tools.py'));
const toolResources = toolIds.map((tid) => {
  const fn = TOOL_FACTS.FUNCTIONS[tid];
  const dt = designTools.get(tid);
  const doc = (TOOL_FACTS.DOCS[tid] || '').split('\n')[0] || '';
  const layers = Object.entries(TOOL_FACTS.LAYER_ALLOWED)
    .filter(([, ids]) => ids.includes(tid))
    .map(([k]) => k);
  return {
    kind: 'tool',
    id: tid,
    fn,
    layers,
    level: TOOL_FACTS.E_LEVEL[tid] || (dt && dt.level) || '',
    label: dt ? `TL-${tid.slice(3)} ${fn}` : fn,
    description: (dt && dt.contract) || doc,
    docHash: sha3_24(toolSrc + '#' + tid),
    sourcePath: 'app/tools.py',
  };
});

// ---------- 6. 模型 ----------
const modelSrc = read(join(SOURCE_ROOT, 'app', 'models.py'));

// 模型档案：从 app/models.py 源码/模块文档提取的事实（不读 env 实际值）
const MODEL_DOC = {
  general: { type: '大模型', duty: '语义归纳、业务语言改写、信号归因', provider: '企业模型网关' },
  discriminative: { type: '小模型', duty: '表格结构识别、字段抽取、中文名生成兜底', provider: '企业模型网关' },
  embedding: { type: '向量模型', duty: '向量化检索；本期不启用，匹配用结构签名 + 规则评分替代', provider: '企业模型网关' },
  rules: { type: '算法规则', duty: '质检、对账、行数闭合、匹配评分等确定性判定', provider: '内置运行时（offline）' },
};
const generalDefault = /CM_LLM_GENERAL",\s*"([^"]+)"/.exec(modelSrc);
const embedDefault = /CM_LLM_EMBED",\s*"([^"]+)"/.exec(modelSrc);
const embedEnabledDefault = /CM_EMBEDDING_ENABLED",\s*"([^"]+)"/.exec(modelSrc);
const gatewayDefault = /CM_MODEL_BASE_URL",\s*"([^"]+)"/.exec(modelSrc);
const MODEL_CONST = {
  generalName: generalDefault ? generalDefault[1] : '',
  embedName: embedDefault ? embedDefault[1] : '',
  embedEnabled: embedEnabledDefault ? embedEnabledDefault[1] : '',
  gateway: gatewayDefault ? gatewayDefault[1] : '',
};
const MODEL_ENV = { general: 'CM_LLM_GENERAL', discriminative: 'CM_LLM_SMALL', embedding: 'CM_LLM_EMBED' };
const modelOrder = ['general', 'discriminative', 'embedding', 'rules'];
const modelResources = modelOrder.map((key) => {
  const usedBy = Object.entries(MODEL_FACTS.NODE_MODEL)
    .filter(([, ks]) => ks.includes(key))
    .map(([s]) => s);
  const doc = MODEL_DOC[key] || { type: '', duty: '', provider: '' };
  const isRules = key === 'rules';
  const isEmbed = key === 'embedding';
  const isSmall = key === 'discriminative';
  const modelName = isRules ? '内置离线（无模型标识）' : isEmbed ? MODEL_CONST.embedName : MODEL_CONST.generalName;
  const note = isSmall
    ? `${MODEL_ENV[key] || 'CM_LLM_SMALL'} · 未配置时与通用大模型同款`
    : isEmbed
      ? `${MODEL_ENV[key] || 'CM_LLM_EMBED'} · 启用开关 CM_EMBEDDING_ENABLED 默认 ${MODEL_CONST.embedEnabled}（本期不启用）`
      : MODEL_ENV[key] || '';
  return {
    kind: 'model',
    id: `model-${key}`,
    key,
    label: MODEL_FACTS.MODEL_LABEL[key] || key,
    envKey: MODEL_ENV[key] || '',
    type: doc.type,
    modelName,
    provider: doc.provider,
    duty: doc.duty,
    endpoint: isRules ? '' : MODEL_CONST.gateway,
    params: '',
    note,
    usedByNodes: usedBy.sort(),
    seededStatus: key === 'embedding' ? 'paused' : 'active',
    description: MODEL_FACTS.MODEL_LABEL[key] ? `节点模型绑定 ${usedBy.length} 个节点` : '',
    docHash: sha3_24(modelSrc + '#' + key),
    sourcePath: 'app/models.py',
  };
});

// ---------- 7. 知识 / 模板 / 配置 / 规范 / 助理 / 命令 ----------
const knowledgeResources = knowledgeIds.map((fn) => {
  const srcPath = `knowledge/${fn}.yaml`;
  const text = read(join(SOURCE_ROOT, srcPath));
  const k = parseKnYaml(text);
  const id = k.id || fn.toUpperCase();
  return {
    kind: 'knowledge',
    id,
    title: k.title || id,
    scope: k.scope || '',
    owner: k.owner || '',
    source: k.source || '',
    version: k.version || '',
    review: k.review || '',
    tags: k.tags || [],
    summary: (k.body || '').slice(0, 120),
    docHash: sha3_24(text),
    sourcePath: srcPath,
  };
});

const templateResources = templateIds.map((fn) => {
  const srcPath = `templates/${fn}.json`;
  const t = JSON.parse(read(join(SOURCE_ROOT, srcPath)));
  const id = t.id || fn.toUpperCase();
  return {
    kind: 'template',
    id,
    name: t.name || id,
    family: t.family || '',
    version: t.version || '',
    fields: t.fields || [],
    sheets: t.sheets || null,
    required: t.required || [],
    notes: t.notes || '',
    docHash: sha3_24(read(join(SOURCE_ROOT, srcPath))),
    sourcePath: srcPath,
  };
});

const modelEnvKeys = [
  ...new Set(
    read(join(SOURCE_ROOT, 'model.env'))
      .split('\n')
      .map((l) => l.trim())
      .filter((l) => /^[A-Z_]+=/.test(l))
      .map((l) => l.slice(0, l.indexOf('='))),
  ),
];
const configResources = [
  {
    kind: 'config',
    id: 'cfg-model-env',
    label: 'model.env',
    keys: modelEnvKeys,
    masked: true,
    description: `模型与出站配置（${modelEnvKeys.length} 键，值不落盘）`,
    sourcePath: 'model.env',
  },
];

const CONVENTION_DOCS = [
  ['conv-shared-readme', '跨技能共享约定（总览）', 'skills/shared/README.md'],
  ['conv-handoff', '节点交接契约', 'skills/shared/handoff.md'],
  ['conv-gates', '人工门口径', 'skills/shared/gates.md'],
  ['conv-artifacts', '产物命名与落位', 'skills/shared/artifacts.md'],
  ['conv-evidence', '证据链与可复算', 'skills/shared/evidence.md'],
];
const conventionResources = CONVENTION_DOCS.map(([id, label, srcPath]) => ({
  kind: 'convention',
  id,
  label,
  description: label,
  docHash: sha3_24(read(join(SOURCE_ROOT, srcPath))),
  sourcePath: srcPath,
}));

const ASSISTANT_DEFS = [
  {
    id: 'asst-mount-agent',
    label: '业务数据目录挂载智能体',
    role: '总智能体：接单、控制、执行三层编排，串起 4 个 L5 任务 19 个节点',
    layers: ['entry', 'control', 'execution'],
  },
  {
    id: 'asst-control-plane',
    label: '控制面智能体',
    role: '入口强度判定、派工、出站三前置、门签字校验；装配 TL-01..04/13/15/16',
    layers: ['control'],
  },
  {
    id: 'asst-execution-plane',
    label: '执行面智能体',
    role: '只读检索、批次工作区读写、质检、模板填充；装配 TL-05..12/17',
    layers: ['execution'],
  },
];
const assistantResources = ASSISTANT_DEFS.map((a) => ({
  kind: 'assistant',
  id: a.id,
  label: a.label,
  category: '业务数据目录',
  model: 'deepseek-v4.1-flash-1017',
  role: a.role,
  layers: a.layers,
  sourcePath: 'app/engine.py',
  docHash: exists(join(SOURCE_ROOT, 'app', 'engine.py'))
    ? sha3_24(read(join(SOURCE_ROOT, 'app', 'engine.py')) + '#' + a.id)
    : sha3_24('engine-missing#' + a.id),
}));

const commandResources = [
  {
    kind: 'command',
    id: 'cmd-mount-all',
    label: '把这批表全部挂上',
    trigger: '把这批表全部挂上',
    handler: 'chain-mount-pipeline',
    description: '从接单到上线走完全流程（用户总入口）',
    sourcePath: 'skills/chain-mount-pipeline/SKILL.md',
  },
  {
    kind: 'command',
    id: 'cmd-full-run',
    label: '从接单到上线走完',
    trigger: '从接单到上线走完',
    handler: 'chain-mount-pipeline',
    description: '全流程终点视角入口',
    sourcePath: 'skills/chain-mount-pipeline/SKILL.md',
  },
  {
    kind: 'command',
    id: 'cmd-where-am-i',
    label: '这批表走到哪一步了',
    trigger: '这批表走到哪一步了',
    handler: 'chain-mount-pipeline',
    description: '判断当前该跑哪条链、卡在哪个门',
    sourcePath: 'skills/chain-mount-pipeline/SKILL.md',
  },
  {
    kind: 'command',
    id: 'cmd-resume',
    label: '继续这批',
    trigger: '继续这批',
    handler: 'chain-mount-pipeline',
    description: '从停顿点（门）继续，不重跑前面',
    sourcePath: 'skills/chain-mount-pipeline/SKILL.md',
  },
  {
    kind: 'command',
    id: 'evt-inbox-enqueue',
    label: '新批次入队',
    trigger: 'inbox_enqueue',
    handler: 'TL-15',
    description: '渠道消息按 msgId 去重后写入收件箱分区',
    sourcePath: 'app/tools.py',
  },
  {
    kind: 'command',
    id: 'evt-timer-due',
    label: '批次超时到期',
    trigger: 'timer_due',
    handler: 'TL-16',
    description: '定时器到期只写事件，不启动运行',
    sourcePath: 'app/tools.py',
  },
];

// cm.py CLI（若存在）
const extra = [];
if (exists(join(SOURCE_ROOT, 'cm.py'))) {
  extra.push({
    kind: 'tool',
    id: 'cm-cli',
    fn: 'cm.py',
    layers: [],
    level: 'E3',
    label: 'cm.py 命令行',
    description: '人工导入的执行壳：`cm.py import` 只是“人按下按钮”的模拟，生产由人在平台执行',
    docHash: sha3_24(read(join(SOURCE_ROOT, 'cm.py'))),
    sourcePath: 'cm.py',
  });
}

// ---------- 8. 节点 / 流程 / 层 ----------
const STATION_ORDER = T.STATION_ORDER;
const l5Of = (sid) => {
  for (const [l5, sts] of Object.entries(T.L5_STATIONS || {})) if (sts.includes(sid)) return l5;
  return '';
};
const nodeResources = STATION_ORDER.map((sid, idx) => {
  const human = HUMAN[sid] || null;
  const humanExec = T.HUMAN_EXEC_STATIONS[sid] || null;
  const gate = gates.find((g) => g.node === sid) || null;
  return {
    id: sid,
    seq: idx + 1,
    label: T.S[sid],
    l5: l5Of(sid),
    skills: T.STATION_SKILLS[sid] || [],
    human: human ? { decision: human.decision, signers: human.signers } : null,
    humanExec: humanExec || null,
    gate: gate ? gate.id : null,
    models: MODEL_FACTS.NODE_MODEL[sid] || [],
  };
});

const flowResources = chainDirs.map((dir) => {
  const srcPath = `skills/${dir}/SKILL.md`;
  const text = read(join(SOURCE_ROOT, srcPath));
  const fm = parseFrontmatter(text);
  const m = text.match(/^#\s+(.+)$/m);
  const rng = FLOW_NODE_RANGES[dir] || { from: 1, to: 19, l5: null, label: dir };
  const nodes = STATION_ORDER.slice(rng.from - 1, rng.to).map((s) => s);
  const g = gates.filter((x) => nodes.includes(x.node)).map((x) => x.id);
  return {
    kind: 'flow',
    id: fm.name || dir,
    dir,
    label: m ? m[1].trim() : rng.label,
    l5: rng.l5,
    description: (fm.description || '').trim(),
    version: fm.version || '',
    nodes,
    gates: g,
    refs: refsOf(text),
    skills: refsOf(text).filter((r) => /^sk-\d{2}-/.test(r) || r === 'decision-card'),
    docHash: sha3_24(text),
    sourcePath: srcPath,
  };
});

const layers = {
  entry: { label: '入口层', items: [...(TOOL_FACTS.LAYER_ALLOWED['entry'] || [])] },
  control: { label: '控制层', items: [...(TOOL_FACTS.LAYER_ALLOWED['control'] || [])] },
  execution: { label: '执行层', items: [...(TOOL_FACTS.LAYER_ALLOWED['execution'] || [])] },
};

// ---------- 8.5 节点细节（谁做 / 核心功能 / 产出）与节点引用（工具 / 知识） ----------
const NODE_DOC_PATH = join(SOURCE_ROOT, 'docs', '挂载流程-4个L5任务19个节点.md');
const NODE_FULL_PATH = join(SOURCE_ROOT, 'docs', '挂载流程-完整说明.md');
const NODE_REF_PATH = join(SOURCE_ROOT, 'docs', '挂载流程-资源引用关系.md');

const cleanCell = (s) =>
  String(s == null ? '' : s)
    .replace(/\*\*/g, '')
    .replace(/`/g, '')
    .trim();

// 完整说明.md：| S1 | 挂载任务接收 | Agent | 做什么 | 产出 |
const nodeDetailDoc = exists(NODE_FULL_PATH) ? read(NODE_FULL_PATH) : '';
const nodeDetails = new Map();
for (const row of nodeDetailDoc.matchAll(/^\|\s*\*{0,2}(S\d+)\*{0,2}\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*$/gm)) {
  const id = row[1];
  if (nodeDetails.has(id)) continue; // 只取第一张表（逐项说明），忽略门汇总表
  nodeDetails.set(id, {
    label: cleanCell(row[2]),
    who: cleanCell(row[3]),
    core: cleanCell(row[4]),
    outputs: cleanCell(row[5])
      .split(/[、,，]/)
      .map((x) => cleanCell(x))
      .filter(Boolean),
  });
}

// 资源引用关系.md：| L5 | **S1** | 节点名 | 谁做 | 技能 | 工具 | 知识 |
const nodeRefDoc = exists(NODE_REF_PATH) ? read(NODE_REF_PATH) : '';
const nodeRefs = new Map();
for (const row of nodeRefDoc.matchAll(/^\|\s*(L5-\d)\s*\|\s*\*{0,2}(S\d+)\*{0,2}\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*([^|]*?)\s*\|\s*$/gm)) {
  const id = row[2];
  const tools = cleanCell(row[6]) === '—' ? [] : [...cleanCell(row[6]).matchAll(/\d{1,2}/g)].map((m) => `TL-${m[0].padStart(2, '0')}`);
  const knowledge = cleanCell(row[7]) === '—' ? [] : [...cleanCell(row[7]).matchAll(/\d{1,2}/g)].map((m) => `KN-${m[0].padStart(2, '0')}`);
  nodeRefs.set(id, { who: cleanCell(row[4]), tools: [...new Set(tools)], knowledge: [...new Set(knowledge)] });
}

for (const n of nodeResources) {
  const detail = nodeDetails.get(n.id) || null;
  const ref = nodeRefs.get(n.id) || null;
  n.who = (ref && ref.who) || (n.human ? (n.human.signers.length > 1 ? '人·双签' : '人·单签') : n.humanExec ? '人执行' : '自动');
  n.core = detail ? detail.core : '';
  n.outputs = detail ? detail.outputs : [];
  n.tools = ref ? ref.tools : [];
  n.knowledge = ref ? ref.knowledge : [];
}

// ---------- 8.6 文档正文（registry 内嵌；打 client.js 用，运行时不读盘） ----------
// 技能/任务/规范/知识/模板：源文件原文；工具/模型/配置/助理/命令：由结构化字段合成档案页。
const DOC_RAW_KINDS = new Set(['skill', 'flow', 'convention', 'knowledge', 'template']);
const DOC_META = {
  skill: { title: '技能全文（SKILL.md）' },
  flow: { title: '流程全文（SKILL.md）' },
  convention: { title: '共享约定全文' },
  knowledge: { title: '知识条目（YAML 原文）' },
  template: { title: '模板定义（JSON 原文）' },
  tool: { title: '工具档案' },
  model: { title: '模型档案' },
  config: { title: '配置档案' },
  assistant: { title: '助理档案' },
  command: { title: '命令档案' },
};

function synthesizeDoc(resource) {
  const lines = [`# ${resource.label || resource.title || resource.name || resource.id}`, ''];
  const push = (k, v) => {
    const val = cleanCell(v);
    if (val) lines.push(`- **${k}**：${val}`);
  };
  if (resource.kind === 'tool') {
    push('工具标识', resource.id);
    push('函数名', resource.fn);
    push('能级', resource.level || '—');
    push('所属面', (resource.layers || []).map((l) => ({ entry: '入口层', control: '控制层', execution: '执行层' })[l] || l).join(' · ') || '—');
    push('说明', resource.description);
    lines.push('', '## 调用边界', '', resource.level === 'E3' ? 'E3 人工提交级：Agent 不得直接调用生产导入，只能由人执行后 Agent 回读核对。' : '由引擎按层位白名单调用；越权调用返回 403 并写审计。');
  } else if (resource.kind === 'model') {
    push('模型标识', resource.modelName);
    push('类型', resource.type);
    push('提供方', resource.provider);
    push('职责', resource.duty);
    push('接入地址', resource.endpoint || '内置离线');
    push('配置项', resource.note);
    push('绑定节点', (resource.usedByNodes || []).join('、') || '未绑定');
  } else if (resource.kind === 'config') {
    push('配置项数量', String((resource.keys || []).length));
    lines.push('', '## 键名（值不外泄）', '');
    (resource.keys || []).forEach((k) => lines.push(`- \`${k}\``));
  } else if (resource.kind === 'assistant') {
    push('分类', resource.category);
    push('绑定模型', resource.model);
    push('角色', resource.role);
    push('装配层', (resource.layers || []).join(' · '));
  } else if (resource.kind === 'command') {
    push('触发词', resource.trigger);
    push('处理器', resource.handler);
    push('说明', resource.description);
  }
  return lines.join('\n');
}

function withDocs(resources) {
  for (const r of resources) {
    r.docKind = DOC_META[r.kind] ? docKindOf(r.kind) : 'summary';
    if (DOC_RAW_KINDS.has(r.kind) && r.sourcePath && exists(join(SOURCE_ROOT, r.sourcePath))) {
      r.doc = read(join(SOURCE_ROOT, r.sourcePath));
      r.docTitle = DOC_META[r.kind].title;
      r.docFormat = r.kind === 'knowledge' || r.kind === 'template' ? (r.kind === 'knowledge' ? 'yaml' : 'json') : 'markdown';
    } else {
      r.doc = synthesizeDoc(r);
      r.docTitle = DOC_META[r.kind] ? DOC_META[r.kind].title : '档案';
      r.docFormat = 'markdown';
    }
  }
  return resources;
}
function docKindOf(kind) {
  return kind;
}

// ---------- 9. 引用解析 ----------
const knownSkills = new Set(skillResources.map((r) => r.id));
const knownFlows = new Set(flowResources.map((r) => r.id));
const knownTools = new Set(toolResources.map((r) => r.id).concat(extra.map((r) => r.id)));
const knownKnowledge = new Set(knowledgeResources.map((r) => r.id));
const knownTemplates = new Set(templateResources.map((r) => r.id.toUpperCase()));

const unresolved = new Map();
function visit(ref, ownerId) {
  if (RETIRED_REF_RE.test(ref)) return; // 模板已清退，不计未解析引用
  const resolve =
    (refKinds(ref) === 'knowledge' && knownKnowledge.has(ref)) ||
    (refKinds(ref) === 'tool' && knownTools.has(ref)) ||
    (refKinds(ref) === 'template' && knownTemplates.has(ref)) ||
    (refKinds(ref) === 'flow' && knownFlows.has(ref)) ||
    (refKinds(ref) === 'skill' && knownSkills.has(ref));
  if (!resolve) {
    if (!unresolved.has(ref)) unresolved.set(ref, { ref, kind: refKinds(ref), usedBy: [] });
    if (!unresolved.get(ref).usedBy.includes(ownerId)) unresolved.get(ref).usedBy.push(ownerId);
  }
}
for (const r of [...skillResources, ...flowResources]) {
  for (const ref of r.refs) visit(ref, `${r.kind}:${r.id}`);
}
for (const n of nodeResources) for (const s of n.skills) if (!knownSkills.has(s)) visit(s, `node:${n.id}`);
for (const [l, lyr] of Object.entries(layers)) {
  for (const it of lyr.items) {
    if (!knownSkills.has(it) && !knownTools.has(it) && !it.startsWith('evt-')) visit(it, `layer:${l}`);
  }
}
const unresolvedRefs = [...unresolved.values()].sort((a, b) => a.ref.localeCompare(b.ref));

// ---------- 10. 组装与落盘 ----------
const now = new Date().toISOString();
const registry = {
  meta: {
    schemaVersion: 1,
    sourceRoot: SOURCE_ROOT,
    generatedAt: now,
    namingNote:
      'id 即目录名/编号；sk-13-release-readback 覆盖 S16/S17/S18；gate-N 与节点 S4/S9/S15/S17 对应；docHash 为 sha3-256 前 24 位',
    counts: {
      skill: skillResources.length,
      flow: flowResources.length,
      tool: toolResources.length + extra.length,
      model: modelResources.length,
      knowledge: knowledgeResources.length,
      assistant: assistantResources.length,
      command: commandResources.length,
    },
    unresolvedRefs,
    notes: [
      '节点/门/技能站映射以 app/terms.py 为准；SKILLS-MAP.md、MANIFEST.json、design V6.0 §7 的 SK 表仍为旧编号（SK-01..13、门一 S9/S15/S17），未采用',
      '部分技能 description、chain 技能 compatibility、shared/README.md、decision-card 兼容段仍写旧站号/旧门位，均为源仓库未随重编号更新的遗留，原文保留并在 unresolvedRefs 记录',
      'tools: TL-17 后于 design V6.0 §8.2 表格加入，其描述取 tools.py docstring',
      'gates.md 门位与 terms.py 一致（门一 S4、门二 S9、门三 S15、门四 S17 双签）',
      'model.env 值不外泄，仅记录键名',
      'kn-21/kn-24/kn-25/kn-26 在技能文档中被引用但知识库仅 kn-01..kn-20，进入 unresolvedRefs',
      'cm.py 命令行若存在则作为工具资源导入（人工导入执行壳）',
      '技能中文名取各 SKILL.md 首个 H1，与 DETAIL.md 预置命名一致；站技能的站号以 terms.py 为准纠正（sk-04 H1 写 S3、实际站 S4）',
      'TL-14（tl14_import_submit，E3）不在 terms.py LAYER_ALLOWED 任一白名单中，层位留空——UI 层位标签显示「—」',
      'sk-04-mount-confirm 的 SKILL.md frontmatter 无 version/license 字段（源仓库现状），导入后留空',
      '模板 / 规范 / 配置 三类自 V5 起清退，不进底库；正文里出现的 TP-xx 编号仅作普通文本保留',
    ],
  },
  kinds: {
    skill: { label: '技能', order: 1 },
    flow: { label: '任务', order: 2 },
    tool: { label: '工具', order: 3 },
    model: { label: '模型', order: 4 },
    knowledge: { label: '知识', order: 5 },
    assistant: { label: '助理', order: 6 },
    command: { label: '命令', order: 7 },
  },
  resources: [
    ...skillResources,
    ...flowResources,
    ...toolResources,
    ...extra,
    ...modelResources,
    ...knowledgeResources,
    ...assistantResources,
    ...commandResources,
  ].map(stripRetiredRefs),
  nodes: nodeResources,
  flows: [
    // 总编排在前（pipeline 覆盖全部节点与门），L5-1..4 按链序随后
    ...flowResources
      .sort((a, b) => (a.id === 'chain-mount-pipeline' ? -1 : b.id === 'chain-mount-pipeline' ? 1 : a.id.localeCompare(b.id)))
      .map((f) => {
        const rng = FLOW_NODE_RANGES[f.dir] || { from: 1, to: 19 };
        const chainNodes = STATION_ORDER.slice(rng.from - 1, rng.to);
        const chainGates = gates.filter((x) => chainNodes.includes(x.node)).map((x) => x.id);
        return {
          id: f.id,
          label: f.id === 'chain-mount-pipeline' ? '挂载全流程总编排' : f.label,
          l5: rng.l5 ?? null,
          chain: f.dir,
          description: f.id === 'chain-mount-pipeline' ? '4 个 L5 任务、19 个任务节点、14 个流程技能 + decision-card 串成一条可恢复的链' : f.description,
          nodes: chainNodes,
          gates: chainGates,
          skills: f.skills,
          version: f.version,
          docHash: f.docHash,
          sourcePath: f.sourcePath,
        };
      }),
  ],
  gates,
  layers: {
    entry: { label: '入口层', items: layers.entry.items },
    control: { label: '控制层', items: layers.control.items },
    execution: { label: '执行层', items: layers.execution.items },
  },
};

withDocs(registry.resources);

const json = JSON.stringify(registry, null, 2);
if (!CHECK_ONLY) {
  mkdirSync(OUT_DIR, { recursive: true });
  writeFileSync(join(OUT_DIR, 'registry.json'), json + '\n');
  writeFileSync(
    join(OUT_DIR, 'registry.cjs'),
    '// 由 scripts/import-registry.mjs 生成，请勿手改。重新生成: node scripts/import-registry.mjs\n' +
      '\'use strict\';\n' +
      'module.exports = ' +
      json.replace(/\u2028/g, '\\u2028').replace(/\u2029/g, '\\u2029') +
      ';\n',
  );
}

// ---------- 摘要输出 ----------
const kindName = (k) => registry.kinds[k]?.label || k;
const groups = {};
for (const r of registry.resources) {
  groups[r.kind] = groups[r.kind] || [];
  groups[r.kind].push(r.id);
}
console.log('== 导入摘要 ==');
console.log(`源: ${SOURCE_ROOT}`);
console.log(`资源 ${registry.resources.length} 项:`);
for (const k of Object.keys(registry.kinds)) {
  console.log(`  ${kindName(k)} ${groups[k]?.length || 0}: ${(groups[k] || []).join(' ')}`);
}
console.log(`节点 ${registry.nodes.length}: ${registry.nodes.map((n) => n.id).join(' ')}`);
console.log(`流程 ${registry.flows.length}: ${registry.flows.map((f) => f.id).join(' ')}`);
console.log(`门 ${registry.gates.length}: ${registry.gates.map((g) => `${g.id}(${g.node})`).join(' ')}`);
console.log(`层级: 入口[${registry.layers.entry.items.length}] 控制[${registry.layers.control.items.length}] 执行[${registry.layers.execution.items.length}]`);
console.log(`未解析引用 ${unresolvedRefs.length}:`);
for (const u of unresolvedRefs) console.log(`  ${u.ref} (${u.kind}) ← ${u.usedBy.join(', ')}`);
console.log(`输出: ${CHECK_ONLY ? '(check only，不写文件)' : OUT_DIR + '/registry.json + registry.cjs'}`);