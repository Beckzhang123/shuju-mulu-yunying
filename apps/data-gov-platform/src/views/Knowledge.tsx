import { useState } from 'react';
import styles from '../libs/platform.module.css';
import { KNOW_LAYERS, KNOW_HEALTH } from '../libs/platform';
import { KNOW_MAP } from '../libs/elements';

export default function Knowledge() {
  const [l, setL] = useState('L1');
  const layer = KNOW_LAYERS.find(x => x.id === l) || KNOW_LAYERS[0];
  const [sel, setSel] = useState<string | null>('K16');
  const [tab, setTab] = useState<'目录' | '引用关系' | '任务足迹'>('目录');
  const k = sel ? KNOW_MAP[sel] : null;
  return (
    <div style={{ height: '100%', display: 'flex', flexDirection: 'column', gap: 10 }}>
      <div className={styles.card}>
        <div className={styles.cardTitle}>知识库三层 · 健康度三指标<span className={styles.dim}>覆盖≈精建+聚合，私域另计；治理平台先治理自己的知识（12D）</span></div>
        <div className={styles.row} style={{ marginBottom: 8 }}>
          {KNOW_LAYERS.map(x => (
            <div key={x.id} className={`${styles.domTile} ${x.id === l ? styles.domTileActive : ''}`} onClick={() => setL(x.id)} style={{ minWidth: 180 }}>
              <div style={{ fontWeight: 600 }}>{x.name} <span className={styles.dim}>{x.knowIds.length}库</span></div>
              <div className={styles.dim}>{x.desc}</div>
            </div>
          ))}
          {KNOW_HEALTH.map(h => (
            <div key={h.id} className={styles.health} style={{ minWidth: 130 }}>
              <div className={styles.v}>{h.value}</div>
              <div className={styles.dim}>{h.id}（警戒{h.line}）</div>
            </div>
          ))}
        </div>
      </div>
      <div className={`${styles.card} ${styles.scroll}`} style={{ flex: 1, overflow: 'auto' }}>
        <table className={styles.kTable}>
          <thead><tr><th>库</th><th>层级</th><th>版本（放行版）</th><th>活性</th><th>时效率</th><th>空库</th><th>Owner</th></tr></thead>
          <tbody>
            {layer.knowIds.map(id => {
              const k = KNOW_MAP[id];
              return (
                <tr key={id} style={{ cursor: 'pointer', background: sel === id ? '#14261c' : undefined }} onClick={() => setSel(id)}>
                  <td><b style={{ color: '#9fd8ab' }}>{id}</b> {k?.name}</td>
                  <td><span className={styles.layerPill} style={{ background: layer.id === 'L1' ? '#37e05a' : layer.id === 'L2' ? '#4dd7ff' : '#b48cff', color: '#04140a' }}>{layer.id}</span></td>
                  <td>{k?.version}</td>
                  <td style={{ color: '#37e05a' }}>✓ 近90天有引用</td>
                  <td style={{ color: '#37e05a' }}>0落后</td>
                  <td style={{ color: '#37e05a' }}>—</td>
                  <td className={styles.dim}>{layer.id === 'L3' ? '客户+FDE' : '平台知识工程'}</td>
                </tr>
              );
            })}
          </tbody>
        </table>

        {k ? (
          <div style={{ marginTop: 12 }}>
            <div className={styles.tabs}>
              {(['目录', '引用关系', '任务足迹'] as const).map(t => (
                <button key={t} className={`${styles.tab} ${tab === t ? styles.tabActive : ''}`} onClick={() => setTab(t)}>{t}</button>
              ))}
              <span className={styles.dim} style={{ marginLeft: 8, alignSelf: 'center' }}>{k.id} {k.name} · {k.scale}</span>
            </div>
            <div className={styles.kv}>
              {tab === '目录' ? <div>章节级导航（{k.scale}）——结构化检索+RAG；DCMM版本试纸位：锚定标准版本号+生效日期+距现行版差距</div> : null}
              {tab === '引用关系' ? <div>被引用专家：{k.id === 'K16' ? 'logic-modeler/object-matcher/mount-matcher（判定面全席）' : '按域分席'}；被引用技能：{(k.id === 'K18' ? 'bdc-template-filling/bdc-official-rules-digest' : '按站点')}——双向链接</div> : null}
              {tab === '任务足迹' ? <div>出现在任务：2.1-2.9批全部挂载批 · 元数据补全专项 · 沿袭通道复用清单（任务级三元引用闭环，12D）</div> : null}
            </div>
          </div>
        ) : null}
      </div>
    </div>
  );
}
