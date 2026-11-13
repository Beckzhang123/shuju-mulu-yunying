// 助理中心 v2.1 —— 对标 Multica 智能体创建：自由创建/编辑/删除
import { useEffect, useState } from 'react';
import styles from '../libs/platform.module.css';
import { ASSISTANT_CATS, CustomAgent } from '../libs/platform';
import { SEATS, SKILLS, KNOWS, MODELS, SEAT_MAP, SKILL_MAP } from '../libs/elements';

const STARTER_HINT = '职责边界：…\n先检查：…\n允许改：…\n结果提交方式：…\n何时需确认：…';
const blank = (): CustomAgent => ({ id: '', name: '', desc: '', cat: '分工助理', model: 'Qwen3.6-35B-A3B', skills: [], knowledge: [], instructions: STARTER_HINT, starters: [], access: '仅自己', concurrency: 6, custom: true });

export default function AssistantCenter({ workspaceId }: { workspaceId?: string }) {
  const KEY = `dgp-agents-${workspaceId || 'default'}`;
  const [customs, setCustoms] = useState<CustomAgent[]>([]);
  const [overrides, setOverrides] = useState<Record<string, Partial<CustomAgent>>>({});
  const [cat, setCat] = useState(ASSISTANT_CATS[1].id);
  const [edit, setEdit] = useState<CustomAgent | null>(null);
  useEffect(() => {
    try { const d = JSON.parse(localStorage.getItem(KEY) || '{}'); setCustoms(d.customs || []); setOverrides(d.overrides || {}); } catch { /* */ }
  }, [KEY]);
  const persist = (c = customs, o = overrides) => {
    setCustoms(c); setOverrides(o);
    try { localStorage.setItem(KEY, JSON.stringify({ customs: c, overrides: o })); } catch { /* */ }
  };
  const save = () => {
    if (!edit) return;
    if (!edit.name.trim()) { alert('名称必填（工作区内唯一）'); return; }
    if (edit.id) {
      const isCustom = customs.some(x => x.id === edit.id);
      if (isCustom) persist(customs.map(x => (x.id === edit.id ? edit : x)), overrides);
      else { const { id, custom, ...fields } = edit; persist(customs, { ...overrides, [id]: fields }); }
    } else {
      persist([{ ...edit, id: 'ag-' + Date.now().toString(36) }, ...customs], overrides);
    }
    setEdit(null);
  };
  const remove = (id: string) => persist(customs.filter(x => x.id !== id), overrides);
  const resetOverride = (id: string) => { const o = { ...overrides }; delete o[id]; persist(customs, o); };

  const c = ASSISTANT_CATS.find(x => x.id === cat) || ASSISTANT_CATS[1];
  const catName = (id: string) => (ASSISTANT_CATS.find(x => x.id === id)?.name) || '';
  const seatInCat = (sid: string) => {
    const which = ASSISTANT_CATS.find(x => x.seats.includes(sid));
    return which ? which.id : '';
  };
  const customAgents = customs.filter(a => a.cat === c.name);
  const overrideAgents = c.seats.filter(sid => overrides[sid]);
  const plainSeats = c.seats.filter(sid => !overrides[sid]);

  const AgCard = ({ id, ag, ov }: { id?: string; ag?: CustomAgent; ov?: boolean }) => {
    const name = ag ? ag.name : SEAT_MAP[id!]?.name || id!;
    const desc = ag ? ag.desc : (overrides[id!]?.desc ?? SEAT_MAP[id!]?.name);
    const model = ag ? ag.model : (overrides[id!]?.model ?? SEAT_MAP[id!]?.model);
    const sk = ag ? ag.skills : (overrides[id!]?.skills ?? (SEAT_MAP[id!]?.skills || []));
    const instr = ag ? ag.instructions : overrides[id!]?.instructions;
    const acc = ag ? ag.access : overrides[id!]?.access;
    const conc = ag ? ag.concurrency : overrides[id!]?.concurrency;
    const starters = ag ? ag.starters : overrides[id!]?.starters || [];
    return (
      <div className={styles.seatCard} style={{ paddingTop: 14 }}>
        <div className={styles.editBtn}>
          <button className={styles.xbtn} title="编辑" onClick={() => setEdit(ag ? ag : { ...blank(), id: id!, name, cat: catName(seatInCat(id!)) || '分工助理', desc: '', model: SEAT_MAP[id!]?.model || 'Qwen3.6-35B-A3B', skills: [...(SEAT_MAP[id!]?.skills || [])], knowledge: [], instructions: STARTER_HINT, starters: [], access: '仅自己', concurrency: 6, custom: true })}>✎</button>
          {ag ? <button className={styles.xbtn} title="删除" onClick={() => remove(ag.id)}>🗑</button> : null}
          {ov ? <button className={styles.xbtn} title="恢复默认" onClick={() => resetOverride(id!)}>⟲</button> : null}
        </div>
        <h4>{name}
          {ag ? <span className={styles.customBadge}>自建</span> : null}
          {ov ? <span className={styles.overrideBadge}>已改</span> : null}
        </h4>
        {desc ? <div className={styles.dim} style={{ marginBottom: 5 }}>{desc}</div> : null}
        <div className={styles.kv}>
          <div><b>模型</b>：{model} ｜ <b>并发</b>：{conc ?? '默认6'} ｜ <b>Access</b>：{acc || '仅自己'}</div>
          <div><b>技能装备</b>：{sk.length ? sk.map(x => SKILL_MAP[x]?.name || x).join('、') : '（纪律内化于指令）'}</div>
          {starters.length ? <div><b>开场建议</b>：{starters.map(s => s.label).join(' / ')}</div> : null}
        </div>
        {instr ? (
          <details style={{ marginTop: 6 }}>
            <summary className={styles.dim} style={{ cursor: 'pointer', fontSize: 11 }}>指令（每次执行提供）</summary>
            <div style={{ whiteSpace: 'pre-wrap', fontSize: 11, color: '#334155', background: '#f8fafc', borderRadius: 8, padding: 8, marginTop: 5 }}>{instr}</div>
          </details>
        ) : null}
      </div>
    );
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%', gap: 10 }}>
      <div className={styles.card} style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
        <div className={styles.tabs} style={{ margin: 0 }}>
          {ASSISTANT_CATS.map(x => (
            <button key={x.id} className={`${styles.tab} ${cat === x.id ? styles.tabActive : ''}`} onClick={() => setCat(x.id)}>
              {x.name} · {x.seats.length + customs.filter(a => a.cat === x.name).length}
            </button>
          ))}
        </div>
        <span style={{ flex: 1 }} />
        <button className={`${styles.miniBtn} ${styles.miniPrimary}`} onClick={() => setEdit({ ...blank(), cat: c.name })}>＋ 创建助理</button>
      </div>
      <div className={styles.scroll} style={{ overflowY: 'auto', flex: 1 }}>
        {c.id === 'biz' && !customAgents.length && !overrideAgents.length ? (
          <div className={styles.card} style={{ textAlign: 'center', padding: 32 }}>
            <div style={{ fontSize: 26, marginBottom: 6 }}>🗄️</div>
            <div style={{ color: '#047857', fontWeight: 700 }}>业务助理 · 暂无席位</div>
            <div className={styles.dim} style={{ marginTop: 4 }}>点右上「＋ 创建助理」即可自由创建（对标 Multica 智能体创建）</div>
          </div>
        ) : (
          <div className={styles.grid} style={{ gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))', marginBottom: 12 }}>
            {customAgents.map(a => <AgCard key={a.id} ag={a} />)}
            {overrideAgents.map(id => <AgCard key={id} id={id} ov />)}
            {plainSeats.map(id => <AgCard key={id} id={id} />)}
          </div>
        )}
      </div>

      {edit ? (
        <div className={styles.modalMask} onClick={e => { if (e.target === e.currentTarget) setEdit(null); }}>
          <div className={styles.modal}>
            <div className={styles.modalHead}>{edit.id ? '编辑助理' : '创建助理'}<button className={styles.xbtn} onClick={() => setEdit(null)}>✕</button></div>
            <div className={styles.modalBody}>
              <div className={styles.formRow}><div className={styles.formLabel}>名称 *</div>
                <input className={styles.formInp} value={edit.name} placeholder="工作区内唯一" onChange={e => setEdit({ ...edit, name: e.target.value })} /></div>
              <div className={styles.formRow}><div className={styles.formLabel}>描述</div>
                <input className={styles.formInp} value={edit.desc} placeholder="给团队看的简介（不进入提示词）" onChange={e => setEdit({ ...edit, desc: e.target.value })} /></div>
              <div className={styles.formRow}><div className={styles.formLabel}>分类</div>
                <div className={styles.chipSel}>{ASSISTANT_CATS.map(x => (
                  <span key={x.id} className={`${styles.chipOpt} ${edit.cat === x.name ? styles.chipOptOn : ''}`} onClick={() => setEdit({ ...edit, cat: x.name })}>{x.name}</span>
                ))}</div></div>
              <div className={styles.formRow}><div className={styles.formLabel}>模型</div>
                <select className={styles.formSel} value={edit.model} onChange={e => setEdit({ ...edit, model: e.target.value })}>
                  {MODELS.map(m => <option key={m.id} value={m.id}>{m.id}（{m.tier}档·{m.use}）</option>)}
                </select></div>
              <div className={styles.formRow}><div className={styles.formLabel}>Skill 多选</div>
                <div className={styles.chipSel}>{SKILLS.map(s => (
                  <span key={s.id} className={`${styles.chipOpt} ${edit.skills.includes(s.id) ? styles.chipOptOn : ''}`}
                    onClick={() => setEdit({ ...edit, skills: edit.skills.includes(s.id) ? edit.skills.filter(x => x !== s.id) : [...edit.skills, s.id] })}>{s.name}</span>
                ))}</div></div>
              <div className={styles.formRow}><div className={styles.formLabel}>绑定知识</div>
                <div className={styles.chipSel}>{KNOWS.map(k => (
                  <span key={k.id} className={`${styles.chipOpt} ${edit.knowledge.includes(k.id) ? styles.chipOptOn : ''}`}
                    onClick={() => setEdit({ ...edit, knowledge: edit.knowledge.includes(k.id) ? edit.knowledge.filter(x => x !== k.id) : [...edit.knowledge, k.id] })}>{k.id} {k.name}</span>
                ))}</div></div>
              <div className={styles.formRow}><div className={styles.formLabel}>指令</div>
                <textarea className={styles.formTa} value={edit.instructions} placeholder={STARTER_HINT} onChange={e => setEdit({ ...edit, instructions: e.target.value })} /></div>
              <div className={styles.formRow}><div className={styles.formLabel}>开场建议</div>
                <div style={{ display: 'flex', flexDirection: 'column', gap: 5 }}>
                  {[0, 1, 2].map(i => (
                    <div key={i} style={{ display: 'flex', gap: 5 }}>
                      <input className={styles.formInp} style={{ width: 120 }} placeholder={`标签${i + 1}`} value={edit.starters[i]?.label || ''}
                        onChange={e => { const s = [...edit.starters]; s[i] = { label: e.target.value, prompt: s[i]?.prompt || '' }; setEdit({ ...edit, starters: s.filter(x => x && x.label !== undefined) }); }} />
                      <input className={styles.formInp} placeholder="填入输入框的提示词" value={edit.starters[i]?.prompt || ''}
                        onChange={e => { const s = [...edit.starters]; s[i] = { label: s[i]?.label || '', prompt: e.target.value }; setEdit({ ...edit, starters: s.filter(x => x && x.label !== undefined) }); }} />
                    </div>
                  ))}
                  <div className={styles.dim} style={{ fontSize: 10 }}>≤3 条；选中仅填入输入框不自动执行（Multica 同款语义）</div>
                </div></div>
              <div className={styles.formRow}><div className={styles.formLabel}>Access</div>
                <div className={styles.chipSel}>{(['仅自己', '整个工作区', '指定成员'] as const).map(a => (
                  <span key={a} className={`${styles.chipOpt} ${edit.access === a ? styles.chipOptOn : ''}`} onClick={() => setEdit({ ...edit, access: a })}>{a}</span>
                ))}</div></div>
              <div className={styles.formRow}><div className={styles.formLabel}>并发上限</div>
                <input className={styles.formInp} style={{ width: 110 }} type="number" min={1} value={edit.concurrency} onChange={e => setEdit({ ...edit, concurrency: Number(e.target.value) || 6 })} /></div>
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
