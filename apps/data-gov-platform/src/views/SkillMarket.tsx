// 能力库 v2.1 —— 对标 Multica Skill：自由创建/编辑/配置 SKILL.md
import { useEffect, useState } from 'react';
import styles from '../libs/platform.module.css';
import { SKILL_DOMAINS, FORM_OF, CustomSkill } from '../libs/platform';
import { SKILLS, SKILL_MAP } from '../libs/elements';

const BODY_TPL = '## 适用场景\n…\n\n## 开始前检查\n…\n\n## 执行步骤\n1. …\n\n## 结果提交形式\n…\n\n## 停止并向成员确认的情况\n…';
const DESC_TPL = '【做什么】…\n【何时用我】…\n【NOT for】…（负触发：何时不要加载我）';
const blank = (): CustomSkill => ({ id: '', name: '', desc: DESC_TPL, domain: 'D0', form: 'SKILL包', body: BODY_TPL, files: [], version: '1.0.0', custom: true });

export default function SkillMarket({ workspaceId }: { workspaceId?: string }) {
  const KEY = `dgp-skills-${workspaceId || 'default'}`;
  const [customs, setCustoms] = useState<CustomSkill[]>([]);
  const [overrides, setOverrides] = useState<Record<string, Partial<CustomSkill>>>({});
  const [d, setD] = useState('D0');
  const [edit, setEdit] = useState<CustomSkill | null>(null);
  useEffect(() => {
    try { const s = JSON.parse(localStorage.getItem(KEY) || '{}'); setCustoms(s.customs || []); setOverrides(s.overrides || {}); } catch { /* */ }
  }, [KEY]);
  const persist = (c = customs, o = overrides) => {
    setCustoms(c); setOverrides(o);
    try { localStorage.setItem(KEY, JSON.stringify({ customs: c, overrides: o })); } catch { /* */ }
  };
  const save = () => {
    if (!edit) return;
    if (!edit.name.trim()) { alert('技能名必填'); return; }
    if (edit.id) {
      if (customs.some(x => x.id === edit.id)) persist(customs.map(x => (x.id === edit.id ? edit : x)), overrides);
      else { const { id, custom, ...f } = edit; persist(customs, { ...overrides, [id]: f }); }
    } else persist([{ ...edit, id: 'sk-' + Date.now().toString(36) }, ...customs], overrides);
    setEdit(null);
  };
  const remove = (id: string) => persist(customs.filter(x => x.id !== id), overrides);
  const resetOv = (id: string) => { const o = { ...overrides }; delete o[id]; persist(customs, o); };

  const dom = SKILL_DOMAINS.find(x => x.id === d) || SKILL_DOMAINS[0];
  const customsInDom = customs.filter(s => s.domain === dom.id);
  const builtinInDom = dom.skills;
  const ovOf = (id: string) => (overrides[id] ? { ...(SKILL_MAP[id] as any), ...overrides[id] } : SKILL_MAP[id]);
  const FILE_HINT = '支持文件（references/templates/scripts 路径名，回车添加）';

  const Card = ({ sk, builtin, ov }: { sk: Partial<CustomSkill> & { id: string }; builtin?: boolean; ov?: boolean }) => (
    <div className={styles.skillCard} style={{ paddingTop: 14, position: 'relative' }}>
      <div className={styles.editBtn}>
        <button className={styles.xbtn} title="编辑" onClick={() => setEdit(builtin
          ? { ...blank(), id: sk.id, name: sk.name || '', desc: ovOf(sk.id).name !== sk.name ? (sk.desc || DESC_TPL) : DESC_TPL, domain: dom.id, form: (FORM_OF[sk.id] || 'SKILL包'), body: BODY_TPL, files: [], version: '1.0.0', custom: true, ...(overrides[sk.id] || {}) }
          : (sk as CustomSkill))}>✎</button>
        {!builtin ? <button className={styles.xbtn} title="删除" onClick={() => remove(sk.id)}>🗑</button> : null}
        {ov ? <button className={styles.xbtn} title="恢复默认（对标refresh反向）" onClick={() => resetOv(sk.id)}>⟲</button> : null}
      </div>
      <h4 style={{ color: '#047857', fontSize: 13 }}>{sk.name || sk.id}
        {builtin ? <span className={styles.tag} style={{ marginLeft: 8 }}>内置·托管</span> : <span className={styles.customBadge}>自建</span>}
        {ov ? <span className={styles.overrideBadge}>已改</span> : null}
      </h4>
      <div className={styles.dim} style={{ fontSize: 10.5, marginBottom: 5 }}>{sk.id} ｜ {(sk.form || (builtin ? FORM_OF[sk.id] : 'SKILL包'))} ｜ v{sk.version || '—'}</div>
      <div className={styles.kv}><div style={{ whiteSpace: 'pre-wrap', fontSize: 11, color: '#475569' }}>{(sk.desc || '').slice(0, 160)}</div></div>
      <details style={{ marginTop: 6 }}>
        <summary className={styles.dim} style={{ cursor: 'pointer', fontSize: 11 }}>SKILL.md（智能体按描述判断何时加载）</summary>
        <div style={{ whiteSpace: 'pre-wrap', fontSize: 10.5, color: '#334155', background: '#f8fafc', borderRadius: 8, padding: 8, marginTop: 5, maxHeight: 200, overflow: 'auto' }}>{sk.body || '（未提供正文）'}</div>
      </details>
      {sk.files && sk.files.length ? <div className={styles.dim} style={{ fontSize: 10, marginTop: 5 }}>📎 {sk.files.join(' ｜ ')}</div> : null}
    </div>
  );

  return (
    <div style={{ height: '100%', display: 'flex', flexDirection: 'column', gap: 10 }}>
      <div className={styles.card}>
        <div className={styles.cardTitle}>能力库 · 分域路由入口<span className={styles.dim}>两级寻址 + 自由编辑（对标 Multica Skills）</span></div>
        <div className={styles.row}>
          {SKILL_DOMAINS.map(x => {
            const n = x.skills.length + customs.filter(s => s.domain === x.id).length;
            return (
              <div key={x.id} className={`${styles.domTile} ${x.id === d ? styles.domTileActive : ''}`} onClick={() => setD(x.id)} style={{ minWidth: 126 }}>
                <div style={{ fontWeight: 600 }}>{x.id} {x.name}</div>
                <div className={styles.dim}>{n ? `${n} 张能力卡` : x.note}</div>
              </div>
            );
          })}
        </div>
      </div>
      <div className={styles.card} style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
        <span className={styles.dim}>{dom.id} {dom.name} · {customsInDom.length + builtinInDom.length} 张</span>
        <span style={{ flex: 1 }} />
        <button className={`${styles.miniBtn} ${styles.miniPrimary}`} onClick={() => setEdit({ ...blank(), domain: dom.id })}>＋ 新建技能</button>
      </div>
      <div className={styles.scroll} style={{ overflowY: 'auto', flex: 1 }}>
        <div className={styles.grid} style={{ gridTemplateColumns: 'repeat(auto-fill, minmax(340px, 1fr))' }}>
          {customsInDom.map(s => <Card key={s.id} sk={s} />)}
          {builtinInDom.map(id => (SKILL_MAP[id] ? <Card key={id} sk={{ id, ...(overrides[id] || {}) }} builtin ov={!!overrides[id]} /> : null))}
        </div>
      </div>

      {edit ? (
        <div className={styles.modalMask} onClick={e => { if (e.target === e.currentTarget) setEdit(null); }}>
          <div className={styles.modal}>
            <div className={styles.modalHead}>{edit.id ? '编辑技能' : '新建技能'}<button className={styles.xbtn} onClick={() => setEdit(null)}>✕</button></div>
            <div className={styles.modalBody}>
              <div className={styles.formRow}><div className={styles.formLabel}>技能名 *</div>
                <input className={styles.formInp} value={edit.name} onChange={e => setEdit({ ...edit, name: e.target.value })} /></div>
              <div className={styles.formRow}><div className={styles.formLabel}>描述（加载依据）</div>
                <textarea className={styles.formTa} style={{ minHeight: 64 }} value={edit.desc} placeholder={DESC_TPL} onChange={e => setEdit({ ...edit, desc: e.target.value })} /></div>
              <div className={styles.formRow}><div className={styles.formLabel}>所属域</div>
                <select className={styles.formSel} value={edit.domain} onChange={e => setEdit({ ...edit, domain: e.target.value })}>
                  {SKILL_DOMAINS.map(x => <option key={x.id} value={x.id}>{x.id} {x.name}</option>)}
                </select></div>
              <div className={styles.formRow}><div className={styles.formLabel}>形态</div>
                <div className={styles.chipSel}>{['SKILL包', 'CLI命令', 'MCP工具', '混合'].map(f => (
                  <span key={f} className={`${styles.chipOpt} ${edit.form === f ? styles.chipOptOn : ''}`} onClick={() => setEdit({ ...edit, form: f })}>{f}</span>
                ))}</div></div>
              <div className={styles.formRow}><div className={styles.formLabel}>SKILL.md 正文</div>
                <textarea className={styles.formTa} style={{ minHeight: 200 }} value={edit.body} placeholder={BODY_TPL} onChange={e => setEdit({ ...edit, body: e.target.value })} /></div>
              <div className={styles.formRow}><div className={styles.formLabel}>支持文件</div>
                <div>
                  <input className={styles.formInp} placeholder={FILE_HINT}
                    onKeyDown={e => { if (e.key === 'Enter' && e.currentTarget.value.trim()) { setEdit({ ...edit, files: [...edit.files, e.currentTarget.value.trim()] }); e.currentTarget.value = ''; } }} />
                  <div className={styles.chipSel} style={{ marginTop: 5 }}>
                    {edit.files.map(f => <span key={f} className={styles.chipOpt} onClick={() => setEdit({ ...edit, files: edit.files.filter(x => x !== f) })}>{f} ✕</span>)}
                  </div>
                  <div className={styles.dim} style={{ fontSize: 10, marginTop: 4 }}>典型布局：references/… templates/… scripts/…（与主文件一同提供给智能体）</div>
                </div></div>
              <div className={styles.formRow}><div className={styles.formLabel}>版本</div>
                <input className={styles.formInp} style={{ width: 110 }} value={edit.version} onChange={e => setEdit({ ...edit, version: e.target.value })} /></div>
            </div>
            <div className={styles.modalFoot}>
              <button className={`${styles.miniBtn} ${styles.miniGhost}`} onClick={() => setEdit(null)}>取消</button>
              <button className={`${styles.miniBtn} ${styles.miniPrimary}`} onClick={save}>保存</button>
            </div>
          </div>
        </div>
      ) : null}
    </div>
  );
}
