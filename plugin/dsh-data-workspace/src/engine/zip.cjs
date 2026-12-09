'use strict';

/**
 * 极简 ZIP 打包器（store 模式，不压缩）。
 * 浏览器端把导出文件列表打成 zip 下载；Node 单测可直接断言字节。
 * 支持 UTF-8 文件名（通用标志位 0x0800）。
 */

const CRC_TABLE = (() => {
  const table = new Int32Array(256);
  for (let n = 0; n < 256; n += 1) {
    let c = n;
    for (let k = 0; k < 8; k += 1) {
      c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    }
    table[n] = c;
  }
  return table;
})();

function crc32(bytes) {
  let c = -1;
  for (let i = 0; i < bytes.length; i += 1) {
    c = CRC_TABLE[(c ^ bytes[i]) & 0xff] ^ (c >>> 8);
  }
  return (c ^ -1) >>> 0;
}

function utf8(text) {
  if (typeof TextEncoder !== 'undefined') return new TextEncoder().encode(String(text));
  return Uint8Array.from(Buffer.from(String(text), 'utf8'));
}

function dosTime(date) {
  const d = date || new Date();
  const time = ((d.getHours() & 0x1f) << 11) | ((d.getMinutes() & 0x3f) << 5) | ((d.getSeconds() / 2) & 0x1f);
  const day = (((d.getFullYear() - 1980) & 0x7f) << 9) | (((d.getMonth() + 1) & 0x0f) << 5) | (d.getDate() & 0x1f);
  return { time, day };
}

/**
 * entries: [{ path, text }] 或 [{ path, bytes }]
 * 返回 Uint8Array。
 */
function buildZip(entries, options) {
  const opts = options || {};
  const stamp = dosTime(opts.now ? new Date(opts.now) : new Date());
  const files = (entries || []).map((entry) => {
    const bytes = entry.bytes || utf8(entry.text == null ? '' : entry.text);
    const nameBytes = utf8(entry.path);
    return { nameBytes, bytes, crc: crc32(bytes) };
  });

  const localParts = [];
  const centralParts = [];
  let offset = 0;

  for (const file of files) {
    const local = new Uint8Array(30 + file.nameBytes.length);
    const view = new DataView(local.buffer);
    view.setUint32(0, 0x04034b50, true);
    view.setUint16(4, 20, true);
    view.setUint16(6, 0x0800, true);
    view.setUint16(8, 0, true);
    view.setUint16(10, stamp.time, true);
    view.setUint16(12, stamp.day, true);
    view.setUint32(14, file.crc, true);
    view.setUint32(18, file.bytes.length, true);
    view.setUint32(22, file.bytes.length, true);
    view.setUint16(26, file.nameBytes.length, true);
    view.setUint16(28, 0, true);
    local.set(file.nameBytes, 30);
    localParts.push(local, file.bytes);

    const central = new Uint8Array(46 + file.nameBytes.length);
    const cview = new DataView(central.buffer);
    cview.setUint32(0, 0x02014b50, true);
    cview.setUint16(4, 20, true);
    cview.setUint16(6, 20, true);
    cview.setUint16(8, 0x0800, true);
    cview.setUint16(10, 0, true);
    cview.setUint16(12, stamp.time, true);
    cview.setUint16(14, stamp.day, true);
    cview.setUint32(16, file.crc, true);
    cview.setUint32(20, file.bytes.length, true);
    cview.setUint32(24, file.bytes.length, true);
    cview.setUint16(28, file.nameBytes.length, true);
    cview.setUint16(30, 0, true);
    cview.setUint16(32, 0, true);
    cview.setUint16(34, 0, true);
    cview.setUint16(36, 0, true);
    cview.setUint32(38, 0, true);
    cview.setUint32(42, offset, true);
    central.set(file.nameBytes, 46);
    centralParts.push(central);

    offset += local.length + file.bytes.length;
  }

  const centralSize = centralParts.reduce((sum, part) => sum + part.length, 0);
  const end = new Uint8Array(22);
  const eview = new DataView(end.buffer);
  eview.setUint32(0, 0x06054b50, true);
  eview.setUint16(4, 0, true);
  eview.setUint16(6, 0, true);
  eview.setUint16(8, files.length, true);
  eview.setUint16(10, files.length, true);
  eview.setUint32(12, centralSize, true);
  eview.setUint32(16, offset, true);
  eview.setUint16(20, 0, true);

  const total = offset + centralSize + end.length;
  const out = new Uint8Array(total);
  let at = 0;
  for (const part of localParts) {
    out.set(part, at);
    at += part.length;
  }
  for (const part of centralParts) {
    out.set(part, at);
    at += part.length;
  }
  out.set(end, at);
  return out;
}

function zipSize(entries) {
  return buildZip(entries).length;
}

module.exports = { buildZip, crc32, zipSize };