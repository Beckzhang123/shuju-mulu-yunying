// 能力中心：能力库(技能)/知识库/任务库/模型库 四子库
import { useState } from 'react';
import styles from '../libs/platform.module.css';
import SkillMarket from './SkillMarket';
import Knowledge from './Knowledge';
import TaskCenter from './TaskCenter';
import { MODELS, SEATS } from '../libs/elements';

const SUBS = [
  { id: 'skills', icon: '🧩', name: '能力库', sub: '11域入口·能力卡', count: 18 },
  { id: 'knowledge', icon: '📚', name: '知识库', sub: '三层·健康度', count: 12 },
  { id: 'tasks', icon: '📋', name: '任务库', sub: '13态·CLI审计线', count: 7 },
  { id: 'models', icon: '🧠', name: '模型库', sub: '网关白名单·三档', count: 9 },
];

export function ModelLibrary() {
  const tierOrder = ['重', '重旗舰', '中', '中稳健', '省', '视觉', '非对话', '裁定试点'];
  const usedBy = (mid: string) => SEATS.filter(s => s.model === mid).map(s => s.id);
  return (
    <div>
      <div className={styles.card} style={{ marginBottom: 10 }}>
        <div className={styles.cardTitle}>模型库 · 私有网关白名单 9 款<span className={styles.dim}>llm-gateway.belle.net.cn · 白名单外一律 403（硬锁）</span></div>
        <div className={styles.dim}>三档纪律：判定/质检用重档 · 工序中档 · 修复/机动省档 · 夜巡最省（R-O4）｜ 切换三铁律：下一张新派单生效/三波渐切48h/切后首批抽检25%→50%</div>
      </div>
      <div className={styles.grid} style={{ gridTemplateColumns: 'repeat(auto-fill, minmax(330px, 1fr))' }}>
        {tierOrder.flatMap(t => MODELS.filter(m => m.tier === t).map(m => {
          const users = usedBy(m.id);
          return (
            <div key={m.id} className={styles.skillCard}>
              <h4 style={{ color: '#7ef0b0', fontSize: 13 }}>{m.id}
                <span className={`${styles.tag} ${t.includes('重') ? styles.tagY : t === '省' ? styles.tagR : ''}`} style={{ marginLeft: 8 }}>{t}档</span>
              </h4>
              <div className={styles.kv}>
                <div><b>用途</b>：{m.use}</div>
                <div><b>在用席位</b>：{users.length ? users.join('、') + `（${users.length}席）` : '—（按需调用/储备）'}</div>
                <div><b>准入状态</b>：<span style={{ color: '#7ef0b0' }}>白名单内</span>{t === '重旗舰' ? ' · 未标工具调用（限纯推理席）' : t === '视觉' ? ' · 图像证据先OCR/视觉解析' : ''}</div>
              </div>
            </div>
          );
        }))}
      </div>
    </div>
  );
}

export default function CapabilityCenter({ workspaceId }: { workspaceId?: string }) {
  const [sub, setSub] = useState('skills');
  return (
    <div className={styles.resGrid} style={{ gridTemplateColumns: '190px 1fr' }}>
      <div className={styles.scroll} style={{ overflowY: 'auto' }}>
        {SUBS.map(s => (
          <div key={s.id} className={`${styles.groupItem} ${sub === s.id ? styles.groupItemActive : ''}`} onClick={() => setSub(s.id)}>
            <div style={{ fontWeight: 600, display: 'flex', alignItems: 'center', gap: 7 }}>
              <span className={styles.navIcon} style={{ width: 22, height: 22, fontSize: 11 }}>{s.icon}</span>{s.name}
            </div>
            <div className={styles.dim}>{s.sub} · {s.count}项</div>
          </div>
        ))}
        <div className={styles.dim} style={{ padding: '8px 2px' }}>能力中心：可复用资产四库<br />能力(怎么做)·知识(凭什么)·任务(做什么)·模型(用哪个脑)</div>
      </div>
      <div className={styles.scroll} style={{ overflowY: 'auto', minHeight: 0 }}>
        {sub === 'skills' ? <SkillMarket /> : null}
        {sub === 'knowledge' ? <Knowledge /> : null}
        {sub === 'tasks' ? <TaskCenter /> : null}
        {sub === 'models' ? <ModelLibrary /> : null}
      </div>
    </div>
  );
}
