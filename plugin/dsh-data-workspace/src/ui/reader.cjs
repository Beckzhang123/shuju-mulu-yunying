'use strict';

/**
 * 轻量 Markdown 阅读器（零依赖）。
 * 能力圈：YAML 头、标题 1–4、表格、有序/无序列表、引用、代码块、分隔线、
 * 行内 **粗体** / `代码` / [链接](url)，以及资源标识 chip（可点击下钻）。
 */

const React = require('react');
const { h } = require('./base.cjs');
const registry = require('../engine/registry.cjs');

const CHIP_RE = /(sk-[a-z0-9-]+|chain-[a-z0-9-]+|TL-\d{1,2}|KN-\d{1,2}|TP-\d{1,2}|gate-[1-4])/g;

const CSS = [
  '.dw-doc{padding:4px 0 32px;font-size:13px;line-height:23px;color:var(--dsw-alias-label-primary);word-break:break-word;}',
  '.dw-doc h1,.dw-doc h2,.dw-doc h3,.dw-doc h4{margin:22px 0 10px;font-weight:600;line-height:1.4;}',
  '.dw-doc h1{font-size:18px;}',
  '.dw-doc h2{font-size:16px;}',
  '.dw-doc h3{font-size:14px;}',
  '.dw-doc h4{font-size:13px;color:var(--dsw-alias-label-secondary);}',
  '.dw-doc p{margin:8px 0;}',
  '.dw-doc ul,.dw-doc ol{margin:8px 0;padding-left:22px;}',
  '.dw-doc li{margin:3px 0;}',
  '.dw-doc blockquote{margin:10px 0;padding:6px 12px;border-left:2px solid var(--dsw-alias-border-l2);color:var(--dsw-alias-label-secondary);}',
  '.dw-doc pre{margin:10px 0;padding:10px 12px;border-radius:10px;background:var(--dsw-alias-interactive-bg-hover);overflow:auto;font-size:12px;line-height:19px;}',
  '.dw-doc code{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12px;background:var(--dsw-alias-interactive-bg-hover);border-radius:4px;padding:1px 4px;}',
  '.dw-doc pre code{background:transparent;padding:0;}',
  '.dw-doc table{width:100%;border-collapse:collapse;margin:10px 0;font-size:12px;}',
  '.dw-doc th,.dw-doc td{border:0.5px solid var(--dsw-alias-border-l3);padding:6px 8px;text-align:left;vertical-align:top;}',
  '.dw-doc th{background:var(--dsw-alias-interactive-bg-hover);font-weight:500;}',
  '.dw-doc hr{border:0;border-top:0.5px solid var(--dsw-alias-border-l3);margin:16px 0;}',
  '.dw-doc .dw-fm{margin:0 0 16px;padding:10px 12px;border:0.5px solid var(--dsw-alias-border-l3);border-radius:12px;background:var(--dsw-alias-interactive-bg-hover);}',
  '.dw-doc .dw-fmTitle{font-size:12px;color:var(--dsw-alias-label-tertiary);margin-bottom:6px;}',
  '.dw-doc .dw-fmBody{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:12px;line-height:19px;white-space:pre-wrap;color:var(--dsw-alias-label-secondary);}',
  '.dw-chipLink{display:inline;margin:0 1px;padding:0 4px;border:0;border-radius:6px;background:var(--dsw-alias-interactive-bg-hover);color:var(--dsw-alias-state-business-primary);font:inherit;font-size:12px;cursor:pointer;text-decoration:none;}',
  '.dw-chipLink:hover{text-decoration:underline;}',
  '.dw-doc a{color:var(--dsw-alias-state-business-primary);text-decoration:none;}',
  '.dw-doc a:hover{text-decoration:underline;}',
].join('\n');

function inline(text, ctx, keyPrefix) {
  const parts = [];
  const pattern = /(\*\*[^*]+\*\*|`[^`]+`|\[[^\]]+\]\([^)]+\))/g;
  let last = 0;
  let index = 0;
  const pushText = (chunk) => {
    if (!chunk) return;
    const pieces = chunk.split(CHIP_RE);
    pieces.forEach((piece, i) => {
      if (!piece) return;
      if (CHIP_RE.test(piece) && registry.resolveAny(piece)) {
        const hit = registry.resolveAny(piece);
        parts.push(
          h(
            'button',
            {
              key: `${keyPrefix}-c${index++}`,
              type: 'button',
              className: 'dw-chipLink',
              title: hit.label || hit.id,
              onClick: () => ctx && ctx.onJump && ctx.onJump(registry.keyOf(hit)),
            },
            piece,
          ),
        );
      } else {
        parts.push(piece);
      }
    });
  };
  let match;
  while ((match = pattern.exec(text))) {
    pushText(text.slice(last, match.index));
    const token = match[0];
    if (token.startsWith('**')) {
      parts.push(h('strong', { key: `${keyPrefix}-b${index++}` }, token.slice(2, -2)));
    } else if (token.startsWith('`')) {
      parts.push(h('code', { key: `${keyPrefix}-k${index++}` }, token.slice(1, -1)));
    } else {
      const link = token.match(/^\[([^\]]+)\]\(([^)]+)\)$/);
      if (link) {
        parts.push(
          h('a', { key: `${keyPrefix}-a${index++}`, href: link[2], target: '_blank', rel: 'noreferrer' }, link[1]),
        );
      } else {
        parts.push(token);
      }
    }
    last = match.index + token.length;
  }
  pushText(text.slice(last));
  return parts.length === 1 ? parts[0] : parts;
}

function splitFrontmatter(text) {
  const source = String(text || '');
  if (!source.startsWith('---')) return { frontmatter: '', body: source };
  const end = source.indexOf('\n---', 3);
  if (end < 0) return { frontmatter: '', body: source };
  const after = source.indexOf('\n', end + 4);
  return { frontmatter: source.slice(4, end).trim(), body: after < 0 ? '' : source.slice(after + 1) };
}

function isTableDivider(line) {
  return /^\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)+\|?$/.test(line.trim());
}

function splitRow(line) {
  const trimmed = line.trim().replace(/^\|/, '').replace(/\|$/, '');
  return trimmed.split('|').map((cell) => cell.trim());
}

function renderBlocks(body, ctx) {
  const lines = body.split('\n');
  const blocks = [];
  let i = 0;
  let key = 0;
  while (i < lines.length) {
    const line = lines[i];
    const trimmed = line.trim();

    if (!trimmed) {
      i += 1;
      continue;
    }

    if (trimmed.startsWith('```')) {
      const code = [];
      i += 1;
      while (i < lines.length && !lines[i].trim().startsWith('```')) {
        code.push(lines[i]);
        i += 1;
      }
      i += 1;
      blocks.push(h('pre', { key: `b${key++}` }, h('code', null, code.join('\n'))));
      continue;
    }

    if (/^#{1,4}\s/.test(trimmed)) {
      const level = trimmed.match(/^#+/)[0].length;
      const content = trimmed.replace(/^#+\s*/, '');
      blocks.push(h(`h${Math.min(level, 4)}`, { key: `b${key++}` }, inline(content, ctx, `b${key}`)));
      i += 1;
      continue;
    }

    if (/^([-*+]|\d+\.)\s/.test(trimmed)) {
      const ordered = /^\d+\./.test(trimmed);
      const items = [];
      while (i < lines.length) {
        const current = lines[i].trim();
        if (!/^([-*+]|\d+\.)\s/.test(current)) break;
        items.push(h('li', { key: `li${key++}` }, inline(current.replace(/^([-*+]|\d+\.)\s*/, ''), ctx, `li${key}`)));
        i += 1;
      }
      blocks.push(h(ordered ? 'ol' : 'ul', { key: `b${key++}` }, items));
      continue;
    }

    if (trimmed.startsWith('>')) {
      const quote = [];
      while (i < lines.length && lines[i].trim().startsWith('>')) {
        quote.push(lines[i].trim().replace(/^>\s?/, ''));
        i += 1;
      }
      blocks.push(h('blockquote', { key: `b${key++}` }, inline(quote.join(' '), ctx, `b${key}`)));
      continue;
    }

    if (trimmed.startsWith('|') && i + 1 < lines.length && isTableDivider(lines[i + 1])) {
      const head = splitRow(trimmed);
      i += 2;
      const rows = [];
      while (i < lines.length && lines[i].trim().startsWith('|')) {
        rows.push(splitRow(lines[i].trim()));
        i += 1;
      }
      blocks.push(
        h(
          'table',
          { key: `b${key++}` },
          h('thead', null, h('tr', null, head.map((cell, ci) => h('th', { key: `th${ci}` }, inline(cell, ctx, `th${ci}`))))),
          h(
            'tbody',
            null,
            rows.map((cells, ri) =>
              h(
                'tr',
                { key: `tr${ri}` },
                head.map((_, ci) => h('td', { key: `td${ri}-${ci}` }, inline(cells[ci] || '', ctx, `td${ri}-${ci}`))),
              ),
            ),
          ),
        ),
      );
      continue;
    }

    if (/^(---|\*\*\*|___)$/.test(trimmed)) {
      blocks.push(h('hr', { key: `b${key++}` }));
      i += 1;
      continue;
    }

    const para = [];
    while (i < lines.length) {
      const current = lines[i].trim();
      if (!current || current.startsWith('#') || current.startsWith('```') || current.startsWith('|') || current.startsWith('>') || /^([-*+]|\d+\.)\s/.test(current)) break;
      para.push(current);
      i += 1;
    }
    if (para.length) blocks.push(h('p', { key: `b${key++}` }, inline(para.join(' '), ctx, `b${key}`)));
    else i += 1;
  }
  return blocks;
}

/** 文档阅读视图。ctx: { onJump(key) } */
function DocView(props) {
  const { text, ctx } = props;
  const { frontmatter, body } = splitFrontmatter(text);
  return h(
    'div',
    { className: 'dw-doc' },
    h('style', { 'data-dw-doc': '' }, CSS),
    frontmatter
      ? h(
          'div',
          { className: 'dw-fm' },
          h('div', { className: 'dw-fmTitle' }, '文档头（YAML）'),
          h('div', { className: 'dw-fmBody' }, frontmatter),
        )
      : null,
    ...renderBlocks(body, ctx),
  );
}

module.exports = { DocView, CSS, splitFrontmatter };