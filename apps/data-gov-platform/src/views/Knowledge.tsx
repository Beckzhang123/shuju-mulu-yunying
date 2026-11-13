// 知识库 v2.1 —— 数据目录式层级浏览 + 库详情具体内容
import { useState } from 'react';
import styles from '../libs/platform.module.css';
import { KNOW_TREE, KNOW_CONTENT, KNOW_HEALTH } from '../libs/platform';
import { KNOW_MAP } from '../libs/elements';

export default function Knowledge() {
  const [openLayers, setOpenLayers] = useState<string[]>(['L1', 'L2', 'L3']);
  const [sel, setSel] = useState<{ layer?: string; cat?: string; lib?: string }>({ lib: 'K16' });
  const [q, setQ] = useState('');
  const allLibs = KNOW_TREE.flatMap(t => t.cats.flatMap(c => c.libs));
  const shown = allLibs.filter(id => {
    const k = KNOW_MAP[id];
    const hitQ = !q || id.includes(q) || (k?.name || '').includes(q);
    const inLayer = !sel.layer || (KNOW_TREE.find(t => t.layer === sel.layer)?.cats.flatMap(c => c.libs).includes(id));
    const inCat = !sel.cat || (KNOW_TREE.flatMap(t => t.cats).find(c => c.name === sel.cat)?.libs.includes(id));
    return hitQ && inLayer && inCat;
  });
  const cur = sel.lib && KNOW_MAP[sel.lib] ? sel.lib : shown[0];
  const content = cur ? KNOW_CONTENT[cur] : null;
  const k = cur ? KNOW_MAP[cur] : null;
  const layerOf = (id: string) => KNOW_TREE.find(t => t.cats.some(c => c.libs.includes(id)));
  const catOf = (id: string) => KNOW_TREE.flatMap(t => t.cats).find(c => c.libs.includes(id));

  const toggle = (l: string) => setOpenLayers(xs => (xs.includes(l) ? xs.filter(x => x !== l) : [...xs, l]));

  return (
    <div style={{ height: '100%', display: 'flex', flexDirection: 'column', gap: 10 }}>
      <div className={styles.card} style={{ display: 'flex', alignItems: 'center', gap: 12, flexWrap: 'wrap' }}>
        <div style={{ fontWeight: 700 }}>📚 知识库 · 数据目录式浏览</div>
        <span className={styles.dim}>三层 {KNOW_TREE.reduce((a, t) => a + t.cats.reduce((x, c) => x + c.libs.length, 0), 0)} 库</span>
        <input className={styles.inp} style={{ width: 180 }} placeholder="🔍 搜索库号/名称…" value={q} onChange={e => setQ(e.target.value)} />
        {KNOW_HEALTH.map(h => <span key={h.id} className={styles.tag} style={{ borderColor: '#a7f3d0', background: '#ecfdf5', color: '#047857' }}>{h.id} {h.value}</span>)}
      </div>
      <div style={{ flex: 1, display: 'grid', gridTemplateColumns: '235px 1fr', gap: 10, minHeight: 0 } as React.CSSProperties}>
        {/* 左：层级树 */}
        <div className={`${styles.card} ${styles.scroll}`} style={{ overflowY: 'auto', padding: 10 }}>
          {KNOW_TREE.map(t => (
            <div key={t.layer} className={styles.treeNode}>
              <div className={`${styles.treeRow} ${sel.layer === t.layer && !sel.cat && !sel.lib ? styles.treeRowOn : ''}`}
                onClick={() => { setSel({ layer: t.layer }); setOpenLayers(xs => (xs.includes(t.layer) ? xs : [...xs, t.layer])); }}>
                <span onClick={e => { e.stopPropagation(); toggle(t.layer); }} style={{ cursor: 'pointer', width: 14, display: 'inline-block' }}>{openLayers.includes(t.layer) ? '▾' : '▸'}</span>
                <b>{t.layerName}</b>
                <span className={styles.treeCount}>{t.cats.reduce((a, c) => a + c.libs.length, 0)}</span>
              </div>
              {openLayers.includes(t.layer) ? (
                <div className={styles.treeKids}>
                  {t.cats.map(c => (
                    <div key={c.name} className={`${styles.treeRow} ${sel.cat === c.name ? styles.treeRowOn : ''} ${!sel.lib && sel.layer === t.layer && sel.cat === c.name ? styles.treeRowOn : ''}`}
                      onClick={() => setSel({ layer: t.layer, cat: c.name })}>
                      <span style={{ width: 14 }} />{c.name}<span className={styles.treeCount}>{c.libs.length}</span>
                    </div>
                  ))}
                </div>
              ) : null}
            </div>
          ))}
          <div className={`${styles.treeRow} ${!sel.layer && !sel.cat && !sel.lib ? styles.treeRowOn : ''}`} style={{ marginTop: 6 }} onClick={() => setSel({})}>
            📖 全部库<span className={styles.treeCount}>{allLibs.length}</span>
          </div>
        </div>
        {/* 右：库列表 + 详情 */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: 10, minHeight: 0 }}>
          <div className={`${styles.card} ${styles.scroll}`} style={{ overflowY: 'auto', maxHeight: 200 }}>
            <table className={styles.kTable}>
              <thead><tr><th>库</th><th>层级</th><th>分类</th><th>版本（放行版）</th><th>更新</th><th>活性</th></tr></thead>
              <tbody>
                {shown.map(id => {
                  const kk = KNOW_MAP[id]; const ly = layerOf(id); const ct = catOf(id);
                  return (
                    <tr key={id} style={{ cursor: 'pointer', background: cur === id ? '#ecfdf5' : undefined }} onClick={() => setSel({ lib: id })}>
                      <td><b style={{ color: '#065f46' }}>{id}</b> {kk?.name}</td>
                      <td><span className={styles.layerPill} style={{ background: ly?.layer === 'L1' ? '#10b981' : ly?.layer === 'L2' ? '#0ea5e9' : '#8b5cf6' }}>{ly?.layer}</span></td>
                      <td className={styles.dim}>{ct?.name}</td>
                      <td>{kk?.version}</td>
                      <td className={styles.dim}>{KNOW_CONTENT[id]?.updated || '—'}</td>
                      <td style={{ color: '#059669' }}>✓</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
          {k ? (
            <div className={`${styles.card} ${styles.scroll}`} style={{ overflowY: 'auto', flex: 1 }}>
              <div className={styles.cardTitle}>{k.id} {k.name}
                <span className={styles.dim}>{k.scale} ｜ 版本 {k.version} ｜ 同步 {content?.updated} · {content?.source}</span>
              </div>
              <div className={styles.row} style={{ marginBottom: 10 }}>
                <span className={styles.layerPill} style={{ background: layerOf(cur!)?.layer === 'L1' ? '#10b981' : layerOf(cur!)?.layer === 'L2' ? '#0ea5e9' : '#8b5cf6' }}>{layerOf(cur!)?.layerName}</span>
                <span className={styles.tag}>{catOf(cur!)?.name}</span>
                <span className={`${styles.tag} ${styles.tagC}`} style={{ borderColor: '#a7f3d0', background: '#ecfdf5', color: '#047857' }}>● 已同步（快照源自权威正本）</span>
              </div>
              <div style={{ fontWeight: 700, fontSize: 12.5, marginBottom: 6, color: '#0f172a' }}>知识具体内容</div>
              {(content?.points || []).map((p, i) => (
                <div key={i} style={{ display: 'flex', gap: 8, padding: '6px 0', borderBottom: '1px dashed #e2e8f0', fontSize: 12, color: '#334155', lineHeight: 1.65 }}>
                  <span style={{ color: '#10b981', fontWeight: 800, flexShrink: 0 }}>{String(i + 1).padStart(2, '0')}</span>
                  <span>{p}</span>
                </div>
              ))}
              <div className={styles.dim} style={{ marginTop: 10, fontSize: 10.5 }}>
                同步说明：内容为权威正本快照（源：{content?.source}）；正本升版后此视图随平台发版同步更新——与百丽数据平台"目录看数、详情看内容"同构。
              </div>
            </div>
          ) : null}
        </div>
      </div>
    </div>
  );
}
