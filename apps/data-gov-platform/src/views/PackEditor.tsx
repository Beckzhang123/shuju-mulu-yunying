// PackEditor.tsx — 🧩资源包管理（v3.0）：工序模板/五类资源/场景/红线/域 全 CRUD + 包导入导出/恢复默认
// 设计律：每次编辑即 mutateReg（重建映射+持久化），全平台（画布/流程编排/AI共创/@联想）即改即生效
import { useRef, useState } from 'react';
import styles from '../libs/platform.module.css';
import { reg, mutateReg, restorePack, exportPack, importPack } from '../libs/registry.ts';
import type { RawRegistry } from '../libs/registry.ts';

type FieldType = 'text' | 'number' | 'bool' | 'csv';
interface FieldDef { key: string; label: string; type: FieldType; w?: number }
interface SectionDef { key: keyof RawRegistry; title: string; fields: FieldDef[]; blank: () => Record<string, unknown> }

const SECTIONS: SectionDef[] = [
  {
    key: 'workflows', title: '工序模板',
    fields: [
      { key: 'id', label: 'ID', type: 'text', w: 52 }, { key: 'name', label: '名称', type: 'text', w: 96 },
      { key: 'outputs', label: '产物', type: 'text', w: 96 }, { key: 'duration_min', label: '分钟', type: 'number', w: 46 },
      { key: 'tier', label: '档', type: 'text', w: 40 },
      { key: 'dual', label: '双签', type: 'bool' }, { key: 'qaGate', label: '质检闸', type: 'bool' },
      { key: 'needAssert', label: '断言', type: 'bool' }, { key: 'wantsDomainPack', label: '域包', type: 'bool' },
      { key: 'finalManual', label: 'T5终审', type: 'bool' },
    ],
    blank: () => ({ id: '', name: '', outputs: '', duration_min: 30, tier: '中', seats: [], skills: [], knowledge: [], rules: [], tools: [] }),
  },
  {
    key: 'seats', title: '席位（智能体）',
    fields: [{ key: 'id', label: 'ID', type: 'text', w: 96 }, { key: 'name', label: '名称', type: 'text', w: 120 }, { key: 'role', label: '角色组', type: 'text', w: 70 }, { key: 'tier', label: '档', type: 'text', w: 40 }, { key: 'model', label: '模型', type: 'text', w: 120 }],
    blank: () => ({ id: '', name: '', role: '专员', tier: '中', model: '', skills: [] }),
  },
  {
    key: 'skills', title: '技能',
    fields: [{ key: 'id', label: 'ID', type: 'text', w: 110 }, { key: 'name', label: '名称', type: 'text', w: 110 }, { key: 'out', label: '产出', type: 'text', w: 110 }],
    blank: () => ({ id: '', name: '', station: [], out: '' }),
  },
  {
    key: 'knows', title: '知识',
    fields: [{ key: 'id', label: 'ID', type: 'text', w: 60 }, { key: 'name', label: '名称', type: 'text', w: 110 }, { key: 'version', label: '版本锚', type: 'text', w: 90 }],
    blank: () => ({ id: '', name: '', version: '', scale: '' }),
  },
  {
    key: 'tools', title: '工具',
    fields: [{ key: 'id', label: 'ID', type: 'text', w: 50 }, { key: 'name', label: '名称', type: 'text', w: 100 }, { key: 'use', label: '用途', type: 'text', w: 110 }],
    blank: () => ({ id: '', name: '', use: '' }),
  },
  {
    key: 'scenarios', title: '场景（名称=工序ID串）',
    fields: [{ key: 'name', label: '名称', type: 'text', w: 90 }, { key: 'ids', label: '工序IDs', type: 'csv', w: 190 }],
    blank: () => ({ name: '', ids: [] }),
  },
];

const csv = (v: unknown) => Array.isArray(v) ? v.join(',') : String(v ?? '');
const fmt = (v: unknown) => (typeof v === 'boolean' ? v : v == null ? '' : String(v));

export default function PackEditor({ open, onClose, onSaved }: { open: boolean; onClose: () => void; onSaved: () => void }) {
  const [rev, setRev] = useState(0);
  const [jsonOpen, setJsonOpen] = useState<string | null>(null);
  const [confirmRestore, setConfirmRestore] = useState(false);
  const [note, setNote] = useState('');
  const fileRef = useRef<HTMLInputElement>(null);
  if (!open) return null;
  const R = reg();
  const bump = (msg?: string) => { setRev(r => r + 1); onSaved(); if (msg) setNote(msg); };

  const setField = (sec: SectionDef, idx: number, key: string, raw: string | boolean) => {
    mutateReg(d => {
      const arr = d[sec.key] as Record<string, unknown>[];
      const item = arr[idx];
      const f = sec.fields.find(x => x.key === key)!;
      if (f.type === 'number') item[key] = Number(raw) || 0;
      else if (f.type === 'bool') item[key] = Boolean(raw);
      else if (f.type === 'csv') item[key] = String(raw).split(/[,，]/).map(x => x.trim()).filter(Boolean);
      else item[key] = String(raw);
    });
    bump();
  };
  const removeItem = (sec: SectionDef, idx: number) => { mutateReg(d => { (d[sec.key] as unknown[]).splice(idx, 1); }); bump(`已删 ${sec.title} 第${idx + 1}条`); };
  const addItem = (sec: SectionDef) => { mutateReg(d => { (d[sec.key] as unknown[]).push(sec.blank()); }); bump(`已加 ${sec.title} 空行，填完即生效`); };
  const applyJson = (sec: SectionDef, idx: number, text: string) => {
    try {
      const obj = JSON.parse(text);
      mutateReg(d => { (d[sec.key] as Record<string, unknown>[])[idx] = obj; });
      bump('JSON 已应用');
    } catch (e) { setNote(`JSON 错误: ${(e as Error).message}`); }
  };

  const download = () => {
    const blob = new Blob([exportPack()], { type: 'application/json' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob); a.download = `${R.packName || 'pack'}-registry.json`; a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 5000);
  };
  const upload = (f: File) => {
    const rd = new FileReader();
    rd.onload = () => {
      const r = importPack(String(rd.result || ''));
      setNote(r.ok ? '✅ 包已导入生效' : `❌ ${r.error}`);
      if (r.ok) bump();
      else setRev(r => r + 1);
    };
    rd.readAsText(f);
  };

  return (
    <div className={styles.modalMask} onClick={e => { if (e.target === e.currentTarget) onClose(); }}>
      : <div className={styles.modal} style={{ width: 'min(1060px, 94vw)', maxHeight: '88vh', display: 'flex', flexDirection: 'column' }}>
        <div className={styles.modalHead}>
          <span>🧩 资源包管理 <span className={styles.dim}>——工序/资源全数据化，改完全平台即改即生效（画布·流程编排·AI共创·@联想）</span></span>
          <button className={styles.xbtn} onClick={onClose}>✕</button>
        </div>
        <div className={styles.modalBody} style={{ flex: 1, minHeight: 0 }}>
          <div style={{ display: 'flex', gap: 6, alignItems: 'center', flexWrap: 'wrap', marginBottom: 8 }}>
            <input className={styles.formInp} style={{ width: 200 }} defaultValue={R.packName} placeholder="包名" onBlur={e => { const v = e.target.value.trim(); if (v && v !== R.packName) { mutateReg(d => { d.packName = v; }); bump(); } }} />
            <span className={styles.dim} style={{ fontSize: 11 }}>工序{R.workflows.length}·席{R.seats.length}·技{R.skills.length}·知{R.knows.length}·器{R.tools.length}·场景{R.scenarios.length}·红线{R.redlines.length}·域{R.domains.length}</span>
            <span style={{ marginLeft: 'auto', display: 'flex', gap: 5 }}>
              <input ref={fileRef} type="file" accept=".json" style={{ display: 'none' }} onChange={e => { const f = e.target.files?.[0]; if (f) upload(f); e.currentTarget.value = ''; }} />
              <button className={styles.miniBtn + ' ' + styles.miniGhost} onClick={download}>⇩ 导出包</button>
              <button className={styles.miniBtn + ' ' + styles.miniGhost} onClick={() => fileRef.current?.click()}>⇧ 导入包</button>
              <button className={styles.miniBtn + ' ' + (confirmRestore ? styles.miniPrimary : styles.miniGhost)}
                onClick={() => { if (!confirmRestore) { setConfirmRestore(true); setNote('再点一次确认恢复百丽默认包（当前自定义将丢失）'); return; } restorePack(); setConfirmRestore(false); bump('✅ 已恢复百丽默认包'); }}>
                {confirmRestore ? '确认恢复?' : '⟲ 恢复默认包'}</button>
            </span>
          </div>
          {note ? <div className={styles.dim} style={{ fontSize: 11, marginBottom: 6 }}>{note}</div> : null}
          {SECTIONS.map(sec => {
            const arr = R[sec.key] as Record<string, unknown>[];
            return (
              <div key={sec.key} style={{ marginBottom: 10 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 6, margin: '4px 0' }}>
                  <b style={{ fontSize: 12 }}>{sec.title}（{arr.length}）</b>
                  <button className={styles.miniBtn + ' ' + styles.miniGhost} onClick={() => addItem(sec)}>＋ 新增</button>
                </div>
                <div style={{ maxHeight: 170, overflowY: 'auto' }} className={styles.scroll}>
                  {arr.map((item, idx) => (
                    <div key={idx} style={{ display: 'flex', gap: 4, alignItems: 'center', padding: '2px 0', borderBottom: '1px dashed #e2e8f0' }}>
                      {sec.fields.map(f => f.type === 'bool' ? (
                        <label key={f.key} style={{ fontSize: 10.5, color: '#475569', whiteSpace: 'nowrap' }} title={f.label}>
                          <input type="checkbox" checked={!!item[f.key]} onChange={e => setField(sec, idx, f.key, e.target.checked)} />{f.label}
                        </label>
                      ) : (
                        <input key={f.key} className={styles.feInp} style={{ width: f.w || 90 }} title={f.label} placeholder={f.label}
                          defaultValue={f.type === 'csv' ? csv(item[f.key]) : fmt(item[f.key])}
                          onBlur={e => setField(sec, idx, f.key, e.target.value)} />
                      ))}
                      <button className={styles.xbtn} title="编辑整行JSON" onClick={() => setJsonOpen(jsonOpen === `${sec.key}-${idx}` ? null : `${sec.key}-${idx}`)}>{'{ }'}</button>
                      <button className={styles.xbtn} title="删除" onClick={() => removeItem(sec, idx)}>✕</button>
                      {jsonOpen === `${sec.key}-${idx}` ? (
                        <textarea className={styles.formTa} style={{ width: '100%' }} defaultValue={JSON.stringify(item, null, 1)} onBlur={e => applyJson(sec, idx, e.target.value)} />
                      ) : null}
                    </div>
                  ))}
                  {!arr.length ? <div className={styles.dim} style={{ fontSize: 11 }}>（空）</div> : null}
                </div>
              </div>
            );
          })}
          <div style={{ display: 'flex', gap: 4, alignItems: 'center', flexWrap: 'wrap', marginBottom: 6 }}>
            <b style={{ fontSize: 12 }}>红线（{R.redlines.length}）</b>
            {R.redlines.map((r, i) => (
              <span key={r.id} style={{ display: 'flex', gap: 3, alignItems: 'center' }}>
                <input className={styles.feInp} style={{ width: 64 }} defaultValue={r.name} onBlur={e => { mutateReg(d => { d.redlines[i].name = e.target.value; }); bump(); }} />
                <button className={styles.xbtn} onClick={() => { mutateReg(d => { d.redlines.splice(i, 1); }); bump(); }}>✕</button>
              </span>
            ))}
            <button className={styles.miniBtn + ' ' + styles.miniGhost} onClick={() => { mutateReg(d => { d.redlines.push({ id: (Math.max(0, ...d.redlines.map(x => x.id)) + 1), name: '新红线', desc: '' }); }); bump(); }}>＋</button>
          </div>
          <div style={{ display: 'flex', gap: 4, alignItems: 'center', flexWrap: 'wrap' }}>
            <b style={{ fontSize: 12 }}>域（{R.domains.length}）</b>
            {R.domains.map((d0, i) => (
              <span key={d0} style={{ display: 'flex', gap: 2, alignItems: 'center' }}>
                <span className={styles.cpChip}>{d0}</span>
                <button className={styles.xbtn} onClick={() => { mutateReg(d => { d.domains.splice(i, 1); }); bump(); }}>✕</button>
              </span>
            ))}
            <button className={styles.miniBtn + ' ' + styles.miniGhost} onClick={() => { const v = prompt('新域名'); if (v) { mutateReg(d => { d.domains.push(v); }); bump(); } }}>＋</button>
          </div>
        </div>
        <div className={styles.modalFoot}>
          <span className={styles.dim} style={{ fontSize: 11, marginRight: 'auto' }}>提示：高级字段（席位默认组/知识锚/规则/工具）用行尾 {'{ }'} JSON 编辑；导入包前先导出备份</span>
          <button className={styles.miniBtn + ' ' + styles.miniPrimary} onClick={onClose}>完成</button>
        </div>
      </div>
    </div>
  );
}
