import { useState } from 'react';
import styles from '../libs/platform.module.css';
import { TASKS, CLI_LOGS, STATE_COLOR, PTask } from '../libs/platform';
import { WF_MAP, SEAT_MAP, KNOW_MAP } from '../libs/elements';

function StopReport({ t }: { t: PTask }) {
  return (
    <div className={styles.stopReport}>
      <div style={{ color: '#ff5d5d', fontWeight: 700, marginBottom: 4 }}>⏹ 停止报告（三节 · L2停滞熔断）</div>
      <div><b>① 仍失败项</b>：{t.note || '—'}</div>
      <div><b>② 已尝试修复</b>：RETRY-3 内自愈两轮（补中文名/词根回填），均复红</div>
      <div><b>③ 阻塞点判断</b>：上游源文件缺中文名列，超出执行席权限 → 转人工接管（结构化交接）</div>
      <div className={styles.dim} style={{ marginTop: 4 }}>三红线：不在无checker输出时报成功 · 不弱化检查求绿灯 · 不改checker白名单</div>
    </div>
  );
}

export default function TaskCenter() {
  const [sel, setSel] = useState<string>(TASKS[0].id);
  const t = TASKS.find(x => x.id === sel) || TASKS[0];
  const logs = CLI_LOGS[t.id] || [];
  return (
    <div className={styles.tcWrap} style={{ height: '100%' }}>
      <div className={`${styles.scroll}`} style={{ overflowY: 'auto', paddingRight: 4 }}>
        {TASKS.map(x => (
          <div key={x.id} className={`${styles.taskItem} ${x.id === sel ? styles.taskItemActive : ''}`} onClick={() => setSel(x.id)}>
            <div style={{ display: 'flex', justifyContent: 'space-between', gap: 6 }}>
              <span style={{ fontWeight: 600 }}>{x.name}</span>
              <span className={styles.stateBadge} style={{ background: STATE_COLOR[x.state] }}>{x.state}</span>
            </div>
            <div className={styles.dim}>{x.id} · {x.domain} · {x.tables}表 · trace {x.trace}</div>
            <div className={styles.progressOuter}><div className={styles.progressInner} style={{ width: `${x.progress}%` }} /></div>
            <div className={styles.dim} style={{ marginTop: 3 }}>🟢{x.green} 🟡{x.yellow} 🔴{x.red} ｜ 死线 {x.deadline}</div>
          </div>
        ))}
      </div>
      <div className={styles.scroll} style={{ overflowY: 'auto' }}>
        <div className={styles.card} style={{ marginBottom: 10 }}>
          <div className={styles.cardTitle}>{t.name}
            <span className={styles.dim}>{t.id} · trace_id {t.trace}（任务→调用→审计三级跳转键）</span>
          </div>
          <div className={styles.row}>
            <span className={styles.tag}>{t.domain}域</span><span className={styles.tag}>{t.tables}表</span>
            <span className={styles.stateBadge} style={{ background: STATE_COLOR[t.state] }}>{t.state}</span>
            <span className={styles.tagC + ' ' + styles.tag}>进度 {t.progress}%</span>
            <span className={styles.dim}>死线 {t.deadline}</span>
          </div>
          {t.note ? <div className={styles.dim} style={{ marginTop: 6 }}>⚠ {t.note}</div> : null}
        </div>

        <div className={styles.card} style={{ marginBottom: 10 }}>
          <div className={styles.cardTitle}>四列装配 · 步骤×专家×技能×知识挂载（12A）</div>
          <table className={styles.assemblyTbl}>
            <thead><tr><th>步骤</th><th>专家(主责席)</th><th>技能</th><th>知识挂载</th><th>产出</th></tr></thead>
            <tbody>
              {t.stations.map(s => {
                const w = WF_MAP[s]; const b = w ? { seats: w.seats, skills: w.skills, knowledge: w.knowledge } : null;
                return b ? (
                  <tr key={s}>
                    <td>{s} {w.name}</td>
                    <td>{b.seats.map(x => SEAT_MAP[x]?.name || x).join('，')}</td>
                    <td>{b.skills.join(',') || '—'}</td>
                    <td>{b.knowledge.map(k => `${k.id}@${k.version}`).join(';') || '—'}</td>
                    <td>{w.outputs}</td>
                  </tr>
                ) : null;
              })}
            </tbody>
          </table>
        </div>

        <div className={styles.card} style={{ marginBottom: 10 }}>
          <div className={styles.cardTitle}>CLI 契约五段式 · 调用流水/审计线<span className={styles.dim}>code / data / meta.trace_id / auth_subject / cli_version</span></div>
          {logs.length ? logs.map((l, i) => (
            <div key={i} className={styles.cliRow}>
              <span className={l.code === 0 ? styles.code0 : l.code === 2 ? styles.code2 : styles.code1}>[{l.time}] exit={l.code}</span>{' '}
              {l.cmd} — <span style={{ color: '#9fd8ab' }}>{l.msg}</span>
              <div className={styles.dim}>data: {l.data}</div>
              <div className={styles.dim}>meta: trace_id={l.trace} · {l.dur}ms · {l.ver} · {l.who}</div>
            </div>
          )) : <div className={styles.dim}>该任务尚无调用流水</div>}
        </div>

        {t.state === '失败待接管' ? <StopReport t={t} /> : null}
      </div>
    </div>
  );
}
