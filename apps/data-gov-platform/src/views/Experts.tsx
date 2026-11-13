import { useState } from 'react';
import styles from '../libs/platform.module.css';
import { ASSISTANT_CATS } from '../libs/platform';
import { SEAT_MAP, SKILL_MAP } from '../libs/elements';

export default function AssistantCenter() {
  const [cat, setCat] = useState(ASSISTANT_CATS[1].id);
  const c = ASSISTANT_CATS.find(x => x.id === cat) || ASSISTANT_CATS[1];
  const renderSeat = (sid: string) => {
    const s = SEAT_MAP[sid]; if (!s) return null;
    return (
      <div key={sid} className={styles.seatCard}>
        <h4>{s.name} <span className={styles.dim} style={{ fontSize: 11 }}>{sid}</span></h4>
        <div className={styles.kv}>
          <div><b>角色</b>：{s.role} ｜ <b>模型档</b>：{s.tier}（{s.model}）</div>
          <div><b>技能装备</b>：{s.skills.length ? s.skills.map(x => SKILL_MAP[x]?.name || x).join('、') : '（纪律内化于指令）'}</div>
          <div><b>度量口径</b>：{s.role === '质检' ? 'FAIL逃逸率/抽检≥25%' : s.role === '指挥' ? '裁决吞吐/派发查重四元组' : '交付自证全绿率'}</div>
        </div>
        <div className={styles.boundary}>
          职责边界：{s.role === '质检' ? '只验货不生产（不适用：改产物→修复）' : s.role === '指挥' ? '只调度不亲自改产物（不适用：执行→分工助理）' : s.role === '修复' ? '只改要求改的（不适用：判定→质检）' : '按派发令执行（不适用：调度→管理助理）'}
        </div>
      </div>
    );
  };
  return (
    <div className={styles.resGrid} style={{ height: '100%' }}>
      <div className={styles.scroll} style={{ overflowY: 'auto' }}>
        {ASSISTANT_CATS.map(x => (
          <div key={x.id} className={`${styles.groupItem} ${x.id === cat ? styles.groupItemActive : ''}`} onClick={() => setCat(x.id)}>
            <div style={{ fontWeight: 600 }}>{x.name}</div>
            <div className={styles.dim}>{x.seats.length ? `${x.seats.length} 席` : '暂无席位·预留'}</div>
          </div>
        ))}
        <div className={styles.dim} style={{ padding: '8px 2px' }}>三类助理：业务（预留）· 管理（指挥组）· 分工（其余全席）</div>
      </div>
      <div className={styles.scroll} style={{ overflowY: 'auto' }}>
        <div className={styles.card} style={{ marginBottom: 8 }}>
          <div className={styles.cardTitle}>{c.name}<span className={styles.dim}>{c.note}</span></div>
        </div>
        {c.id === 'biz' ? (
          <div className={styles.card} style={{ textAlign: 'center', padding: 40 }}>
            <div style={{ fontSize: 30, marginBottom: 8 }}>🗄️</div>
            <div style={{ color: '#7ef0b0', fontWeight: 700, marginBottom: 6 }}>业务助理 · 暂无席位</div>
            <div className={styles.dim}>预留扩展位：面向业务侧诉求（需求受理/业务问答/宣贯材料）的助理席位。<br />当前体系业务侧诉求经 Mika 前台分拣后由管理助理调度分工助理承接。</div>
          </div>
        ) : c.subgroups ? (
          c.subgroups.map(sg => (
            <div key={sg.name} style={{ marginBottom: 12 }}>
              <div className={styles.dim} style={{ margin: '0 0 8px', letterSpacing: 1 }}>{sg.name} · {sg.seats.length}席</div>
              <div className={styles.grid} style={{ gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))' }}>
                {sg.seats.map(renderSeat)}
              </div>
            </div>
          ))
        ) : (
          <div className={styles.grid} style={{ gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))' }}>
            {c.seats.map(renderSeat)}
          </div>
        )}
      </div>
    </div>
  );
}
