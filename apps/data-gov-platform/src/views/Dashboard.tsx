import { useEffect, useState } from 'react';
import styles from '../libs/platform.module.css';
import { FACTORS, KNOW_HEALTH, TASKS, STATE_COLOR, TState, FAIL_DICT, ADJ_STATS, CONF, REG_SUM,
  SEED_TODOS, Todo, BOARD_PROJECTS, BOARD_COST, BOARD_DEMAND, SEED_IMCARDS, ImCard } from '../libs/platform';
import { DOMAINS } from '../libs/elements';

const stateCount = (s: TState) => TASKS.filter(t => t.state === s).length;
const STATES: TState[] = ['待确认', '装配中', '排队', '执行中', '等待澄清', '重试中', '失败待接管', '已完成待审定', '已交付'];
const g = TASKS.reduce((a, t) => a + t.green, 0), y = TASKS.reduce((a, t) => a + t.yellow, 0), r = TASKS.reduce((a, t) => a + t.red, 0);
const tot = Math.max(1, g + y + r);

export default function Dashboard({ workspaceId }: { workspaceId?: string }) {
  const KEY = `dgp-dash-${workspaceId || 'default'}`;
  const [todos, setTodos] = useState<Todo[]>(SEED_TODOS);
  const [todoFilter, setTodoFilter] = useState<'全部' | '派单' | '订阅'>('全部');
  const [subs, setSubs] = useState<string[]>(['财务', '跨域']);
  const [board, setBoard] = useState<'项目' | '成本' | '需求分析'>('项目');
  const [cards, setCards] = useState<ImCard[]>(SEED_IMCARDS);
  const [decided, setDecided] = useState<{ id: string; pick: string }[]>([]);
  const [customIn, setCustomIn] = useState<Record<string, string>>({}); // v2.3：input型决策卡（改参放行）
  useEffect(() => {
    try {
      const raw = localStorage.getItem(KEY);
      if (raw) { const d = JSON.parse(raw); setTodos(d.todos || SEED_TODOS); setSubs(d.subs || ['财务', '跨域']); setDecided(d.decided || []); }
    } catch { /* */ }
  }, [KEY]);
  const persist = (t = todos, s = subs, dc = decided) => {
    setTodos(t); setSubs(s); setDecided(dc);
    try { localStorage.setItem(KEY, JSON.stringify({ todos: t, subs: s, decided: dc })); } catch { /* */ }
  };
  const toggleTodo = (id: string) => persist(todos.map(t => (t.id === id ? { ...t, done: !t.done } : t)));
  const toggleSub = (d: string) => {
    const s2 = subs.includes(d) ? subs.filter(x => x !== d) : [...subs, d];
    const t2 = s2.includes(d) ? [...todos, { id: 'sub-' + d + '-' + Date.now() % 10000, type: '订阅' as const, title: `[${d}域] 新批次动态订阅`, meta: '订阅源：' + d + '域', due: '实时', done: false }] : todos.filter(t => !(t.type === '订阅' && t.meta.includes(d)));
    persist(t2, s2);
  };
  const decide = (id: string, pick: string) => persist(todos, subs, [...decided.filter(x => x.id !== id), { id, pick }]);
  const dropCard = (id: string) => setCards(cs => cs.filter(c => c.id !== id));
  const shown = todos.filter(t => todoFilter === '全部' || t.type === todoFilter);
  const undone = todos.filter(t => !t.done).length;

  return (
    <div className={`${styles.dashGrid} ${styles.scroll}`}>
      {/* 区1 体系健康+知识健康（保留） */}
      <div className={styles.card} style={{ gridColumn: 'span 12' }}>
        <div className={styles.cardTitle}>体系健康 · 1×M×N²×K×C 诚实公式
          <span className={styles.dim}>乘法最残酷的性质：1000×0=0 —— 知识K与比较器C都能让全式归零（12E）</span>
        </div>
        <div className={styles.factors}>
          {FACTORS.map(f => (
            <div key={f.f} className={`${styles.factor} ${f.light !== 'green' ? styles.redf : ''}`}>
              <div className={styles.f}>{f.f}</div>
              <div style={{ fontWeight: 600 }}>{f.name} · {f.value}</div>
              <div className={styles.dim}>{f.metric}</div>
              {f.note ? <div className={styles.dim} style={{ color: '#fde047' }}>⚠ {f.note}</div> : null}
              <div className={styles.dim}>清零条件：{f.zero}</div>
            </div>
          ))}
          {KNOW_HEALTH.map(h => (
            <div key={h.id} className={styles.health}>
              <div className={styles.v}>{h.value}</div>
              <div style={{ fontWeight: 600, fontSize: 11 }}>{h.id} <span className={styles.dim}>警戒{h.line}</span></div>
            </div>
          ))}
        </div>
      </div>

      {/* 区2 统一待办 */}
      <div className={styles.card} style={{ gridColumn: 'span 5', display: 'flex', flexDirection: 'column', minHeight: 0 }}>
        <div className={styles.cardTitle}>📥 统一待办 <span className={styles.dim}>待办 {undone} 项</span></div>
        <div className={styles.tabs} style={{ margin: '0 0 8px' }}>
          {(['全部', '派单', '订阅'] as const).map(f => (
            <button key={f} className={`${styles.tab} ${todoFilter === f ? styles.tabActive : ''}`} onClick={() => setTodoFilter(f)}>{f}{f !== '全部' ? `·${todos.filter(t => t.type === f && !t.done).length}` : ''}</button>
          ))}
        </div>
        <div className={styles.scroll} style={{ overflowY: 'auto', flex: 1, maxHeight: 260 }}>
          {shown.map(t => (
            <div key={t.id} className={styles.todoItem} style={{ opacity: t.done ? 0.45 : 1 }}>
              <input type="checkbox" checked={t.done} onChange={() => toggleTodo(t.id)} style={{ accentColor: '#34d399', cursor: 'pointer' }} />
              <div style={{ flex: 1, minWidth: 0 }}>
                <div style={{ textDecoration: t.done ? 'line-through' : 'none', fontSize: 12 }}>{t.title}</div>
                <div className={styles.dim} style={{ fontSize: 10 }}>{t.meta} ｜ {t.due}</div>
              </div>
              <span className={t.type === '派单' ? styles.tag : `${styles.tag} ${styles.tagY}`}>{t.type}</span>
            </div>
          ))}
        </div>
        <div style={{ borderTop: '1px dashed rgba(255,255,255,.07)', paddingTop: 8, marginTop: 6 }}>
          <div className={styles.dim} style={{ marginBottom: 5, fontSize: 10.5 }}>个人订阅（勾选域 → 自动生成该域新批次待办）</div>
          <div className={styles.row} style={{ gap: 5 }}>
            {DOMAINS.map(d => (
              <button key={d} className={`${styles.qbtn} ${subs.includes(d) ? styles.qbtnOn : ''}`} onClick={() => toggleSub(d)}>
                {subs.includes(d) ? '✓ ' : ''}{d}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* 区3 IM互动卡片 */}
      <div className={styles.card} style={{ gridColumn: 'span 7', display: 'flex', flexDirection: 'column', minHeight: 0 }}>
        <div className={styles.cardTitle}>💬 IM 互动卡片 <span className={styles.dim}>决策/风险/超支 —— 点选即回执</span></div>
        <div className={styles.scroll} style={{ overflowY: 'auto', flex: 1, maxHeight: 300 }}>
          {cards.length ? cards.map(c => {
            const d = decided.find(x => x.id === c.id);
            return (
              <div key={c.id} className={styles.imCard} data-level={c.level}>
                <div style={{ display: 'flex', gap: 7, alignItems: 'baseline' }}>
                  <span className={styles.stateBadge} style={{ background: c.level === 'danger' ? '#ff5d5d' : c.level === 'warn' ? '#fde047' : '#38bdf8' }}>{c.kind}</span>
                  <b style={{ fontSize: 12.5 }}>{c.title}</b>
                </div>
                <div className={styles.dim} style={{ margin: '5px 0', fontSize: 11.5, lineHeight: 1.6 }}>{c.body}</div>
                {c.advice ? <div style={{ fontSize: 11, color: '#7ef0b0', marginBottom: 4 }}>建议：{c.advice}{c.kind === '决策卡' ? '（R-D1 回一个字母即可）' : ''}</div> : null}
                <div className={styles.row} style={{ gap: 5 }}>
                  {d ? <span className={styles.tag} style={{ borderColor: 'rgba(52,211,153,.4)' }}>✅ 已回执：{d.pick} → 沉淀规则 +1（R-D2）</span>
                    : c.input ? (
                      <span style={{ display: 'flex', gap: 5, alignItems: 'center' }}>
                        <input className={styles.inp} style={{ width: 150, padding: '4px 8px' }} placeholder={c.input.placeholder}
                          value={customIn[c.id] || ''} onChange={e => setCustomIn({ ...customIn, [c.id]: e.target.value })}
                          onKeyDown={e => { if (e.key === 'Enter' && customIn[c.id]) decide(c.id, customIn[c.id]); }} />
                        <button className={styles.qbtn} disabled={!customIn[c.id]} onClick={() => decide(c.id, customIn[c.id])}>改参送出</button>
                        <span className={styles.dim} style={{ fontSize: 10 }}>人可改AI入参后放行（interrupt 覆盖）</span>
                      </span>
                    )
                    : (c.options || []).map(o => (
                      <button key={o} className={styles.qbtn} onClick={() => (c.kind === '决策卡' ? decide(c.id, o) : (o === '忽略' ? dropCard(c.id) : decide(c.id, o)))}>{o}</button>
                    ))}
                  {d && c.kind === '决策卡' ? <span className={styles.dim} style={{ fontSize: 10, alignSelf: 'center' }}>拍板已落规则 · 同类问题下次机器直判（R-A1~A5）</span> : null}
                </div>
              </div>
            );
          }) : <div className={styles.dim} style={{ padding: 20, textAlign: 'center' }}>✅ 卡片全部处理完毕</div>}
        </div>
      </div>

      {/* 区4 数据看板（三页签通栏） */}
      <div className={styles.card} style={{ gridColumn: 'span 12' }}>
        <div className={styles.cardTitle}>📈 数据看板
          <div className={styles.tabs} style={{ margin: 0 }}>
            {(['项目', '成本', '需求分析'] as const).map(b => (
              <button key={b} className={`${styles.tab} ${board === b ? styles.tabActive : ''}`} onClick={() => setBoard(b)}>{b}</button>
            ))}
          </div>
        </div>
        {board === '项目' ? (
          <table className={styles.kTable}>
            <thead><tr><th>批次</th><th>域</th><th>表数</th><th>状态</th><th style={{ width: '30%' }}>进度</th><th>死线</th></tr></thead>
            <tbody>
              {BOARD_PROJECTS.map(p => (
                <tr key={p.batch}>
                  <td><b style={{ color: '#86e6b8' }}>{p.batch}</b></td><td>{p.domain}</td>
                  <td>{p.tables}</td>
                  <td><span className={styles.stateBadge} style={{ background: p.state === '已交付' ? '#37e05a' : p.state === '待审定' ? '#b48cff' : '#38bdf8' }}>{p.state}</span></td>
                  <td><div className={styles.progressOuter} style={{ margin: 0 }}><div className={styles.progressInner} style={{ width: `${p.progress}%` }} /></div></td>
                  <td className={styles.dim}>{p.deadline}</td>
                </tr>
              ))}
            </tbody>
          </table>
        ) : null}
        {board === '成本' ? (
          <div>
            <div className={styles.row} style={{ marginBottom: 10 }}>
              <div className={styles.health} style={{ minWidth: 200 }}>
                <div className={styles.v}>{BOARD_COST.usedPct}%</div>
                <div className={styles.dim}>Token 日预算 {BOARD_COST.budgetDaily} 已耗</div>
                <div className={styles.progressOuter} style={{ marginTop: 6 }}><div className={styles.progressInner} style={{ width: `${BOARD_COST.usedPct}%`, background: BOARD_COST.usedPct > 80 ? '#fde047' : undefined }} /></div>
                <div className={styles.dim} style={{ marginTop: 4, fontSize: 10 }}>80% 触发自动停 P3 转夜间</div>
              </div>
              <div className={styles.health} style={{ minWidth: 170 }}>
                <div className={styles.v}>¥0</div>
                <div className={styles.dim}>单表成本（私有部署 11-11 起）</div>
                <div className={styles.dim} style={{ marginTop: 4, fontSize: 10 }}>原 {BOARD_COST.perTable.split('→')[0]} · {BOARD_COST.audit}</div>
              </div>
              <div style={{ flex: 2, minWidth: 240 }}>
                {BOARD_COST.tiers.map(t => (
                  <div key={t.name} style={{ marginBottom: 7 }}>
                    <div style={{ fontSize: 11.5, display: 'flex', justifyContent: 'space-between' }}><span>{t.name} <span className={styles.dim}>{t.seats}</span></span><b style={{ color: '#86e6b8' }}>{t.share}%</b></div>
                    <div className={styles.progressOuter} style={{ marginTop: 3 }}><div className={styles.progressInner} style={{ width: `${t.share}%` }} /></div>
                  </div>
                ))}
                <div className={styles.dim} style={{ fontSize: 10 }}>排产：{BOARD_COST.trend}</div>
              </div>
            </div>
          </div>
        ) : null}
        {board === '需求分析' ? (
          <div>
            <div className={styles.row} style={{ marginBottom: 10 }}>
              {BOARD_DEMAND.domains.map(d => (
                <div key={d.d} className={styles.health} style={{ minWidth: 130 }}>
                  <div className={styles.v}>{d.n}</div>
                  <div className={styles.dim}>{d.d}域 · 累计挂载表</div>
                </div>
              ))}
            </div>
            <div className={styles.dim}>趋势：{BOARD_DEMAND.trend}</div>
            <div style={{ marginTop: 6, fontSize: 12 }}>{BOARD_DEMAND.gap}</div>
          </div>
        ) : null}
      </div>

      {/* 区5 任务队列+三色+裁定（保留） */}
      <div className={styles.card} style={{ gridColumn: 'span 7' }}>
        <div className={styles.cardTitle}>任务队列看板 · 13态收敛9态<span className={styles.dim}>已完成≠已交付，交付必经人确认担责（12A）</span></div>
        <div className={styles.board}>
          {STATES.map(s => (
            <div key={s} className={styles.stateCell}>
              <div className={styles.n} style={{ color: STATE_COLOR[s] }}>{stateCount(s)}</div>
              <div className={styles.s}>{s}</div>
            </div>
          ))}
        </div>
      </div>
      <div className={styles.card} style={{ gridColumn: 'span 5' }}>
        <div className={styles.cardTitle}>置信度三段分流<span className={styles.dim}>人只收三类卡（12B）</span></div>
        <div className={styles.triBar}>
          <div style={{ width: `${g / tot * 100}%`, background: '#37e05a' }}>{g}</div>
          <div style={{ width: `${y / tot * 100}%`, background: '#ffc94d' }}>{y}</div>
          <div style={{ width: `${r / tot * 100}%`, background: '#ff5d5d' }}>{r}</div>
        </div>
        <div className={styles.triLegend}>
          {CONF.bands.map(b => <span key={b.id}><span className={styles.dotC} style={{ background: b.color }} />{b.range}</span>)}
        </div>
        <div className={styles.cardTitle} style={{ marginTop: 10 }}>裁定与沉淀 · 失败字典</div>
        <div className={styles.kv} style={{ fontSize: 11 }}>
          <div>吞吐 {ADJ_STATS.hourly} ｜ 沉淀 {ADJ_STATS.precipitated} 条 ｜ 直判率 {ADJ_STATS.machineRate}</div>
          {FAIL_DICT.map(f => <div key={f.id} className={styles.fmRow}><span>{f.id} {f.name}</span><span className={styles.dim}>×{f.count} ｜ {f.guard}</span></div>)}
        </div>
      </div>
    </div>
  );
}
