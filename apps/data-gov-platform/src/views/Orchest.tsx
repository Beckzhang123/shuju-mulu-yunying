import { useEffect, useRef, useState } from 'react';
import styles from '../libs/platform.module.css';
import { OrchState, Sim, newState, validate, simulate, progress, cmd, QUICK, estimateWindow } from '../libs/engine';
import { SEAT_MAP, WF_MAP, WORKFLOWS, REG_COUNTS } from '../libs/elements';
import { SEAT_GROUPS, CONF } from '../libs/platform';

const LANES: { label: string; nodes: string[] }[] = [
  { label: 'L1 人', nodes: ['南山（拍板者）· 只收三类卡'] },
  { label: 'L2 总编排', nodes: ['catalog-lead · 唯一冲突裁决位 · 零业务交付物'] },
  { label: 'L3 组长', nodes: SEAT_GROUPS.map(g => `${g.lead}·${g.name.replace(/（.*）/, '')}`) },
  { label: 'L4 组员', nodes: Object.keys(SEAT_MAP) },
];

function confOf(st: OrchState, sid: string): { c: 'green' | 'yellow' | 'red'; label: string } {
  const b = st.bind[sid];
  if (!b || !b.seats.length) return { c: 'yellow', label: '未配' };
  const models = b.seats.map(x => SEAT_MAP[x]?.model).filter(Boolean);
  const dual = WF_MAP[sid]?.dual;
  if (dual && (new Set(models).size < models.length || models.length < 2)) return { c: 'red', label: '<0.6 拦截' };
  if (!b.rules.length) return { c: 'yellow', label: '0.6-0.8 复核' };
  return { c: 'green', label: '>0.8 自动' };
}

export default function Orchest() {
  const stRef = useRef<OrchState>(newState());
  const [ver, setVer] = useState(0);
  const [input, setInput] = useState('');
  const [sim, setSim] = useState<Sim | null>(null);
  const [selSkill, setSelSkill] = useState<string[]>([]);
  const bump = () => setVer(v => v + 1);
  const st = stRef.current;
  const v = validate(st);
  const pg = progress(st);
  const est = estimateWindow(st);

  const run = (text: string) => {
    const t = text.trim(); if (!t) return;
    let reply: string;
    if (t === '跑沙盘') { const s = simulate(st); setSim(s); reply = `沙盘:${s.events.length}事件 估窗${s.window.total_h}h K19带${s.baseline.low_h}~${s.baseline.high_h}h ` + (s.problems.length ? `\n${s.problems.map(p => `${p.level === 'red' ? '🔴' : '🟡'}${p.id} ${p.title}`).join('\n')}` : '无预测问题'); }
    else reply = cmd(st, t, 'platform');
    st.history = [...st.history.slice(-30), { q: t, a: reply }];
    bump();
  };

  const toggleSkill = (id: string) => {
    setSelSkill(xs => xs.includes(id) ? xs.filter(x => x !== id) : [...xs, id]);
  };

  return (
    <div className={styles.orcGrid} style={{ height: '100%' }}>
      <div className={styles.scroll} style={{ overflowY: 'auto', paddingRight: 2 }}>
        <div className={styles.card} style={{ marginBottom: 10 }}>
          <div className={styles.cardTitle}>四层裁决泳道<span className={styles.dim}>上报线仅越阈点亮（12B 比较器级联）</span></div>
          {LANES.map((l, i) => (
            <div key={i} className={styles.laneRow}>
              <div className={styles.laneLabel}>{l.label}</div>
              <div className={styles.laneBody}>
                {l.nodes.map(n => {
                  const used = i === 3 && st.stations.some(s => (st.bind[s]?.seats || []).includes(n));
                  return <div key={n} className={`${styles.laneNode} ${used ? styles.laneNodeHot : ''}`}>{n}</div>;
                })}
              </div>
            </div>
          ))}
        </div>

        <div className={styles.card} style={{ marginBottom: 10 }}>
          <div className={styles.cardTitle}>工序链 × 置信度三色<span className={styles.dim}>资源{pg.resource}% · 流程{pg.flow}% · K19估窗{est.total_h}h</span></div>
          <div className={styles.laneBody}>
            {WORKFLOWS.map(w => {
              const on = st.stations.includes(w.id);
              const cf = confOf(st, w.id);
              const color = cf.c === 'green' ? '#37e05a' : cf.c === 'yellow' ? '#ffc94d' : '#ff5d5d';
              return (
                <div key={w.id} className={`${styles.laneNode} ${on ? styles.laneNodeHot : ''}`} style={{ opacity: on ? 1 : 0.55 }}>
                  <span className={styles.confBadge} style={{ background: on ? color : '#2c3a32' }}>{w.id}</span>{' '}
                  {w.name}{on ? ` · ${(st.bind[w.id]?.seats || []).join(',') || '未配席'}` : ''}
                </div>
              );
            })}
          </div>
          <div className={styles.triLegend} style={{ marginTop: 8 }}>
            {CONF.bands.map(b => <span key={b.id}><span className={styles.dotC} style={{ background: b.color }} />{b.range} {b.action}</span>)}
          </div>
        </div>

        <div className={styles.card} style={{ marginBottom: 10 }}>
          <div className={styles.cardTitle}>编排指令台（辅助输入）<span className={styles.dim}>验证 {v.percent}%（{v.passed}/8门）</span></div>
          <div className={styles.quick} style={{ display: 'flex', flexWrap: 'wrap', gap: 5, marginBottom: 8 }}>
            {QUICK.map(q => <button key={q} className={styles.qbtn} onClick={() => run(q)}>{q}</button>)}
          </div>
          <div className={styles.inputRow}>
            <input className={styles.inp} style={{ flex: 1 }} value={input} placeholder="如: 建任务 第3.0批 300表 域 跨域 ｜ 加工序 全部 ｜ 换席位 S6=qc-auditor,Mika"
              onChange={e => setInput(e.target.value)} onKeyDown={e => { if (e.key === 'Enter') { run(input); setInput(''); } }} />
            <button className={styles.qbtn} onClick={() => { run(input); setInput(''); }}>执行</button>
          </div>
          <div style={{ maxHeight: 150, overflowY: 'auto' }} className={styles.scroll}>
            {(st.history.slice(-6)).map((m, i) => (
              <div key={i} className={styles.dim} style={{ padding: '3px 0', whiteSpace: 'pre-wrap' }}>
                <b style={{ color: '#9fd8ab' }}>▸ {m.q}</b> → {m.a.split('\n')[0]}
              </div>
            ))}
          </div>
        </div>

        {sim ? (
          <div className={styles.card}>
            <div className={styles.cardTitle}>沙盘预演<span className={styles.dim}>估窗{sim.window.total_h}h · 轮次{sim.window.rounds} · 并行{sim.window.parallel}席 · K19实测带{sim.baseline.low_h}~{sim.baseline.high_h}h</span></div>
            {sim.problems.length ? sim.problems.map(p => (
              <div key={p.id} style={{ fontSize: 12, padding: '3px 0' }}>
                {p.level === 'red' ? '🔴' : '🟡'} {p.id} {p.title} <span className={styles.dim}>←{p.ref} →{p.advice}</span>
              </div>
            )) : <div className={styles.dim}>✅ 无预测问题</div>}
          </div>
        ) : null}
      </div>

      <div className={styles.scroll} style={{ overflowY: 'auto' }}>
        <div className={styles.card} style={{ marginBottom: 10 }}>
          <div className={styles.cardTitle}>八道验证门</div>
          {v.gates.map(g => (
            <div key={g.id} style={{ fontSize: 11.5, padding: '4px 0', borderBottom: '1px dashed #1c2b23' }}>
              {g.pass ? '✅' : '❌'} <b>{g.id} {g.name}</b> <span className={styles.dim}>{g.detail}</span>
            </div>
          ))}
        </div>
        <div className={styles.card}>
          <div className={styles.cardTitle}>技能选择器<span className={styles.dim}>红线：每任务1-3个最优</span></div>
          <div className={styles.laneBody}>
            {['table-profile', 'metadata-completion', 'business-object-identification', 'l4-merge', 'catalog-mount', 'bdc-template-filling'].map(s => (
              <div key={s} className={`${styles.laneNode} ${selSkill.includes(s) ? styles.laneNodeHot : ''}`} style={{ cursor: 'pointer' }} onClick={() => toggleSkill(s)}>
                {selSkill.includes(s) ? '✓ ' : ''}{s}
              </div>
            ))}
          </div>
          {selSkill.length >= 4 ? (
            <div className={styles.selWarn}>⚠ 已选{selSkill.length}个技能：SkillsBench 实测增益从 +19pp 腰斩至 +10pp（≥4个增益约减半）——建议收敛到 1-3 个（12C 总量红线）</div>
          ) : <div className={styles.dim} style={{ marginTop: 6 }}>已选 {selSkill.length}/3 推荐 · {REG_COUNTS.skills} 技能按 11 域入口两级寻址（见技能市场）</div>}
        </div>
      </div>
    </div>
  );
}
