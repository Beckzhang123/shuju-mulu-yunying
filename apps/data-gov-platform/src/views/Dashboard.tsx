import styles from '../libs/platform.module.css';
import { FACTORS, KNOW_HEALTH, TASKS, STATE_COLOR, TState, FAIL_DICT, ADJ_STATS, CONF, REG_SUM } from '../libs/platform';

const stateCount = (s: TState) => TASKS.filter(t => t.state === s).length;
const STATES: TState[] = ['待确认', '装配中', '排队', '执行中', '等待澄清', '重试中', '失败待接管', '已完成待审定', '已交付'];
const g = TASKS.reduce((a, t) => a + t.green, 0), y = TASKS.reduce((a, t) => a + t.yellow, 0), r = TASKS.reduce((a, t) => a + t.red, 0);
const tot = Math.max(1, g + y + r);

export default function Dashboard() {
  return (
    <div className={`${styles.dashGrid} ${styles.scroll}`}>
      <div className={styles.card} style={{ gridColumn: 'span 12' }}>
        <div className={styles.cardTitle}>体系健康 · 1×M×N²×K×C 诚实公式
          <span className={styles.dim}>乘法最残酷的性质：1000×0=0 —— 知识K与比较器C不在官方公式里，却都能让全式归零（12E）</span>
        </div>
        <div className={styles.factors}>
          {FACTORS.map(f => (
            <div key={f.f} className={`${styles.factor} ${f.light === 'yellow' || f.light === 'red' ? styles.redf : ''}`}>
              <div className={styles.f}>{f.f}</div>
              <div style={{ fontWeight: 600 }}>{f.name} · {f.value}</div>
              <div className={styles.dim}>{f.metric}</div>
              {f.note ? <div className={styles.dim} style={{ color: '#ffc94d' }}>⚠ {f.note}</div> : null}
              <div className={styles.dim}>清零条件：{f.zero}</div>
            </div>
          ))}
        </div>
      </div>

      <div className={styles.card} style={{ gridColumn: 'span 6' }}>
        <div className={styles.cardTitle}>知识库健康度三指标<span className={styles.dim}>治理平台先治理自己的知识（12D）</span></div>
        <div className={styles.healthRow}>
          {KNOW_HEALTH.map(h => (
            <div key={h.id} className={`${styles.health} ${h.pass ? '' : styles.bad}`}>
              <div className={styles.v}>{h.value}</div>
              <div style={{ fontWeight: 600 }}>{h.id} <span className={styles.dim}>警戒线{h.line}</span></div>
              <div className={styles.dim}>{h.note}</div>
            </div>
          ))}
        </div>
      </div>

      <div className={styles.card} style={{ gridColumn: 'span 6' }}>
        <div className={styles.cardTitle}>置信度三段分流<span className={styles.dim}>人=比较器带宽4±1路，只收三类卡（12B）</span></div>
        <div className={styles.triBar}>
          <div style={{ width: `${g / tot * 100}%`, background: '#37e05a' }}>{g}</div>
          <div style={{ width: `${y / tot * 100}%`, background: '#ffc94d' }}>{y}</div>
          <div style={{ width: `${r / tot * 100}%`, background: '#ff5d5d' }}>{r}</div>
        </div>
        <div className={styles.triLegend}>
          {CONF.bands.map(b => <span key={b.id}><span className={styles.dotC} style={{ background: b.color }} />{b.range} {b.action}</span>)}
        </div>
        <div className={styles.dim} style={{ marginTop: 6 }}>人只收：{CONF.humanOnly.join(' / ')} ｜ 阈值按域配置（metadata 0.8/0.6 · 主数据 0.95/0.75）</div>
      </div>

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
        <div className={styles.cardTitle}>裁定与沉淀<span className={styles.dim}>裁定台账→规则库→机器直判</span></div>
        <div className={styles.kv}>
          <div><b>裁决吞吐</b>：{ADJ_STATS.hourly}（16h/41裁定实测基线）</div>
          <div><b>已沉淀裁定</b>：{ADJ_STATS.precipitated} 条 → 规则库{REG_SUM.rules}条</div>
          <div><b>机器直判率</b>：{ADJ_STATS.machineRate}（9题裁定后）</div>
          <div><b>看板哨兵</b>：{ADJ_STATS.goldCard}</div>
        </div>
        <div className={styles.cardTitle} style={{ marginTop: 10 }}>失败字典 FM-x.y</div>
        {FAIL_DICT.map(f => (
          <div key={f.id} className={styles.fmRow}>
            <span>{f.id} {f.name}</span>
            <span className={styles.dim}>×{f.count} ｜ 守门：{f.guard}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
