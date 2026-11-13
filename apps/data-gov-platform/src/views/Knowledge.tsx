// 知识库 v2.4 —— AI数据资产目录全量编排：训练侧单标签/推理侧三标签，L4框化挂接知识页，L1~L3双向联动，L4/L5全量展示
import { useState } from 'react';
import styles from '../libs/platform.module.css';
import { BELLE_CATALOG, CATALOG_STATS } from '../libs/catalog';
import { ANCHORS_L4 } from '../libs/catalogL4';
import { FRAMES, MOUNT_COUNT, MountEntry } from '../libs/knowledgeMount';

type Side = '训练资产' | '推理资产';
type RTab = '事实数据' | '事理模型' | '推理结果';
type Detail =
  | { kind: 'mount'; e: MountEntry }
  | { kind: 'anchor'; a3: string };

const L4_COLOR: Record<string, string> = { train: '#8b5cf6', fact: '#0ea5e9', model: '#10b981', infer: '#f59e0b' };

export default function Knowledge() {
  const initHash = (typeof location !== 'undefined' ? location.hash : '');
  const [side, setSide] = useState<Side>(initHash.includes('infer') || initHash.includes('fact') || initHash.includes('model') ? '推理资产' : '训练资产');
  const [rtab, setRtab] = useState<RTab>(initHash.includes('model') ? '事理模型' : initHash.includes('infer') ? '推理结果' : '事实数据');
  const [l1, setL1] = useState<string | null>(null);
  const [l2, setL2] = useState<string | null>(null);
  const [l3, setL3] = useState<string | null>(null);
  const [detail, setDetail] = useState<Detail | null>(null);
  const [q, setQ] = useState('');
  const [openL1, setOpenL1] = useState<string[]>([BELLE_CATALOG[0].l1]);
  const [openL2, setOpenL2] = useState<string[]>([BELLE_CATALOG[0].l2[0].name]);

  // ---- 联动 scope：L3 精确 → L2 归并 → L1 汇总 → 全量 ----
  const l2ListOfL1 = (d: string) => BELLE_CATALOG.find(t => t.l1 === d)?.l2.map(x => x.name) || [];
  const scope = ANCHORS_L4.filter(a => {
    if (l3) return a.a3 === l3;
    if (l2) return a.l2 === l2;
    if (l1) return l2ListOfL1(l1).includes(a.l2);
    return true;
  }).filter(a => !q || a.a3.includes(q) || a.train.includes(q) || a.fact.includes(q) || a.model.includes(q) || a.infer.includes(q));
  const trainN = scope.filter(a => a.train).length;

  const cellOf = (a: (typeof ANCHORS_L4)[number]) =>
    side === '训练资产' ? a.train : rtab === '事实数据' ? a.fact : rtab === '事理模型' ? a.model : a.infer;

  const anchorEntries = scope
    .map(a => ({ a3: a.a3, text: cellOf(a), l5: a.l5 }))
    .filter(x => x.text);

  const frames = side === '训练资产' ? FRAMES.train : rtab === '事实数据' ? FRAMES.fact : rtab === '事理模型' ? FRAMES.model : FRAMES.infer;
  const anchorLabel = side === '训练资产' ? '训练数据集' : rtab;

  return (
    <div style={{ height: '100%', display: 'flex', flexDirection: 'column', gap: 10 }}>
      {/* 顶部：分区 + 标签 + 搜索 */}
      <div className={styles.card} style={{ display: 'flex', alignItems: 'center', gap: 12, flexWrap: 'wrap' }}>
        <div style={{ fontWeight: 700 }}>🧠 AI数据资产目录<span className={styles.dim} style={{ fontWeight: 400 }}>（定稿五列表 V3.0 全量编排）</span></div>
        <div className={styles.tabs} style={{ margin: 0 }}>
          <button className={`${styles.tab} ${side === '训练资产' ? styles.tabActive : ''}`} onClick={() => { setSide('训练资产'); setDetail(null); }}>训练资产（支撑AI训练）</button>
          <button className={`${styles.tab} ${side === '推理资产' ? styles.tabActive : ''}`} onClick={() => { setSide('推理资产'); setDetail(null); }}>推理资产（支撑AI推理）</button>
        </div>
        {side === '推理资产' ? (
          <div className={styles.tabs} style={{ margin: 0 }}>
            {(['事实数据', '事理模型', '推理结果'] as RTab[]).map(t => (
              <button key={t} className={`${styles.tab} ${rtab === t ? styles.tabActive : ''}`} onClick={() => { setRtab(t); setDetail(null); }}>{t}</button>
            ))}
          </div>
        ) : (
          <span className={styles.chipOpt} style={{ pointerEvents: 'none' }}><b>训练数据集</b>（唯一标签）</span>
        )}
        <input className={styles.inp} style={{ width: 150 }} placeholder="🔍 搜锚点/L4内容…" value={q} onChange={e => setQ(e.target.value)} />
        <span className={styles.dim} style={{ marginLeft: 'auto' }}>
          {l3 ? `${l1} › ${l2} › ${l3}` : l2 ? `${l1} › ${l2}` : l1 || '全部域'} ｜ 范围 {scope.length} 锚点（训练资产 {trainN}）
        </span>
      </div>

      <div style={{ flex: 1, display: 'grid', gridTemplateColumns: '225px 1fr', gap: 10, minHeight: 0 }}>
        {/* 左：九域树（联动） */}
        <div className={`${styles.card} ${styles.scroll}`} style={{ overflowY: 'auto', padding: 10 }}>
          <div className={styles.dim} style={{ fontSize: 10, letterSpacing: 1, marginBottom: 6 }}>
            {CATALOG_STATS.l1} 域 · {CATALOG_STATS.l2} 主题域 · {CATALOG_STATS.l3} 锚点<br />选 L1=向下拆分 ｜ 选 L3=向上汇总源
          </div>
          {BELLE_CATALOG.map(t => {
            const anchorN = t.l2.reduce((a, c) => a + c.l3.length, 0);
            const scopeHere = ANCHORS_L4.filter(a => l2ListOfL1(t.l1).includes(a.l2) && a.train).length;
            return (
              <div key={t.l1} className={styles.treeNode}>
                <div className={`${styles.treeRow} ${l1 === t.l1 && !l2 ? styles.treeRowOn : ''}`}
                  onClick={() => { setL1(l1 === t.l1 ? null : t.l1); setL2(null); setL3(null); setOpenL1(xs => (xs.includes(t.l1) ? xs.filter(x => x !== t.l1) : [...xs, t.l1])); }}>
                  <span style={{ width: 14, display: 'inline-block', cursor: 'pointer' }} onClick={e => { e.stopPropagation(); setOpenL1(xs => (xs.includes(t.l1) ? xs.filter(x => x !== t.l1) : [...xs, t.l1])); }}>{openL1.includes(t.l1) ? '▾' : '▸'}</span>
                  <b>{t.l1}</b>
                  <span className={styles.treeCount}>{anchorN}·训{scopeHere}</span>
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
                            {l2o.l3.map(a3 => {
                              const hasTrain = ANCHORS_L4.find(x => x.a3 === a3)?.train;
                              return (
                                <div key={a3} className={`${styles.treeRow} ${l3 === a3 ? styles.treeRowOn : ''}`} style={{ fontSize: 10.5, paddingLeft: 6 }}
                                  onClick={() => { setL1(t.l1); setL2(l2o.name); setL3(a3); setDetail(null); }}>
                                  <span className={styles.tag} style={{ padding: '0 5px', fontSize: 8.5, background: hasTrain ? '#f5f3ff' : '#f8fafc', color: hasTrain ? '#6d28d9' : '#94a3b8', borderColor: hasTrain ? '#ddd6fe' : '#e2e8f0' }}>{hasTrain ? '训' : 'RAG'}</span>
                                  {a3}
                                </div>
                              );
                            })}
                            {!l2o.l3.length ? <div className={styles.dim} style={{ fontSize: 10, padding: '2px 8px' }}>（零锚注记）</div> : null}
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
            📖 全部域（汇总视图）<span className={styles.treeCount}>{CATALOG_STATS.l3}</span>
          </div>
        </div>

        {/* 右：框化挂接 + 锚点L4全量 */}
        <div className={`${styles.scroll}`} style={{ overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: 10, minHeight: 0 }}>
          {/* 知识页挂接框 */}
          <div style={{ display: 'grid', gridTemplateColumns: frames.length >= 3 ? '1fr 1fr 1fr' : '1fr 1fr', gap: 10 }}>
            {frames.map(f => (
              <div key={f.key} className={styles.card} style={{ padding: 10, minHeight: 120 }}>
                <div className={styles.cardTitle} style={{ marginBottom: 6, fontSize: 12 }}>{f.key}
                  <span className={styles.dim}>{f.entries().length} 条知识页</span>
                </div>
                {f.entries().map(e => (
                  <div key={e.id} className={styles.todoItem} style={{ cursor: 'pointer' }} onClick={() => setDetail({ kind: 'mount', e })}>
                    <div style={{ flex: 1, minWidth: 0 }}>
                      <div style={{ fontSize: 11.5, fontWeight: 600 }}>{e.name}</div>
                      <div className={styles.dim} style={{ fontSize: 9.5 }}>{e.origin} ｜ {e.updated}</div>
                    </div>
                    <span className={styles.tag}>挂接</span>
                  </div>
                ))}
              </div>
            ))}
          </div>

          {/* 锚点 L4 全量（随 scope 联动） */}
          <div className={styles.card}>
            <div className={styles.cardTitle}>目录锚点 · {anchorLabel}（{side === '训练资产' ? '定稿表"训练"列' : `定稿表"${rtab.slice(0, 1)}"列`}全量）
              <span className={styles.dim}>{scope.length} 锚点中 {anchorEntries.length} 条含{anchorLabel}内容 ｜ 点击条目看四类全格+L5</span>
            </div>
            <div style={{ maxHeight: 260, overflowY: 'auto' }}>
              {anchorEntries.slice(0, 80).map(x => (
                <div key={x.a3} className={styles.todoItem} style={{ cursor: 'pointer', alignItems: 'flex-start' }} onClick={() => setDetail({ kind: 'anchor', a3: x.a3 })}>
                  <span className={styles.layerPill} style={{ background: side === '训练资产' ? L4_COLOR.train : rtab === '事实数据' ? L4_COLOR.fact : rtab === '事理模型' ? L4_COLOR.model : L4_COLOR.infer, flexShrink: 0, marginTop: 2 }}>{side === '训练资产' ? '训' : rtab === '事实数据' ? '事' : rtab === '事理模型' ? '理' : '推'}</span>
                  <div style={{ flex: 1, minWidth: 0 }}>
                    <div style={{ fontSize: 11.5, fontWeight: 600 }}>{x.a3}</div>
                    <div className={styles.dim} style={{ fontSize: 10, whiteSpace: 'pre-wrap', lineHeight: 1.55 }}>{x.text.slice(0, 120)}{x.text.length > 120 ? '…' : ''}</div>
                  </div>
                </div>
              ))}
              {anchorEntries.length > 80 ? <div className={styles.dim} style={{ padding: 6 }}>…仅示前 80 条，可用搜索/树上钻取缩小范围（共 {anchorEntries.length}）</div> : null}
              {!anchorEntries.length ? <div className={styles.dim} style={{ padding: 12, textAlign: 'center' }}>当前范围无该类内容{side === '训练资产' ? '（RAG 类锚点不设训练资产）' : ''}</div> : null}
            </div>
          </div>

          {/* 详情 */}
          {detail ? (
            <div className={styles.card} style={{ border: '1px solid #6ee7b7', flexShrink: 0 }}>
              {detail.kind === 'mount' ? (
                <>
                  <div className={styles.cardTitle}>{detail.e.name}
                    <span className={styles.dim}>{detail.e.frame} ｜ 源 {detail.e.source} ｜ 更新 {detail.e.updated}</span>
                  </div>
                  {detail.e.points.map((p, i) => (
                    <div key={i} style={{ display: 'flex', gap: 8, padding: '4px 0', borderBottom: '1px dashed #e2e8f0', fontSize: 12, color: '#334155' }}>
                      <span style={{ color: '#10b981', fontWeight: 800 }}>{String(i + 1).padStart(2, '0')}</span><span>{p}</span>
                    </div>
                  ))}
                </>
              ) : (
                (() => {
                  const a = ANCHORS_L4.find(x => x.a3 === detail.a3)!;
                  return (
                    <>
                      <div className={styles.cardTitle}>{a.a3}
                        <span className={styles.dim}>{a.l2} ｜ 训练/事实/事理/推理 四类全格 + L5</span>
                      </div>
                      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 8 }}>
                        {([['训练', a.train, L4_COLOR.train], ['事实', a.fact, L4_COLOR.fact], ['事理', a.model, L4_COLOR.model], ['推理', a.infer, L4_COLOR.infer]] as [string, string, string][]).map(([k, v, c]) => (
                          <div key={k} style={{ border: '1px solid #e2e8f0', borderRadius: 10, padding: 8 }}>
                            <span className={styles.layerPill} style={{ background: c, marginBottom: 4 }}>{k}{v ? '' : '（无）'}</span>
                            <div style={{ fontSize: 11, color: '#334155', whiteSpace: 'pre-wrap', lineHeight: 1.6 }}>{v || '—（该锚点未设此类型，如 RAG 类不设训练）'}</div>
                          </div>
                        ))}
                      </div>
                      <div style={{ marginTop: 8, fontSize: 11, color: '#475569', background: '#f8fafc', borderRadius: 8, padding: 8 }}><b>L5 细粒度：</b>{a.l5}</div>
                    </>
                  );
                })()
              )}
            </div>
          ) : null}
        </div>
      </div>
    </div>
  );
}
