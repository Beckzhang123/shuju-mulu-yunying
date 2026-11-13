import { useState } from 'react';
import styles from '../libs/platform.module.css';
import { SKILL_DOMAINS, FORM_OF } from '../libs/platform';
import { SKILL_MAP } from '../libs/elements';

const FIVE_EL = (id: string): [string, string][] => {
  const s = SKILL_MAP[id];
  return [
    ['触发词路由', `description=功能定义+触发场景+负触发(NOT for ...) 三段式 ≤1024字符；触发目标量化：10-20条应触发查询自动加载率≥90%`],
    ['三层token经济', `L1 metadata(50-100tok)启动即载 → L2 SKILL.md正文(<5000tok)激活才载 → L3 references按需导航`],
    ['依赖声明', `frontmatter: source/version/owner + compatibility + 自检命令(doctor三件套)；路径用{baseDir}`],
    ['版本兼容', `版本号+改前备份；升级回归基线=老版本而非"没技能"；快照回滚 snapshots/`],
    ['权限边界', `禁尖括号防注入；入库四道门=静态检查→语义审→沙箱跑→权限定级(T1-T4信任层级)`],
  ];
};

export default function SkillMarket() {
  const [d, setD] = useState('D0');
  const dom = SKILL_DOMAINS.find(x => x.id === d) || SKILL_DOMAINS[0];
  return (
    <div style={{ height: '100%', display: 'flex', flexDirection: 'column', gap: 10 }}>
      <div className={styles.card}>
        <div className={styles.cardTitle}>能力库 · 11 分域路由入口<span className={styles.dim}>两级寻址：把"18个技能的选择题"降为"11个包+能力卡"（12C）</span></div>
        <div className={styles.row}>
          {SKILL_DOMAINS.map(x => (
            <div key={x.id} className={`${styles.domTile} ${x.id === d ? styles.domTileActive : ''}`} onClick={() => setD(x.id)} style={{ minWidth: 130 }}>
              <div style={{ fontWeight: 600 }}>{x.id} {x.name}</div>
              <div className={styles.dim}>{x.skills.length ? `${x.skills.length}张能力卡` : x.note}</div>
            </div>
          ))}
        </div>
      </div>
      <div className={styles.scroll} style={{ overflowY: 'auto', flex: 1 }}>
        <div className={styles.grid} style={{ gridTemplateColumns: 'repeat(auto-fill, minmax(340px, 1fr))' }}>
          {dom.skills.map(id => {
            const s = SKILL_MAP[id]; if (!s) return null;
            return (
              <div key={id} className={styles.skillCard}>
                <h4 style={{ color: '#37e05a', fontSize: 13 }}>{s.name} <span className={styles.dim} style={{ fontSize: 11 }}>{id}</span></h4>
                <div className={styles.kv}>
                  <div><b>站点</b>：{s.station.join('/')} ｜ <b>输出契约</b>：{s.out}</div>
                  <div><b>形态</b>：<span className={styles.tag}>{FORM_OF[id] || 'SKILL包'}</span> <span className={`${styles.tag} ${styles.tagC}`}>自建〔事实〕</span></div>
                </div>
                <div className={styles.fiveEl}>
                  {FIVE_EL(id).map(([k, v]) => <div key={k} style={{ padding: '1px 0' }}><b style={{ color: '#9fd8ab' }}>{k}</b>：{v}</div>)}
                </div>
              </div>
            );
          })}
          {!dom.skills.length ? <div className={styles.card}><div className={styles.dim}>本域预留——对标 OPT 全域能力面，按痛域渐进开通（12A 裁决3：先 meta/quality/mount 三条）</div></div> : null}
        </div>
      </div>
    </div>
  );
}
