// 知识库 v2.2 —— 仿华为AI数据资产目录：五层钻取 + L3双态 + L4四类资产 + L5多态单元 + 训练/推理两管理面
import { useState } from 'react';
import styles from '../libs/platform.module.css';
import { AI_ASSETS, AiAsset, L4Type, KNOW_HEALTH } from '../libs/platform';
import { BELLE_CATALOG, CATALOG_STATS } from '../libs/catalog';
import { KNOW_MAP } from '../libs/elements';

const L4_TABS: (L4Type | '全部')[] = ['全部', '训练数据集', '事实', '事理模型', '推理结果'];
const L4_COLOR: Record<string, string> = { '训练数据集': '#8b5cf6', '事实': '#0ea5e9', '事理模型': '#10b981', '推理结果': '#f59e0b' };
const L5_COLOR: Record<string, string> = { '文件': '#64748b', 'Chunk': '#64748b', '字段': '#64748b', 'Triple': '#64748b', '单条语义': '#64748b', '推理实例': '#64748b' };

export default function Knowledge() {
  const [side, setSide] = useState<'训练资产' | '推理资产'>('训练资产');
  const [l1, setL1] = useState<string | null>(null);
  const [l2, setL2] = useState<string | null>(null);
  const [l3, setL3] = useState<string | null>(null);
  const [l4, setL4] = useState<L4Type | '全部'>('全部');
  const [sel, setSel] = useState<string>('K16');
  const [q, setQ] = useState('');
  const [openL1, setOpenL1] = useState<string[]>([BELLE_CATALOG[0].l1]);
  const [openL2, setOpenL2] = useState<string[]>([BELLE_CATALOG[0].l2[0].name]);

  const sideAssets = AI_ASSETS.filter(a => (side === '训练资产' ? a.l4 !== '推理结果' : a.l4 === '推理结果'));
  const shown = sideAssets.filter(a => {
    const hitQ = !q || a.id.includes(q.toUpperCase()) || a.name.includes(q);
    const hitL4 = l4 === '全部' || a.l4 === l4;
    return hitQ && hitL4;
  });
  const cur = AI_ASSETS.find(a => a.id === sel) || shown[0];
  const admitOk = cur && Object.values(cur.admit).every(Boolean);

  return (
    <div style={{ height: '100%', display: 'flex', flexDirection: 'column', gap: 10 }}>
      {/* 顶部分区与工具 */}
      <div className={styles.card} style={{ display: 'flex', alignItems: 'center', gap: 12, flexWrap: 'wrap' }}>
        <div style={{ fontWeight: 700 }}>🧠 AI数据资产目录<span className={styles.dim} style={{ fontWeight: 400 }}>（仿华为框架·理论校正版）</span></div>
        <div className={styles.tabs} style={{ margin: 0 }}>
          <button className={`${styles.tab} ${side === '训练资产' ? styles.tabActive : ''}`} onClick={() => { setSide('训练资产'); setL4('全部'); setSel('K16'); }}>训练资产（支撑AI训练）</button>
          <button className={`${styles.tab} ${side === '推理资产' ? styles.tabActive : ''}`} onClick={() => { setSide('推理资产'); setL4('推理结果'); setSel('ADJ'); }}>推理资产（支撑AI推理）</button>
        </div>
        <input className={styles.inp} style={{ width: 170 }} placeholder="🔍 搜索资产…" value={q} onChange={e => setQ(e.target.value)} />
        {KNOW_HEALTH.map(h => <span key={h.id} className={styles.tag} style={{ borderColor: '#a7f3d0', background: '#ecfdf5', color: '#047857' }}>{h.id} {h.value}</span>)}
      </div>

      <div style={{ flex: 1, display: 'grid', gridTemplateColumns: '225px 1fr', gap: 10, minHeight: 0 }}>
        {/* 左：L1九域 > L2主题域 > L3任务锚点 */}
          <div className={`${styles.card} ${styles.scroll}`} style={{ overflowY: 'auto', padding: 10 }}>
            <div className={styles.dim} style={{ fontSize: 10, letterSpacing: 1, marginBottom: 6 }}>
              {CATALOG_STATS.l1} 主题域分组 · {CATALOG_STATS.l2} 主题域 · {CATALOG_STATS.l3} AI任务锚点
            </div>
            {BELLE_CATALOG.map(t => {
              const anchorN = t.l2.reduce((a, c) => a + c.l3.length, 0);
              return (
                <div key={t.l1} className={styles.treeNode}>
                  <div className={`${styles.treeRow} ${l1 === t.l1 && !l2 ? styles.treeRowOn : ''}`}
                    onClick={() => { setL1(l1 === t.l1 ? null : t.l1); setL2(null); setL3(null); setOpenL1(xs => (xs.includes(t.l1) ? xs.filter(x => x !== t.l1) : [...xs, t.l1])); }}>
                    <span style={{ width: 14, display: 'inline-block', cursor: 'pointer' }} onClick={e => { e.stopPropagation(); setOpenL1(xs => (xs.includes(t.l1) ? xs.filter(x => x !== t.l1) : [...xs, t.l1])); }}>{openL1.includes(t.l1) ? '▾' : '▸'}</span>
                    <b>{t.l1}</b>
                    <span className={styles.treeCount}>{t.l2.length}·{anchorN}</span>
                  </div>
                  {openL1.includes(t.l1) ? (
                    <div className={styles.treeKids}>
                      {t.l2.map(l2o => (
                        <div key={l2o.name}>
                          <div className={`${styles.treeRow} ${l2 === l2o.name ? styles.treeRowOn : ''}`}
                            onClick={() => { setL1(t.l1); setL2(l2 === l2o.name ? null : l2o.name); setL3(null); setOpenL2(xs => (xs.includes(l2o.name) ? xs.filter(x => x !== l2o.name) : [...xs, l2o.name])); }}>
                            <span style={{ width: 14, display: 'inline-block', cursor: 'pointer' }} onClick={e => { e.stopPropagation(); setOpenL2(xs => (xs.includes(l2o.name) ? xs.filter(x => x !== l2o.name) : [...xs, l2o.name])); }}>{openL2.includes(l2o.name) ? '▾' : '▸'}</span>
                            {l2o.name}
                            <span className={styles.treeCount}>{l2o.l3.length}</span>
                          </div>
                          {openL2.includes(l2o.name) ? (
                            <div className={styles.treeKids}>
                              {l2o.l3.map(a3 => (
                                <div key={a3} className={`${styles.treeRow} ${l3 === a3 ? styles.treeRowOn : ''}`} style={{ fontSize: 10.5, paddingLeft: 6 }}
                                  onClick={() => { setL1(t.l1); setL2(l2o.name); setL3(a3); }}>
                                  <span className={styles.tag} style={{ padding: '0 5px', fontSize: 8.5, background: '#f0f9ff', color: '#0369a1', borderColor: '#bae6fd' }}>任务</span>
                                  {a3}
                                </div>
                              ))}
                              {!l2o.l3.length ? <div className={styles.dim} style={{ fontSize: 10, padding: '2px 8px' }}>（零锚注记·确定性规则不宜模型化）</div> : null}
                            </div>
                          ) : null}
                        </div>
                      ))}
                    </div>
                  ) : null}
                </div>
              );
            })}
            <div className={`${styles.treeRow} ${!l1 ? styles.treeRowOn : ''}`} style={{ marginTop: 6 }} onClick={() => { setL1(null); setL2(null); setL3(null); }}>
              📖 全部域<span className={styles.treeCount}>{CATALOG_STATS.l3}</span>
            </div>
          </div>

        {/* 右：L4类型筛选 + 资产列表 + 详情 */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: 10, minHeight: 0 }}>
          <div className={styles.card} style={{ display: 'flex', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
            <span className={styles.dim}>L4 资产类型</span>
            {L4_TABS.filter(t => side === '训练资产' || t === '推理结果' || t === '全部').map(t => (
              <span key={t} className={`${styles.chipOpt} ${l4 === t ? styles.chipOptOn : ''}`} onClick={() => setL4(t)}>{t}</span>
            ))}
            <span className={styles.dim} style={{ marginLeft: 'auto' }}>{l3 ? `${l1} › ${l2} › ${l3}` : l2 ? `${l1} › ${l2}` : l1 || '未选目录位'} ｜ {shown.length} 项资产</span>
          </div>
          <div className={`${styles.card} ${styles.scroll}`} style={{ overflowY: 'auto', maxHeight: 235 }}>
            {shown.map(a => (
              <div key={a.id} onClick={() => setSel(a.id)}
                style={{ display: 'flex', alignItems: 'center', gap: 9, padding: '7px 8px', borderRadius: 9, cursor: 'pointer', background: cur?.id === a.id ? '#ecfdf5' : undefined, borderBottom: '1px dashed #f1f5f9' }}>
                <span className={styles.layerPill} style={{ background: L4_COLOR[a.l4] }}>{a.l4}</span>
                <div style={{ flex: 1, minWidth: 0 }}>
                  <div style={{ fontSize: 12, fontWeight: 600 }}>{a.id !== 'ADJ' && a.id !== 'SIM' && a.id !== 'DECISION' ? `${a.id} ` : ''}{a.name}</div>
                  <div className={styles.dim} style={{ fontSize: 10 }}>{a.l4sub} ｜ L5: {a.l5.join('/')} ｜ {a.scale}</div>
                </div>
                <span className={styles.tag} style={{ borderColor: a.privacyTag === '高密' ? '#fecaca' : '#a7f3d0', background: a.privacyTag === '高密' ? '#fef2f2' : '#ecfdf5', color: a.privacyTag === '高密' ? '#b91c1c' : '#047857' }}>{a.privacyTag}</span>
                <span className={styles.dim} style={{ fontSize: 10 }}>{a.updated}</span>
              </div>
            ))}
          </div>
          {cur ? (
            <div className={`${styles.card} ${styles.scroll}`} style={{ overflowY: 'auto', flex: 1 }}>
              <div className={styles.cardTitle}>{cur.id.startsWith('K') || cur.id === 'domain-pack' || cur.id === 'evals-golden' ? `${cur.id} ` : ''}{cur.name}
                <span className={styles.dim}>{cur.l4}·{cur.l4sub} ｜ Owner {cur.owner} ｜ 版本 {cur.version} ｜ 更新 {cur.updated}</span>
              </div>
              <div className={styles.row} style={{ marginBottom: 9 }}>
                <span className={styles.layerPill} style={{ background: L4_COLOR[cur.l4] }}>{cur.l4}</span>
                {cur.l5.map(u => <span key={u} className={styles.tag}>L5·{u}</span>)}
                <span className={styles.tag} style={{ borderColor: cur.privacyTag === '高密' ? '#fecaca' : '#a7f3d0', background: cur.privacyTag === '高密' ? '#fef2f2' : '#ecfdf5', color: cur.privacyTag === '高密' ? '#b91c1c' : '#047857' }}>安全隐私标签：{cur.privacyTag}</span>
                <span className={`${styles.tag} ${styles.tagC}`}>● 已同步（快照源自权威正本）</span>
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 10, marginBottom: 9 }}>
                <div style={{ border: '1px solid #e2e8f0', borderRadius: 10, padding: 9 }}>
                  <div style={{ fontWeight: 700, fontSize: 11.5, marginBottom: 5 }}>{side === '训练资产' ? '准入四规则（登记门槛）' : '推理结果四关联（回流闭环）'}</div>
                  {side === '训练资产' ? (
                    <div className={styles.kv} style={{ fontSize: 11 }}>
                      <div>{cur.admit.quality ? '✅' : '❌'} 质量（质检PASS/校准履历）</div>
                      <div>{cur.admit.owner ? '✅' : '❌'} Owner 责任字段（{cur.owner}）</div>
                      <div>{cur.admit.privacy ? '✅' : '❌'} 安全隐私标签（{cur.privacyTag}）</div>
                      <div>{cur.admit.source ? '✅' : '❌'} 合法来源（{cur.source}）</div>
                      <div className={styles.dim} style={{ marginTop: 3 }}>{admitOk ? '四项全过 · 准入放行' : '缺项不得登记'}</div>
                    </div>
                  ) : (
                    <div className={styles.kv} style={{ fontSize: 11 }}>
                      {(cur.links || []).map(l => <div key={l}>🔗 {l}</div>)}
                      <div className={styles.dim} style={{ marginTop: 3 }}>{cur.audit}</div>
                    </div>
                  )}
                </div>
                <div style={{ border: '1px solid #e2e8f0', borderRadius: 10, padding: 9 }}>
                  <div style={{ fontWeight: 700, fontSize: 11.5, marginBottom: 5 }}>通用字段（四件承袭骨架）</div>
                  <div className={styles.kv} style={{ fontSize: 11 }}>
                    <div>五层挂载位置：{l1 || '未选域'} / {cur.l4} / L5·{cur.l5[0]}</div>
                    <div>Owner：{cur.owner}</div>
                    <div>认证/准入状态：{admitOk ? '已认证' : '待补'}</div>
                    <div>分类分级标签：{cur.privacyTag}</div>
                  </div>
                </div>
              </div>
              <div style={{ fontWeight: 700, fontSize: 12, marginBottom: 5 }}>资产具体内容</div>
              {cur.points.map((p, i) => (
                <div key={i} style={{ display: 'flex', gap: 8, padding: '5px 0', borderBottom: '1px dashed #e2e8f0', fontSize: 12, color: '#334155' }}>
                  <span style={{ color: '#10b981', fontWeight: 800 }}>{String(i + 1).padStart(2, '0')}</span><span>{p}</span>
                </div>
              ))}
            </div>
          ) : null}
        </div>
      </div>
    </div>
  );
}
