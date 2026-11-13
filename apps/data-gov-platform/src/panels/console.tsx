// 平台单面板入口：整个六模块平台（顶栏+左导航+主区）作为一个工作空间面板
import { useState } from 'react';
import styles from '../libs/platform.module.css';
import Dashboard from '../views/Dashboard';
import CapabilityCenter from '../views/CapabilityCenter';
import Studio from '../views/Studio';
import AssistantCenter from '../views/Experts';
import { REG_SUM } from '../libs/platform';
import { initRegistry } from '../libs/registry.ts';

type View = 'dash' | 'tasks' | 'orchest' | 'experts' | 'skills' | 'knowledge';
const NAV: { id: View; icon: string; label: string; sub: string }[] = [
  { id: 'dash', icon: '📊', label: '驾驶舱', sub: '体系健康·三色分流' },
  { id: 'orchest', icon: '🎛', label: '任务中心', sub: '拖拽编排·实时验证' },
  { id: 'experts', icon: '👥', label: '助理中心', sub: `业务·管理·分工` },
  { id: 'capability', icon: '🧰', label: '能力中心', sub: '能力·知识·任务·模型' },
];

export default function ConsolePanel(_props: { workspaceId?: string; executionEnvironmentId?: string }) {
  initRegistry(_props.workspaceId); // v3.0: 注册表按空间初始化（无则百丽默认包）
  const [view, setView] = useState<View>('dash');
  return (
    <div className={styles.app} style={{ height: '100vh' }}>
      <div className={styles.topbar}>
        <span className={styles.brand}>◆ 数据工作台</span>
        <span className={styles.topdim}>睿治OPT推理版设计 × 自家体系活样本</span>
        <div className={styles.topRight}>
          <span className={styles.pill}>{REG_SUM.seats}席 · {REG_SUM.skills}技能 · {REG_SUM.knows}知识库 · {REG_SUM.rules}规则 · {REG_SUM.stations}工序</span>
          <span className={styles.pill}>规则锚 K16@commit · 断言锚 K18@A0</span>
        </div>
      </div>
      <div className={styles.mainBody}>
        <nav className={styles.nav}>
          <div className={styles.navSub}>平台模块</div>
          {NAV.map(n => (
            <button key={n.id} className={`${styles.navItem} ${view === n.id ? styles.navItemActive : ''}`} onClick={() => setView(n.id)}>
              <span className={styles.navIcon}>{n.icon}</span>
              <span>
                <div>{n.label}</div>
                <div className={styles.dim} style={{ fontSize: 10 }}>{n.sub}</div>
              </span>
            </button>
          ))}
          <div className={styles.navSub} style={{ marginTop: 'auto' }}>设计律</div>
          <div className={styles.dim} style={{ fontSize: 10, padding: '0 10px 6px' }}>
            资源禁止平铺·两级寻址<br />人只看三类卡·三色分流<br />交付必经人确认担责<br />trace_id 第一天就有
          </div>
        </nav>
        <main className={`${styles.main} ${styles.scroll}`}>
          {view === 'dash' ? <Dashboard workspaceId={_props.workspaceId} /> : null}
          {view === 'orchest' ? <Studio workspaceId={_props.workspaceId} /> : null}
          {view === 'experts' ? <AssistantCenter workspaceId={_props.workspaceId} /> : null}
          {view === 'capability' ? <CapabilityCenter workspaceId={_props.workspaceId} /> : null}
        </main>
      </div>
    </div>
  );
}
