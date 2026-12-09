'use strict';

/**
 * 编排导出器：把一个组装蓝图导出为
 *   1. 组装契约 JSON（可归档、可回放）
 *   2. DSH 插件包（package.json + cordis.patch.yml + index.js + skills/）
 *   3. Claude Code 插件目录（.claude-plugin/plugin.json + skills/ + agents/ + commands/ + hooks/）
 * 每个格式返回 { files: [{ path, text }], filename, summary }，由 zip.cjs 打包下载。
 */

const registry = require('./registry.cjs');
const overlay = require('./overlay.cjs');
const { buildZip } = require('./zip.cjs');

const SCHEMA = 'dgp.assembly/v1';
const KIND_ORDER = ['assistant', 'skill', 'flow', 'tool', 'knowledge', 'model', 'command'];

const SLOTS = ['assistants', 'skills', 'flows', 'nodes', 'tools', 'knowledge', 'models', 'commands'];

const SAFE = /[^a-z0-9._-]+/gi;

function pad(text, spaces) {
  const lines = String(text || '').split('\n');
  return lines.map((line) => (line ? ' '.repeat(spaces) + line : line)).join('\n');
}

function safeName(text, fallback) {
  const out = String(text || '')
    .trim()
    .toLowerCase()
    .replace(SAFE, '-')
    .replace(/^-+|-+$/g, '')
    .slice(0, 48);
  return out || fallback;
}

function short(text, max) {
  const t = String(text || '').replace(/\s+/g, ' ').trim();
  return t.length > max ? `${t.slice(0, max - 1)}…` : t;
}

function assembleMembers(assembly) {
  const members = [];
  const seen = new Set();
  const SLOT_KIND = {
    assistants: 'assistant',
    skills: 'skill',
    flows: 'flow',
    tools: 'tool',
    knowledge: 'knowledge',
    commands: 'command',
  };
  const push = (id, slot) => {
    if (!id) return;
    if (slot === 'nodes') {
      const node = registry.node(id);
      if (!node || seen.has(`node:${node.id}`)) return;
      seen.add(`node:${node.id}`);
      members.push({ slot, resource: node, key: `node:${node.id}` });
      return;
    }
    const kind = SLOT_KIND[slot];
    const hit = registry.resolveAny(id);
    /* 已发布助理等本机新增资源：底库查不到时回落到 overlay 生效视图 */
    const local = kind ? overlay.effectiveGet(`${kind}:${id}`) : null;
    const fallback = local && (!hit || local.kind === kind) ? local : null;
    const key = hit ? registry.keyOf(hit) : kind ? `${kind}:${id}` : String(id);
    if (seen.has(key)) return;
    seen.add(key);
    const resource = overlay.effectiveGet(key) || fallback || hit;
    if (!resource) return;
    members.push({ slot, resource, key });
  };
  for (const slot of SLOTS) {
    const list = assembly[slot];
    if (!list) continue;
    if (slot === 'models') {
      continue;
    }
    for (const id of list) push(id, slot);
  }
  return members;
}

function modelEntries(assembly) {
  const models = { ...(assembly.models || {}) };
  const out = [];
  for (const role of ['general', 'small', 'embed']) {
    const envKey = models[role];
    const resource = registry.resources('model').find((m) => m.envKey === envKey || m.key === role);
    out.push({
      role,
      envKey: envKey || '',
      id: resource ? resource.id : '',
      modelName: resource ? resource.modelName : '',
      label: resource ? resource.label : '',
    });
  }
  return out;
}

/* ---------------------------------------------------------- 组装契约 - */

function buildContract(assembly) {
  const members = assembleMembers(assembly);
  const contract = {
    schema: SCHEMA,
    generatedAt: new Date().toISOString(),
    generator: '数据工作台·资源工坊',
    assembly: {
      id: assembly.id,
      name: assembly.name,
      persona: assembly.persona || '',
      summary: assembly.summary || '',
      source: assembly.source || 'manual',
      discipline: assembly.discipline || {},
    },
    members: members.map((m) => ({
      slot: m.slot,
      kind: m.resource.kind || (m.slot === 'nodes' ? 'node' : 'unknown'),
      id: m.resource.id,
      label: m.resource.label || m.resource.title || m.resource.id,
      docFormat: m.resource.docFormat || 'markdown',
      docChars: String(m.resource.doc || '').length,
      edited: Boolean(m.resource.edited),
      added: Boolean(m.resource.added),
    })),
    models: modelEntries(assembly),
    counts: members.reduce((acc, m) => {
      acc[m.slot] = (acc[m.slot] || 0) + 1;
      return acc;
    }, {}),
  };
  return contract;
}

function contractFiles(assembly) {
  const contract = buildContract(assembly);
  const files = [
    { path: 'assembly.json', text: `${JSON.stringify(contract, null, 2)}\n` },
    { path: 'assembly.md', text: contractMarkdown(contract, assembly) },
  ];
  const members = assembleMembers(assembly);
  for (const m of members) {
    if (!m.resource.doc) continue;
    const name = safeName(m.resource.id, 'resource');
    files.push({ path: `docs/${m.resource.kind}/${name}.md`, text: m.resource.doc });
  }
  return {
    filename: `${safeName(assembly.name, 'assembly')}-contract.zip`,
    files,
    summary: `组装契约 ${contract.members.length} 项成员、${contract.models.length} 个模型槽`,
  };
}

function contractMarkdown(contract, assembly) {
  const lines = [];
  lines.push(`# ${assembly.name}`);
  lines.push('');
  if (assembly.persona) {
    lines.push('## 人设');
    lines.push('');
    lines.push(assembly.persona);
    lines.push('');
  }
  lines.push('## 成员');
  lines.push('');
  lines.push('| 槽位 | 类型 | 标识 | 名称 | 正文 |');
  lines.push('|---|---|---|---|---|');
  for (const m of contract.members) {
    lines.push(`| ${m.slot} | ${registry.KIND_LABEL[m.kind] || m.kind} | \`${m.id}\` | ${short(m.label, 40)} | ${m.docChars} 字${m.edited ? '（已改）' : ''} |`);
  }
  lines.push('');
  lines.push('## 模型槽');
  lines.push('');
  lines.push('| 槽位 | 环境键 | 模型 |');
  lines.push('|---|---|---|');
  for (const m of contract.models) lines.push(`| ${m.role} | \`${m.envKey}\` | ${m.modelName || '未绑定'} |`);
  lines.push('');
  lines.push('## 纪律开关');
  lines.push('');
  lines.push('```json');
  lines.push(JSON.stringify(contract.assembly.discipline, null, 2));
  lines.push('```');
  return `${lines.join('\n')}\n`;
}

/* ------------------------------------------------------- DSH 插件包 - */

function skillFrontmatter(resource) {
  const doc = String(resource.doc || '');
  if (/^---\s*\n/.test(doc) && /\nname:\s*\S+/.test(doc)) return doc;
  const name = safeName(resource.id, 'skill');
  const description = short(resource.description || resource.label || name, 180);
  return `---\nname: ${name}\ndescription: >-\n  ${description}\n---\n\n${doc}`;
}

function buildDshIndex(assembly, skills) {
  return `import { readFileSync, readdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const skillsDir = join(here, 'skills');

export const name = 'dgp-skills-${safeName(assembly.id, 'assembly')}';
export const inject = ['skills'];

function readSkills() {
  const out = new Map();
  let entries = [];
  try {
    entries = readdirSync(skillsDir, { withFileTypes: true });
  } catch {
    return out;
  }
  for (const entry of entries) {
    if (!entry.isDirectory()) continue;
    const file = join(skillsDir, entry.name, 'SKILL.md');
    try {
      out.set(entry.name, readFileSync(file, 'utf8'));
    } catch {
      /* 跳过 */
    }
  }
  return out;
}

export function apply(ctx) {
  const cache = readSkills();
  const provider = {
    list: () => Array.from(cache.keys()),
    get: (id) => {
      const body = cache.get(String(id));
      return body ? { id: String(id), body } : null;
    },
  };
  ctx.skills.registerProvider(() => provider);
}

export default { name, inject, apply };
`;
}

function buildDshBundle(assembly) {
  const members = assembleMembers(assembly);
  const skills = members.filter((m) => m.resource.kind === 'skill' || m.resource.kind === 'flow');
  const slug = safeName(assembly.id || assembly.name, 'assembly');
  const pkgName = `dgp-${slug}`;
  const files = [];

  files.push({
    path: 'README.md',
    text: `# ${assembly.name}\n\n${assembly.summary || ''}\n\n## 安装\n\n1. 解压本目录到任意插件目录；\n2. 在 DSH 插件目录执行安装（或在设置中「从目录安装」）；\n3. 重启后可在「智能体预设」中看到「${assembly.name}」。\n\n## 内容\n\n- 智能体预设：${assembly.name}\n- 技能：${skills.length} 个\n- 成员清单见 assembly.json（随契约包导出）\n`,
  });

  files.push({
    path: 'package.json',
    text: `${JSON.stringify(
      {
        name: pkgName,
        version: '0.1.0',
        description: short(assembly.summary || assembly.name, 200),
        type: 'module',
        main: 'index.js',
        dsh: { bundle: { patch: 'cordis.patch.yml' } },
      },
      null,
      2,
    )}\n`,
  });

  const persona = assembly.persona || `你是「${assembly.name}」。${assembly.summary || ''}`;
  const presetId = `preset-${slug}`;
  const patch = [
    '# 由「数据工作台 · 资源工坊」生成，可手工调整。',
    '- insert:',
    `    - id: ${presetId}`,
    "      name: '@deepseek-ai/dsh-agent-preset'",
    '      config:',
    `        id: ${slug}`,
    `        name: ${JSON.stringify(assembly.name)}`,
    `        description: ${JSON.stringify(short(assembly.summary || assembly.name, 120))}`,
    '        order: 500',
    '        plugins:',
    '          - id: persona',
    "            name: '@deepseek-ai/dsh-persona'",
    '            config:',
    '              prefix: |',
    pad(persona, 16),
  ];
  if (skills.length) {
    patch.push(`    - id: skills-${slug}`);
    patch.push("      name: './index.js'");
  }
  files.push({ path: 'cordis.patch.yml', text: `${patch.join('\n')}\n` });

  if (skills.length) {
    files.push({ path: 'index.js', text: buildDshIndex(assembly, skills) });
    for (const m of skills) {
      const name = safeName(m.resource.id, 'skill');
      files.push({ path: `skills/${name}/SKILL.md`, text: skillFrontmatter(m.resource) });
    }
  }

  const roles = modelEntries(assembly);
  files.push({
    path: 'models.env.example',
    text: `# 模型槽 → 环境键（值不落盘，部署时注入）\n${roles.map((m) => `${m.envKey}=`).join('\n')}\n`,
  });

  const docs = members.filter((m) => m.resource.doc && m.resource.kind !== 'skill' && m.resource.kind !== 'flow');
  for (const m of docs) {
    files.push({ path: `docs/${m.resource.kind}/${safeName(m.resource.id, 'doc')}.md`, text: m.resource.doc });
  }

  return {
    filename: `${slug}-dsh-plugin.zip`,
    files,
    summary: `DSH 插件包：预设 1 个、技能 ${skills.length} 个、参考文档 ${docs.length} 份`,
  };
}

/* ------------------------------------------------ Claude Code 插件 - */

function buildClaudePlugin(assembly) {
  const members = assembleMembers(assembly);
  const skills = members.filter((m) => m.resource.kind === 'skill' || m.resource.kind === 'flow');
  const assistants = members.filter((m) => m.resource.kind === 'assistant');
  const commands = members.filter((m) => m.resource.kind === 'command');
  const slug = safeName(assembly.id || assembly.name, 'assembly');
  const files = [];

  files.push({
    path: '.claude-plugin/plugin.json',
    text: `${JSON.stringify(
      {
        name: slug,
        version: '0.1.0',
        description: short(assembly.summary || assembly.name, 200),
        author: { name: '数据工作台 · 资源工坊' },
      },
      null,
      2,
    )}\n`,
  });

  files.push({
    path: 'README.md',
    text: `# ${assembly.name}（Claude Code 插件）\n\n${assembly.summary || ''}\n\n## 安装\n\n在本目录执行：\n\n\`\`\`bash\nclaude plugin install .\n\`\`\`\n\n或把本目录拷入 \`~/.claude/plugins/\` 后在 Claude Code 中启用。\n\n## 内容\n\n- 技能：${skills.length} 个\n- 智能体：${assistants.length} 个\n- 命令：${commands.length} 个\n`,
  });

  for (const m of skills) {
    const name = safeName(m.resource.id, 'skill');
    files.push({ path: `skills/${name}/SKILL.md`, text: skillFrontmatter(m.resource) });
  }

  for (const m of assistants) {
    const name = safeName(m.resource.id, 'agent');
    const body = String(m.resource.doc || '');
    const description = short(m.resource.role || m.resource.description || m.resource.label, 200);
    files.push({
      path: `agents/${name}.md`,
      text: `---\nname: ${name}\ndescription: >-\n  ${description}\n---\n\n${body}\n`,
    });
  }

  for (const m of commands) {
    const name = safeName(m.resource.id.replace(/^cmd-/, ''), 'command');
    const trigger = m.resource.trigger || m.resource.label || name;
    files.push({
      path: `commands/${name}.md`,
      text: `---\ndescription: ${JSON.stringify(short(trigger, 120))}\n---\n\n${m.resource.doc || ''}\n`,
    });
  }

  files.push({
    path: 'hooks/hooks.json',
    text: `${JSON.stringify({ hooks: [] }, null, 2)}\n`,
  });

  files.push({
    path: 'agents/README.md',
    text: `# 智能体说明\n\n本插件包含 ${assistants.length} 个智能体定义，位于同目录 \`*.md\`。\n`,
  });

  return {
    filename: `${slug}-claude-plugin.zip`,
    files,
    summary: `Claude Code 插件：技能 ${skills.length}、智能体 ${assistants.length}、命令 ${commands.length}`,
  };
}

/* ------------------------------------------------------------ 总入口 - */

const FORMATS = {
  contract: { id: 'contract', label: '组装契约 JSON', build: contractFiles, ext: 'json' },
  dsh: { id: 'dsh', label: 'DSH 插件包', build: buildDshBundle, ext: 'dsh' },
  claude: { id: 'claude', label: 'Claude Code 插件', build: buildClaudePlugin, ext: 'claude' },
};

function build(format, assembly) {
  const def = FORMATS[String(format || 'contract')];
  if (!def) return { ok: false, error: '未知导出格式' };
  if (!assembly) return { ok: false, error: '蓝图不存在' };
  const pack = def.build(assembly);
  return { ok: true, format: def.id, label: def.label, ...pack };
}

function buildPackage(format, assembly) {
  const result = build(format, assembly);
  if (!result.ok) return result;
  const zip = buildZip(result.files);
  return { ...result, zip, bytes: zip.length, fileCount: result.files.length };
}

function validateAssembly(assembly) {
  const issues = [];
  if (!assembly) return { ok: false, issues: [{ level: 'error', message: '蓝图不存在' }] };
  const name = String(assembly.name || '').trim();
  if (!name) issues.push({ level: 'error', message: '蓝图名称不能为空' });
  if (name.length > 80) issues.push({ level: 'error', message: '蓝图名称不能超过 80 字' });
  const members = assembleMembers(assembly);
  if (!members.length) issues.push({ level: 'warn', message: '还没有选择任何成员，导出的是空壳' });
  const missing = [];
  for (const slot of SLOTS) {
    for (const id of assembly[slot] || []) {
      if (!registry.resolveAny(id) && !overlay.effectiveGet(id)) missing.push(id);
    }
  }
  if (missing.length) issues.push({ level: 'warn', message: `有 ${missing.length} 个成员找不到：${missing.slice(0, 5).join('、')}` });
  if (!String(assembly.persona || '').trim()) issues.push({ level: 'warn', message: '人设还是空的，预设会退化为一句简介' });
  const discipline = assembly.discipline || {};
  if (discipline.dualSign && discipline.dualSign.includes('S17') && discipline.gates4 === false) {
    issues.push({ level: 'warn', message: '关闭了四道门却仍要求 S17 双签，口径不一致' });
  }
  return { ok: !issues.some((i) => i.level === 'error'), issues, members: members.length };
}

module.exports = {
  SCHEMA,
  SLOTS,
  FORMATS,
  build,
  buildPackage,
  buildContract,
  buildDshBundle,
  buildClaudePlugin,
  contractFiles,
  validateAssembly,
  assembleMembers,
  modelEntries,
  safeName,
};