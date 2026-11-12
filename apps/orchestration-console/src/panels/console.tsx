import { useEffect, useMemo, useRef, useState } from "react";
import styles from "./console.module.css";
import {
  SEATS, SEAT_MAP, SKILLS, REG_COUNTS, REDLINES, WORKFLOWS, DOMAINS,
} from "../libs/elements";
import {
  OrchState, Sim, newState, validate, simulate, estimateWindow, progress,
  autoRebind, buildManifest, buildPublishCmds, cmd, QUICK, loadLedgers, saveLedger,
} from "../libs/engine";

const LAYERS: [string, string[]][] = [
  ["①任务装配", ["工作流", "派发单", "Autopilot", "Handoff"]],
  ["②席位15", ["指挥", "专员", "质检", "修复", "机动", "前台"]],
  ["③能力资产", ["技能库", "知识库", "规则库", "断言库"]],
  ["④执行底座", ["multica", "仓库", "脚本", "模板"]],
  ["⑤模型算力", ["重档", "中档", "省档"]],
];
const ST_NAMES: Record<string, string> = {
  S0: "域剖析", S1: "补全", S2: "画像", S3: "L4归属", S4: "L3归属", S5: "会审",
  S6: "双法互证", S7: "挂载", S8: "填表", S9: "质检", S10: "交付", S11: "返工", S12: "裁定",
};

function calcBound(st: OrchState) {
  const o: Record<string, { n: number; t?: string }> = {};
  const seats = new Set<string>(), skills = new Set<string>(), knows = new Set<string>(),
    rules = new Set<string>(), tools = new Set<string>(), tiers = new Set<string>();
  for (const s of st.stations) {
    const b = st.bind[s] || { seats: [], skills: [], knowledge: [], rules: [], tools: [], tier: "" };
    b.seats.forEach(x => seats.add(x)); b.skills.forEach(x => skills.add(x));
    b.knowledge.forEach(k => knows.add(k.id)); b.rules.forEach(x => rules.add(x));
    b.tools.forEach(x => tools.add(x)); if (b.tier) tiers.add(b.tier);
  }
  o["工作流"] = { n: st.stations.length, t: "/13" }; o["派发单"] = { n: st.stations.length ? 1 : 0 };
  o["Autopilot"] = { n: 0 };
  o["Handoff"] = { n: st.stations.includes("S8") && st.stations.includes("S9") ? 1 : 0 };
  const byRole = (r: string) => [...seats].filter(x => SEAT_MAP[x]?.role === r).length;
  o["指挥"] = { n: byRole("指挥") }; o["专员"] = { n: byRole("专员") };
  o["质检"] = { n: byRole("质检") }; o["修复"] = { n: byRole("修复") };
  o["机动"] = { n: byRole("机动") }; o["前台"] = { n: byRole("前台") };
  o["技能库"] = { n: skills.size, t: "/18" }; o["知识库"] = { n: knows.size, t: "/12" };
  o["规则库"] = { n: rules.size, t: "条" };
  o["断言库"] = { n: st.stations.some(s => (st.bind[s]?.rules || []).some(r => r.includes("AS") || r.includes("断言"))) ? 1 : 0, t: "@A0" };
  o["multica"] = { n: st.stations.length ? 1 : 0 }; o["仓库"] = { n: st.stations.length ? 1 : 0 };
  o["脚本"] = { n: st.stations.includes("S9") ? 1 : 0 };
  o["模板"] = { n: st.stations.includes("S8") ? 2 : 0, t: "L3+L4L5" };
  o["重档"] = { n: [...tiers].filter(t => t.includes("重")).length };
  o["中档"] = { n: [...tiers].filter(t => t.includes("中")).length };
  o["省档"] = { n: [...tiers].filter(t => t.includes("省")).length };
  return o;
}

export default function ConsolePanel({ workspaceId }: { workspaceId: string }) {
  const stateKey = `orch-console-state-${workspaceId}`;
  const stRef = useRef<OrchState>(newState());
  const [ver, setVer] = useState(0);
  const [input, setInput] = useState("");
  const [sim, setSim] = useState<Sim | null>(null);
  const [manifest, setManifest] = useState<string | null>(null);
  const [pubOut, setPubOut] = useState<string>("");
  const [animStep, setAnimStep] = useState(-1);
  const chatRef = useRef<HTMLDivElement>(null);

  // 恢复持久化状态
  useEffect(() => {
    try {
      const raw = localStorage.getItem(stateKey);
      if (raw) stRef.current = { ...newState(), ...JSON.parse(raw) };
    } catch { /* 忽略损坏 */ }
    setVer(v => v + 1);
  }, [stateKey]);

  const bump = () => {
    localStorage.setItem(stateKey, JSON.stringify(stRef.current));
    setVer(v => v + 1);
  };
  useEffect(() => { chatRef.current?.scrollTo(0, 1e9); }, [ver]);

  const st = stRef.current;
  const v = useMemo(() => validate(st), [ver, st]);
  const pg = useMemo(() => progress(st), [ver, st]);
  const bound = useMemo(() => calcBound(st), [ver, st]);
  const est = estimateWindow(st);
  const unlock = v.percent === 100;

  const push = (q: string, a: string) => {
    st.history = [...st.history.slice(-30), { q, a }];
  };

  const run = (text: string) => {
    const t = text.trim();
    if (!t) return;
    let reply: string = "";
    if (t === "帮助" || t === "help" || t === "?") {
      reply = "📚 指令集:\n建任务 第3.0批 300表 域 跨域 ｜ 加工序 S7 / 加工序 全部 / 减工序 S5\n场景 挂载批 / 轻量批 / 全检 ｜ 沿袭 <词>\n换席位 S6=object-matcher,logic-modeler ｜ 绑技能 S7=catalog-mount\n绑知识 S1=K05@776条 ｜ 设表数/设分片/设跨库/设域/设死线\n确认红线 ｜ 查状态/查缺口/跑验证/跑沙盘/资源重编排/生成派发单/发布/重置";
    } else if (t === "跑沙盘" || t === "沙盘") {
      const s = simulate(st);
      setSim(s);
      reply = `沙盘: ${s.events.length}事件, 估窗${s.window.total_h}h(轮次${s.window.rounds}/并行${s.window.parallel}席)\nK19实测带: ${s.baseline.low_h}~${s.baseline.high_h}h(拟合${s.baseline.fit_h}h)\n` + (s.problems.length ? s.problems.map(p => `${p.level === "red" ? "🔴" : "🟡"}${p.id} ${p.title} ←${p.ref} →${p.advice}`).join("\n") : "无预测问题");
      startAnim(s);
    } else if (t === "生成派发单" || t === "派发单") {
      const [ns] = autoRebind(st);
      const mf = buildManifest(ns);
      setManifest(mf.md);
      reply = `📄 派发单已生成(md5:${mf.md5}),右下预览`;
    } else if (t === "发布") {
      const vr = validate(st);
      if (vr.percent < 100) { reply = `🚫 发布被拒: 验证${vr.percent}%未达标\n先 \`查缺口\` 修复后再发布`; }
      else {
        const [ns, diffs] = autoRebind(st);
        const mf = buildManifest(ns);
        const cmds = buildPublishCmds(ns);
        saveLedger(workspaceId, { ts: new Date().toISOString(), task: ns.task, manifestMd5: mf.md5, manifest: mf.json });
        setManifest(mf.md);
        reply = `🧪 发布指令序列已生成(${cmds.length}条,含stage链)——见右下发布区\n♻ 资源重编排差异:\n${diffs.join("\n") || "无(已齐)"}\n台账已存本机(可供沿袭)`;
        setPubOut(cmds.join("\n\n"));
      }
    } else {
      reply = cmd(st, t, workspaceId);
    }
    push(t, reply);
    bump();
  };

  const startAnim = (s: Sim) => {
    setAnimStep(0);
    let i = 0;
    const tick = () => { i += 1; setAnimStep(i); if (i < s.events.length) setTimeout(tick, 850); };
    setTimeout(tick, 850);
  };

  const ringC = 226 * (1 - v.percent / 100);
  const selSet = new Set(st.stations);
  const wfIds = WORKFLOWS.map(w => w.id);

  return (
    <div className={styles.wrap}>
      {/* 左：对话 */}
      <div className={styles.col}>
        <div className={styles.colTitle}>
          <span>💬 编排智能体</span>
          <span className={styles.dim} style={{ fontSize: 11 }}>{st.task || "未建任务"}</span>
        </div>
        <div className={`${styles.chat} ${styles.scroll}`} ref={chatRef}>
          {(st.history.length ? st.history : [{ q: "", a: `指挥台就绪 ✅ 要素注册表已内置(15席/9模型/18技能/12知识/6族规则158条/AS-23/10工具/8模板/13工序)。\n开始: 点下方快捷指令第一条,或输入 帮助` }]).map((m, i) => (
            <div key={i}>
              {m.q ? <div className={`${styles.msg} ${styles.msgMe}`}>{m.q}</div> : null}
              <div className={`${styles.msg} ${styles.msgAi}`}>{m.a}</div>
            </div>
          ))}
        </div>
        <div className={styles.quick}>
          {QUICK.map(q => <button key={q} className={styles.qbtn} onClick={() => run(q)}>{q}</button>)}
        </div>
        <div className={styles.inputRow}>
          <input className={styles.inp} value={input} placeholder="输入指令,回车发送…" onChange={e => setInput(e.target.value)}
            onKeyDown={e => { if (e.key === "Enter") { run(input); setInput(""); } }} />
          <button className={styles.send} onClick={() => { run(input); setInput(""); }}>发送</button>
        </div>
      </div>

      {/* 中：双进度动画 */}
      <div className={styles.col}>
        <div className={styles.view} style={{ flex: 1.05 }}>
          <div className={styles.vtitle}>
            <span>🧩 资源编排进度 <b>五层装配</b>
              <span className={styles.dim} style={{ fontSize: 11 }}> 席{REG_COUNTS.seats}·模{REG_COUNTS.models}·技{REG_COUNTS.skills}·知{REG_COUNTS.knowledge}·规{REG_COUNTS.rules}·断{REG_COUNTS.assertions}·器{REG_COUNTS.tools}</span>
            </span>
            <span className={styles.pct}>{pg.resource}<small>%</small></span>
          </div>
          <div className={`${styles.vbody} ${styles.scroll}`}>
            <div className={styles.assembly}>
              {LAYERS.map(([lt, els]) => (
                <div key={lt} className={styles.layer}>
                  <div className={styles.lt}>{lt}</div>
                  <div className={styles.els}>
                    {els.map(e => {
                      const b = bound[e] || { n: 0 };
                      const on = b.n > 0;
                      return <div key={e} className={`${styles.el} ${on ? styles.elOn : ""} ${on ? styles.pulse : ""}`}>{e} {on ? <b>{b.n}</b> : ""}{on && b.t ? <span className={styles.dim}> {b.t}</span> : null}</div>;
                    })}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
        <div className={styles.view}>
          <div className={styles.vtitle}>
            <span>⚙ 流程编排进度 <b>S0→S12 工序链</b> <span className={styles.dim} style={{ fontSize: 11 }}>K19估窗 {est.total_h}h</span></span>
            <span className={styles.pct}>{pg.flow}<small>%</small></span>
          </div>
          <div className={`${styles.vbody} ${styles.scroll}`}>
            <div className={styles.pipe}>
              {wfIds.map((id, i) => {
                const on = selSet.has(id);
                const b = st.bind[id];
                const ev = sim ? sim.events[animStep] : null;
                const isRun = ev && ev.station === id;
                const doneIdx = sim ? sim.events.findIndex(e => e.station === id) : -1;
                const isDone = sim && doneIdx >= 0 && doneIdx < animStep;
                return (
                  <div key={id} style={{ display: "contents" }}>
                    <div className={`${styles.st} ${on ? styles.stOn : ""} ${isRun ? styles.stRun : ""} ${isDone ? styles.stDone : ""}`}>
                      <div className={styles.chip}>{id}
                        <span className={styles.chipName}>{ST_NAMES[id]}</span>
                        {on ? (b?.seats || []).join(",") : "未选"}
                      </div>
                      <div className={styles.sub}>{on ? b?.tier || "" : ""}</div>
                    </div>
                    {i < wfIds.length - 1 ? (
                      <div className={`${styles.link} ${on && selSet.has(wfIds[i + 1]) ? styles.linkOn : ""} ${isDone ? styles.linkFlow : ""}`}><div className={styles.dot} /></div>
                    ) : null}
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      </div>

      {/* 右：验证+沙盘+发布 */}
      <div className={styles.col}>
        <div className={styles.colTitle}>
          <span>🛡 验证门</span>
          <span>{v.passed}/8 {unlock ? <span className={`${styles.badge} ${styles.badgeLive}`}>已解锁</span> : <span className={styles.badge}>锁定</span>}</span>
        </div>
        <div className={styles.ringRow}>
          <div className={styles.ringBox}>
            <svg width="84" height="84">
              <circle cx="42" cy="42" r="36" stroke="#27362e" strokeWidth="8" fill="none" />
              <circle cx="42" cy="42" r="36" stroke={unlock ? "#37e05a" : "#00b900"} strokeWidth="8" fill="none" strokeLinecap="round"
                strokeDasharray="226" strokeDashoffset={ringC} style={{ transition: "stroke-dashoffset .6s" }} />
            </svg>
            <div className={styles.ringNum}>{v.percent}%</div>
          </div>
          <div className={styles.dim} style={{ fontSize: 12 }}>八门全绿解锁发布<br />V1完整·V2能力·V3版本锚·V4存在<br />V5异源·V6可行·V7齐套·V8红线</div>
        </div>
        <div className={styles.gates}>
          {v.gates.map(g => (
            <div key={g.id} className={`${styles.gate} ${g.pass ? styles.gateOk : styles.gateBad}`}>
              <b>{g.pass ? "✅" : "❌"} {g.id} {g.name}</b>
              <div className={styles.gateD}>{g.detail}</div>
            </div>
          ))}
        </div>
        <div className={styles.colTitle} style={{ borderTop: "1px solid #27362e" }}>🎬 沙盘预演</div>
        <div className={styles.quick} style={{ borderTop: "none", paddingTop: 4 }}>
          <button className={styles.qbtn} onClick={() => run("跑沙盘")}>▶ 跑沙盘</button>
          <button className={styles.qbtn} onClick={() => run("生成派发单")}>📄 派发单</button>
          <button className={styles.qbtn} onClick={() => run("资源重编排")}>♻ 重编排</button>
          <button className={styles.qbtn} onClick={() => run("查缺口")}>🔎 查缺口</button>
        </div>
        <div className={`${styles.problems} ${styles.scroll}`}>
          {sim ? (
            <>
              <div className={styles.hint}>📊 K19实测带(D1-D4拟合): 同类批约 <b>{sim.baseline.low_h}~{sim.baseline.high_h}h</b>（拟合{sim.baseline.fit_h}h）｜公式估窗 {sim.window.total_h}h</div>
              {sim.problems.length ? sim.problems.map(p => (
                <div key={p.id} className={`${styles.pb} ${p.level === "red" ? styles.pbRed : styles.pbYellow}`}>
                  <b>{p.level === "red" ? "🔴" : "🟡"} {p.id} {p.title}</b>
                  <div className={styles.pbRef}>出处:{p.ref} · 影响:{p.gate || "预警"}</div>
                  <div className={styles.pbAdv}>→ {p.advice}</div>
                </div>
              )) : <div className={styles.hint}>✅ 无预测问题</div>}
            </>
          ) : <div className={styles.hint}>跑沙盘后显示问题预测（每条带规则出处）</div>}
        </div>
        <div className={styles.pubArea}>
          <button className={`${styles.pubBtn} ${styles.pubDry}`} disabled={!unlock} onClick={() => run("发布")}>🧪 生成发布指令</button>
        </div>
        <div className={`${styles.pubOut} ${styles.scroll}`}>{pubOut ? `发布命令(${buildPublishCmds(st).length}条,复制到容器执行):\n${pubOut}` : "验证100%后解锁——面板版生成multica命令序列并保存台账(可沿袭);真实建单在容器版执行"}</div>
        {manifest ? <div className={`${styles.mf} ${styles.scroll}`}>{manifest}</div> : null}
      </div>
    </div>
  );
}
