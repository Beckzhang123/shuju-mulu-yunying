/**
 * 工作台外壳：按宿主「自动化任务」页面的视觉规格实现的公共版式与控件。
 *
 * 三个面板共用同一套结构与观感：
 *   左列（960px 居中滚动区）= 页头动作 → 筛选 chips → 搜索 → 行列表
 *   右列（47% 固定宽）= 44px 标签条 + 24/28px 滚动详情 + 可选底部操作条
 *
 * 只使用宿主令牌（--dsw-alias-*），明暗主题自动跟随；组件全部用 h() 构造。
 */
const React = require('react');
const { useState } = React;
const { h, cx, fmt: F } = require('./base.cjs');

/* ----------------------------------------------------------- 相对时间 --- */

function when(epoch) {
  const value = Number(epoch);
  if (!Number.isFinite(value) || value <= 0) return '—';
  let diff = Math.floor((Date.now() - value) / 1000);
  if (diff < 0) diff = 0;
  if (diff < 60) return '刚刚';
  if (diff < 3600) return `${Math.floor(diff / 60)} 分钟前`;
  if (diff < 86400) return `${Math.floor(diff / 3600)} 小时前`;
  if (diff < 86400 * 30) return `${Math.floor(diff / 86400)} 天前`;
  const d = new Date(value);
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
}

function dateText(epoch) {
  const value = Number(epoch);
  if (!Number.isFinite(value) || value <= 0) return '—';
  const d = new Date(value);
  const p = (n) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}`;
}

/* ------------------------------------------------------------- 工具 --- */

/**
 * K(...children)：把「用数组传 children / props」的写法收敛成一串带 key 的元素。
 * 面板里常有条件渲染，直接写数组会触发 React 的 key 警告；用 K() 包一层即可。
 */
function K(...children) {
  return children
    .flat(Infinity)
    .filter((child) => child !== null && child !== undefined && child !== false)
    .map((child, index) => (child && child.key == null ? React.cloneElement(child, { key: `k${index}` }) : child));
}

/* ------------------------------------------------------------- 图标 --- */
/* 全部 16×16、stroke 1.4，与宿主图标观感一致（icons.cjs 同参）。 */

function svgFrame(children, extra) {
  return h(
    'svg',
    Object.assign(
      {
        width: 16,
        height: 16,
        viewBox: '0 0 16 16',
        fill: 'none',
        stroke: 'currentColor',
        strokeWidth: 1.4,
        strokeLinecap: 'round',
        strokeLinejoin: 'round',
        'aria-hidden': true,
      },
      extra,
    ),
    children,
  );
}

function ClockIcon() {
  return svgFrame([
    h('circle', { key: 'c', cx: 8, cy: 8, r: 6.2 }),
    h('path', { key: 'h', d: 'M8 4.8V8l2.2 1.4' }),
  ]);
}

function SearchIcon({ size = 14 } = {}) {
  return svgFrame(
    [h('circle', { key: 'c', cx: 6.5, cy: 6.5, r: 4 }), h('path', { key: 'p', d: 'M9.6 9.6 14 14' })],
    { width: size, height: size },
  );
}

function PlusIcon({ size = 13 } = {}) {
  return svgFrame([h('path', { key: 'p', d: 'M8 3.2v9.6M3.2 8h9.6' })], { width: size, height: size });
}

function ChevronIcon({ open = false, size = 12 } = {}) {
  return svgFrame([h('path', { key: 'p', d: open ? 'M3.5 10 8 5.5 12.5 10' : 'M3.5 6 8 10.5 12.5 6' })], {
    width: size,
    height: size,
  });
}

function CloseIcon() {
  return svgFrame([h('path', { key: 'p', d: 'M4 4l8 8M12 4l-8 8' })]);
}

/* ------------------------------------------------------------------ CSS --- */

const CSS = `
.ws-page{display:flex;height:100%;width:100%;min-height:0;background:var(--dsw-alias-bg-base);
  color:var(--dsw-alias-label-primary);font-size:14px;line-height:1.6;}
.ws-page *,.ws-page *::before,.ws-page *::after{box-sizing:border-box;}
.ws-page button{font-family:inherit;}
.ws-pageScroll{flex:1;min-width:0;overflow:auto;scrollbar-width:thin;}
.ws-pageContent{max-width:960px;margin:0 auto;padding:0 clamp(24px,4vw,48px) 48px;min-height:100%;}
.ws-heading{display:flex;align-items:center;justify-content:space-between;gap:16px;padding-top:28px;margin-bottom:24px;}
.ws-heading h1{margin:0;font-size:20px;line-height:28px;font-weight:500;letter-spacing:.2px;}
.ws-headingSub{font-size:12px;color:var(--dsw-alias-label-tertiary);margin-top:2px;}
.ws-headingActions{display:flex;align-items:center;gap:16px;flex:none;}

/* 主操作胶囊按钮（32px 高、13px 字、圆角 16px），右侧可接 32×32 chevron 分裂 */
.ws-primary{display:inline-flex;align-items:center;justify-content:center;gap:6px;height:32px;
  padding:0 16px;border:0;border-radius:16px;background:var(--dsw-alias-button-primary-fill);
  color:var(--dsw-alias-label-on-color);font-size:13px;font-weight:500;line-height:1;cursor:pointer;
  white-space:nowrap;transition:background .12s ease;}
.ws-primary:hover{background:var(--dsw-alias-button-primary-hover);}
.ws-primary:disabled{opacity:.5;cursor:default;}
.ws-primarySplit{display:inline-flex;}
.ws-primarySplit .ws-primary{border-radius:16px 0 0 16px;}
.ws-primarySplitBtn{display:inline-flex;align-items:center;justify-content:center;width:32px;height:32px;
  border:0;border-radius:0 16px 16px 0;border-left:0.5px solid rgba(255,255,255,.35);
  background:var(--dsw-alias-button-primary-fill);color:var(--dsw-alias-label-on-color);cursor:pointer;
  transition:background .12s ease;padding:0;}
.ws-primarySplitBtn:hover{background:var(--dsw-alias-button-primary-hover);}

/* 描边按钮（空态/次操作） */
.ws-outline{display:inline-flex;align-items:center;justify-content:center;gap:6px;height:32px;
  padding:0 16px;border:0.5px solid var(--dsw-alias-border-l3);border-radius:16px;background:transparent;
  color:var(--dsw-alias-label-primary);font-size:13px;font-weight:500;line-height:1;cursor:pointer;
  white-space:nowrap;transition:background .12s ease;}
.ws-outline:hover{background:var(--dsw-alias-interactive-bg-hover);}
.ws-outline:disabled{opacity:.5;cursor:default;}
.ws-outlineDanger{color:var(--dsw-alias-state-error-primary);border-color:var(--dsw-alias-state-error-primary);}
.ws-outlineDanger:hover{background:var(--dsw-alias-interactive-bg-hover-danger,var(--dsw-alias-interactive-bg-hover));}
/* 小号描边按钮：仅用于 SectionTitle 尾部等紧凑位置 */
.ws-outlineSm{height:26px;padding:0 10px;font-size:12px;border-radius:13px;}

/* 筛选 chips：28px 高、圆角 14px、未选 tertiary、选中 hover 填充 */
.ws-chips{display:flex;flex-wrap:wrap;align-items:center;gap:8px 12px;margin-bottom:14px;}
.ws-chip{height:28px;padding:0 10px;border:0;border-radius:14px;background:transparent;
  color:var(--dsw-alias-label-tertiary);font-size:14px;line-height:28px;cursor:pointer;transition:color .1s ease,background .1s ease;}
.ws-chip:hover{color:var(--dsw-alias-label-primary);}
.ws-chip[data-active="true"]{background:var(--dsw-alias-interactive-bg-hover);color:var(--dsw-alias-label-primary);}

/* 搜索行：36px 高、0.5px 描边、圆角 12、focus 边框品牌色 */
.ws-search{display:flex;align-items:center;gap:8px;height:36px;margin-bottom:16px;padding:0 10px;
  border:0.5px solid var(--dsw-alias-border-l3);border-radius:12px;color:var(--dsw-alias-label-tertiary);
  transition:border-color .12s ease;}
.ws-search:hover{border-color:var(--dsw-alias-border-l2);}
.ws-search:focus-within{border-color:var(--dsw-alias-state-business-primary);}
.ws-search input{flex:1;min-width:0;border:0;outline:0;background:transparent;color:var(--dsw-alias-label-primary);
  font-size:14px;font-family:inherit;}
.ws-search input::placeholder{color:var(--dsw-alias-label-tertiary);}
.ws-clear{border:0;background:transparent;color:var(--dsw-alias-label-tertiary);cursor:pointer;padding:2px;display:inline-flex;}

/* 行列表：行 8px 内边距、圆角 12、hover/选中 hover 填充，标题左对齐 14/23/500 */
.ws-list{display:flex;flex-direction:column;gap:2px;}
.ws-row{display:flex;align-items:center;gap:12px;width:100%;padding:8px;border:0;border-radius:12px;
  background:transparent;text-align:left;cursor:pointer;font-family:inherit;transition:background .1s ease;}
.ws-row:hover{background:var(--dsw-alias-interactive-bg-hover);}
.ws-row[data-active="true"]{background:var(--dsw-alias-interactive-bg-hover);}
.ws-rowIcon{flex:none;width:16px;height:20px;display:flex;align-items:center;justify-content:center;
  color:var(--dsw-alias-label-tertiary);}
.ws-rowBody{flex:1;min-width:0;}
.ws-rowTitle{font-size:14px;line-height:23px;font-weight:500;color:var(--dsw-alias-label-primary);
  white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
.ws-rowMeta{display:flex;align-items:center;gap:6px;font-size:13px;line-height:21px;
  color:var(--dsw-alias-label-tertiary);white-space:nowrap;overflow:hidden;}
.ws-meta + .ws-meta::before{content:'·';margin-right:6px;color:var(--dsw-alias-label-tertiary);}
.ws-row[data-dimmed="true"] .ws-rowTitle{color:var(--dsw-alias-label-tertiary);}
.ws-row[data-dimmed="true"] .ws-rowIcon{color:var(--dsw-alias-label-tertiary);opacity:.7;}
.ws-rowEnd{flex:none;display:flex;align-items:center;gap:8px;}

/* 空态：48px 上下内边距、110px 插画、16px 下距描边按钮 */
.ws-empty{display:flex;flex-direction:column;align-items:center;gap:16px;padding:48px 20px;text-align:center;}
.ws-emptyIcon{width:110px;height:110px;color:var(--dsw-alias-label-tertiary);opacity:.55;display:flex;align-items:center;justify-content:center;}
.ws-emptyText{font-size:14px;color:var(--dsw-alias-label-secondary);max-width:360px;}

/* 右详情：47% 固定、左边 0.5px 分隔线、24px 侧边距（≤1100 用 20px） */
.ws-detail{flex:0 0 47%;min-width:0;border-left:0.5px solid var(--dsw-alias-border-l4);
  display:flex;flex-direction:column;min-height:0;--ws-gutter:24px;}
.ws-detailTabs{display:flex;align-items:center;gap:36px;height:44px;padding:0 var(--ws-gutter);flex:none;
  border-bottom:0.5px solid var(--dsw-alias-border-l3);}
.ws-tab{position:relative;height:44px;padding:0 0 13px;margin-bottom:-1px;border:0;background:transparent;
  color:var(--dsw-alias-label-secondary);font-size:13px;line-height:16px;font-weight:500;cursor:pointer;}
.ws-tab:hover{color:var(--dsw-alias-label-primary);}
.ws-tab[data-active="true"]{color:var(--dsw-alias-state-business-primary);}
.ws-tab[data-active="true"]::after{content:'';position:absolute;left:0;right:0;bottom:0;height:2px;
  border-radius:2px;background:var(--dsw-alias-state-business-primary);}
.ws-detailClose{margin-left:auto;width:28px;height:28px;flex:none;display:flex;align-items:center;justify-content:center;
  border:0;border-radius:8px;background:transparent;color:var(--dsw-alias-label-secondary);cursor:pointer;}
.ws-detailClose:hover{background:var(--dsw-alias-interactive-bg-hover);color:var(--dsw-alias-label-primary);}
.ws-detailScroll{flex:1;min-height:0;overflow:auto;padding:24px var(--ws-gutter) 28px;scrollbar-width:thin;}
.ws-detailTitle{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:0 0 16px;font-size:20px;
  line-height:28px;font-weight:500;min-width:0;}
.ws-detailTitle .ws-titleText{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;}
.ws-sectionTitle{display:flex;align-items:center;justify-content:space-between;gap:8px;margin:20px 0 10px;
  font-size:13px;font-weight:500;color:var(--dsw-alias-label-primary);}
.ws-sectionTitle:first-child{margin-top:0;}

/* 字段组：0.5px 描边、圆角 16、12px 内边距；行 48px 最小高、末行无分隔 */
.ws-fieldGroup{border:0.5px solid var(--dsw-alias-border-l3);border-radius:16px;padding:0 12px;}
.ws-fieldGroup + .ws-fieldGroup{margin-top:16px;}
.ws-fieldRow{display:flex;align-items:center;justify-content:space-between;gap:12px;width:100%;min-height:48px;
  margin:0;padding:0;border:0;border-bottom:0.5px solid var(--dsw-alias-border-l3);background:transparent;
  text-align:left;font-family:inherit;color:inherit;}
.ws-fieldRow:last-child{border-bottom:0;}
.ws-fieldLabel{flex:none;font-size:14px;color:var(--dsw-alias-label-primary);}
.ws-fieldBody{display:flex;align-items:center;justify-content:flex-end;gap:8px;min-width:0;flex:1;}
.ws-valueFace{display:inline-flex;align-items:center;min-height:32px;padding:0 8px;border-radius:18px;
  font-size:13px;line-height:1.4;color:var(--dsw-alias-label-primary);max-width:100%;}
.ws-fieldBody:hover .ws-valueFace{background:var(--dsw-alias-interactive-bg-hover);}
.ws-valueMain{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;}

/* 就地编辑行：点击整行进入编辑；单击 Enter / 失焦提交，Esc 取消 */
.ws-inlineRow{cursor:pointer;}
.ws-inlinePlaceholder{font-size:13px;color:var(--dsw-alias-label-tertiary);padding:0 8px;}
.ws-inlineInput{width:100%;max-width:240px;height:32px;padding:0 10px;border:0.5px solid var(--dsw-alias-border-l3);
  border-radius:16px;background:var(--dsw-alias-bg-base);color:var(--dsw-alias-label-primary);font:inherit;
  font-size:13px;outline:0;transition:border-color .12s ease;}
.ws-inlineInput:focus{border-color:var(--dsw-alias-state-business-primary);}
.ws-inlineArea{width:100%;min-height:56px;padding:8px 10px;border:0.5px solid var(--dsw-alias-border-l3);
  border-radius:12px;background:var(--dsw-alias-bg-base);color:var(--dsw-alias-label-primary);font:inherit;
  font-size:13px;line-height:22px;outline:0;resize:vertical;transition:border-color .12s ease;}
.ws-inlineArea:focus{border-color:var(--dsw-alias-state-business-primary);}

/* 可编辑输入（字段行内） */
.ws-input{height:32px;min-width:0;max-width:240px;padding:0 10px;border:0.5px solid var(--dsw-alias-border-l3);
  border-radius:16px;background:var(--dsw-alias-bg-base);color:var(--dsw-alias-label-primary);font-size:13px;
  outline:0;font-family:inherit;transition:border-color .12s ease;}
.ws-input:hover{border-color:var(--dsw-alias-border-l2);}
.ws-input:focus{border-color:var(--dsw-alias-state-business-primary);}
.ws-select{height:32px;max-width:200px;padding:0 22px 0 10px;border:0.5px solid var(--dsw-alias-border-l3);
  border-radius:16px;background:var(--dsw-alias-bg-base);color:var(--dsw-alias-label-primary);font-size:13px;
  outline:0;font-family:inherit;cursor:pointer;}

/* 指令/长文本编辑框：112px 静止高、圆角 16、14/24 */
.ws-instruction{display:block;width:100%;min-height:112px;max-height:220px;margin:0;padding:12px;
  border:0.5px solid var(--dsw-alias-border-l3);border-radius:16px;background:var(--dsw-alias-bg-base);
  color:var(--dsw-alias-label-primary);font-size:14px;line-height:24px;font-family:inherit;outline:0;
  resize:vertical;transition:border-color .12s ease;}
.ws-instruction:hover{border-color:var(--dsw-alias-border-l2);}
.ws-instruction:focus{border-color:var(--dsw-alias-state-business-primary);}

/* 状态徽标：胶囊、小一号、按状态取色 */
.ws-badge{display:inline-flex;align-items:center;gap:5px;height:20px;padding:0 9px;border-radius:10px;
  font-size:12px;line-height:1;white-space:nowrap;}
.ws-badgeDot{width:6px;height:6px;border-radius:50%;flex:none;}
.ws-badgeNeutral{background:var(--dsw-alias-interactive-bg-hover);color:var(--dsw-alias-label-secondary);}
.ws-badgeOk{background:var(--dsw-alias-state-success-primary);color:var(--dsw-alias-label-on-color);}
.ws-badgeInfo{background:var(--dsw-alias-state-business-primary);color:var(--dsw-alias-label-on-color);}
.ws-badgeWarn{background:var(--dsw-alias-state-warn-primary);color:var(--dsw-alias-label-on-color);}
.ws-badgeErr{background:var(--dsw-alias-state-error-primary);color:var(--dsw-alias-label-on-color);}
.ws-badgeGhost{border:0.5px solid var(--dsw-alias-border-l3);color:var(--dsw-alias-label-secondary);background:transparent;}

/* 底部操作条：20px 上下内边距、上 0.5px 分隔 */
.ws-saveFooter{display:flex;align-items:center;justify-content:space-between;gap:8px;flex:none;
  padding:20px var(--ws-gutter);border-top:0.5px solid var(--dsw-alias-border-l4);}
.ws-saveSide{display:flex;align-items:center;gap:8px;min-width:0;}
.ws-saveNotice{flex:1;min-width:0;overflow:hidden;color:var(--dsw-alias-label-tertiary);font-size:12px;
  text-overflow:ellipsis;white-space:nowrap;}
.ws-saveFooter .ws-primary,.ws-saveFooter .ws-outline{height:32px;font-size:13px;}

/* toast：居中底部浮层 */
.ws-toastWrap{position:fixed;bottom:22px;left:50%;transform:translateX(-50%);z-index:500;display:flex;
  flex-direction:column;gap:6px;align-items:center;}
.ws-toast{background:var(--dsw-alias-bg-overlay);border:0.5px solid var(--dsw-alias-border-l1);border-radius:8px;
  padding:7px 14px;font-size:12.5px;color:var(--dsw-alias-label-primary);box-shadow:0 8px 28px rgba(0,0,0,.24);}

/* 时间线：左侧 16×20 时钟列 + 0.5px 竖线（左 15.75px） */
.ws-timeline{position:relative;display:flex;flex-direction:column;gap:0;}
.ws-tlRow{position:relative;display:flex;align-items:flex-start;gap:12px;padding-bottom:16px;}
.ws-tlRow:last-child{padding-bottom:0;}
.ws-tlIcon{flex:none;width:16px;height:20px;display:flex;align-items:center;justify-content:center;
  color:var(--dsw-alias-label-tertiary);background:var(--dsw-alias-bg-base);}
.ws-tlRow:not(:last-child) .ws-tlIcon::after{content:'';position:absolute;left:15.75px;top:20px;bottom:-4px;
  width:0.5px;background:var(--dsw-alias-border-l3);}
.ws-tlText{font-size:14px;line-height:23px;color:var(--dsw-alias-label-primary);min-width:0;}
.ws-tlTime{font-size:12px;line-height:20px;color:var(--dsw-alias-label-tertiary);}
.ws-tlBody{flex:1;min-width:0;}

/* 确认 / 表单对话框 */
.ws-confirmBackdrop{position:fixed;inset:0;z-index:400;display:flex;align-items:center;justify-content:center;
  background:color-mix(in srgb,var(--dsw-static-neutral-bluish-1000,black) 40%,transparent);}
.ws-confirm{width:min(420px,calc(100vw - 48px));max-height:calc(100dvh - 48px);display:flex;flex-direction:column;
  background:var(--dsw-alias-bg-layer-1);border:0.5px solid var(--dsw-alias-border-l2);border-radius:16px;
  box-shadow:0 16px 48px rgba(0,0,0,.18);}
.ws-confirmBody{min-height:0;overflow:auto;padding:24px;}
.ws-confirmTitle{margin:0 0 8px;font-size:16px;font-weight:500;}
.ws-confirmMsg{margin:0;font-size:14px;line-height:22px;color:var(--dsw-alias-label-secondary);
  white-space:pre-wrap;overflow-wrap:anywhere;}
.ws-confirmFooter{display:flex;justify-content:flex-end;gap:8px;flex-shrink:0;padding:0 24px 20px;}
.ws-confirmFooter .ws-outline{height:32px;font-size:13px;}

/* 表单对话框：比确认框宽，头/体/脚三段，体部滚动 */
.ws-dialog{width:min(560px,calc(100vw - 48px));max-height:calc(100dvh - 48px);display:flex;flex-direction:column;
  background:var(--dsw-alias-bg-layer-1);border:0.5px solid var(--dsw-alias-border-l2);border-radius:16px;
  box-shadow:0 16px 48px rgba(0,0,0,.18);}
.ws-dialogHead{flex:none;padding:24px 24px 8px;}
.ws-dialogTitle{margin:0;font-size:16px;line-height:24px;font-weight:500;color:var(--dsw-alias-label-primary);}
.ws-dialogSubtitle{margin:6px 0 0;font-size:12px;line-height:20px;color:var(--dsw-alias-label-tertiary);}
.ws-dialogBody{min-height:0;overflow:auto;padding:12px 24px 20px;scrollbar-width:thin;}
.ws-dialogBody .ws-fieldGroup + .ws-fieldGroup{margin-top:12px;}
.ws-dialogBody .ws-sectionTitle{margin:16px 0 8px;}
.ws-dialogBody .ws-instruction{min-height:88px;max-height:180px;}
.ws-dialogFoot{display:flex;align-items:center;gap:8px;flex:none;padding:0 24px 20px;}
.ws-dialogNotice{flex:1;min-width:0;overflow:hidden;color:var(--dsw-alias-label-tertiary);font-size:12px;
  text-overflow:ellipsis;white-space:nowrap;}
.ws-dialogFoot .ws-primary,.ws-dialogFoot .ws-outline{height:32px;font-size:13px;}

@media (max-width:1100px){.ws-detail{--ws-gutter:20px;}}
@media (max-width:760px){
  .ws-page{flex-direction:column;}
  .ws-pageScroll{flex:0 0 auto;max-height:46vh;}
  .ws-detail{flex:1 1 auto;border-left:0;border-top:0.5px solid var(--dsw-alias-border-l4);}
}
`;

function Style() {
  return h('style', { 'data-ws': 'style' }, CSS);
}

/* ---------------------------------------------------------------- 布局 --- */

function Page({ children }) {
  return h('div', { className: 'ws-page' }, h(Style), children);
}

function PageScroll({ children }) {
  return h('div', { className: 'ws-pageScroll' }, children);
}

function PageContent({ children, style }) {
  return h('div', { className: 'ws-pageContent', style }, children);
}

function PageHeading({ title, subtitle, actions, children }) {
  return h(
    'div',
    { className: 'ws-heading' },
    h(
      'div',
      { style: { minWidth: 0 } },
      K(h('h1', null, title), subtitle ? h('div', { className: 'ws-headingSub' }, subtitle) : null, children),
    ),
    actions ? h('div', { className: 'ws-headingActions' }, Array.isArray(actions) ? K(...actions) : actions) : null,
  );
}

function PrimaryButton(props) {
  const { children, ...rest } = props;
  return h('button', Object.assign({ type: 'button', className: 'ws-primary' }, rest), children);
}

function SplitPrimary({ label, onPrimary, menu, disabled }) {
  return h(
    'div',
    { className: 'ws-primarySplit' },
    h('button', { type: 'button', className: 'ws-primary', onClick: onPrimary, disabled }, label),
    menu
      ? h('button', { type: 'button', className: 'ws-primarySplitBtn', onClick: menu, 'aria-label': '更多操作' },
          h(ChevronIcon, { open: false }))
      : null,
  );
}

function OutlineButton(props) {
  const { children, danger, size, ...rest } = props;
  return h(
    'button',
    Object.assign(
      { type: 'button', className: cx('ws-outline', danger && 'ws-outlineDanger', size === 'sm' && 'ws-outlineSm') },
      rest,
    ),
    children,
  );
}

/* ------------------------------------------------------------- 筛选区 --- */

/**
 * ChipBar：一组或多组筛选 chips。
 *  groups: [{ id, label }, ...]                 —— 单选组（组间用 gap 12px）
 *  value: 当前选中 id，onChange(next)
 */
function ChipBar({ groups, value, onChange }) {
  return h(
    'div',
    { className: 'ws-chips' },
    groups.map((chip) =>
      h(
        'button',
        {
          key: chip.id,
          type: 'button',
          className: 'ws-chip',
          'data-active': value === chip.id,
          'aria-pressed': value === chip.id,
          onClick: () => onChange(chip.id),
        },
        chip.label,
      ),
    ),
  );
}

function SearchTools({ value, onChange, placeholder = '搜索', children }) {
  return h(
    'div',
    { className: 'ws-search' },
    h(SearchIcon),
    h('input', {
      value,
      placeholder,
      onChange: (event) => onChange(event.target.value),
      'aria-label': placeholder,
    }),
    value ? h('button', { type: 'button', className: 'ws-clear', onClick: () => onChange(''), 'aria-label': '清除' }, h(CloseIcon)) : null,
    children,
  );
}

/* -------------------------------------------------------------- 列表 --- */

function Meta({ items }) {
  if (!items || !items.length) return null;
  return h(
    'div',
    { className: 'ws-rowMeta' },
    items.filter((item) => item !== null && item !== undefined && String(item) !== '').map((item, index) =>
      h('span', { key: index, className: 'ws-meta' }, item)),
  );
}

/**
 * RowList：行列表。row: { key, icon, title, meta: [], end, dimmed, active, onClick }
 */
function RowList({ rows, empty, emptyIcon, emptyActionLabel = '新建', onEmptyAction }) {
  if (!rows.length) {
    return h(
      'div',
      { className: 'ws-empty' },
      h('div', { className: 'ws-emptyIcon' }, emptyIcon || h(ClockIcon)),
      empty ? h('div', { className: 'ws-emptyText' }, empty) : null,
      onEmptyAction ? h(OutlineButton, { onClick: onEmptyAction }, emptyActionLabel) : null,
    );
  }
  return h(
    'div',
    { className: 'ws-list' },
    rows.map((row) =>
      h(
        'button',
        {
          key: row.key,
          type: 'button',
          className: 'ws-row',
          'data-active': row.active || undefined,
          'data-dimmed': row.dimmed || undefined,
          onClick: row.onClick,
        },
        h('span', { className: 'ws-rowIcon' }, row.icon || h(ClockIcon)),
        h('span', { className: 'ws-rowBody' }, h('span', { className: 'ws-rowTitle' }, row.title), h(Meta, { items: row.meta })),
        row.end ? h('span', { className: 'ws-rowEnd' }, row.end) : null,
      ),
    ),
  );
}

/* ------------------------------------------------------------- 详情 --- */

function Detail({ tabs, active, onTab, onClose, children, footer }) {
  const hasTabs = Boolean(tabs && tabs.length);

  function onTabKeyDown(event, index) {
    if (!tabs || tabs.length < 2) return;
    if (event.key !== 'ArrowLeft' && event.key !== 'ArrowRight') return;
    event.preventDefault();
    let next = index;
    if (event.key === 'ArrowRight') next = (index + 1) % tabs.length;
    else next = (index - 1 + tabs.length) % tabs.length;
    if (onTab) onTab(tabs[next].id);
    // 尝试把焦点移到相邻页签（无 DOM 环境静默失败）
    try {
      const root = event.currentTarget && event.currentTarget.parentElement;
      if (root && root.querySelectorAll) {
        const nodes = Array.prototype.slice.call(root.querySelectorAll('[role="tab"]'));
        if (nodes[next] && typeof nodes[next].focus === 'function') nodes[next].focus();
      }
    } catch (_) {
      /* noop */
    }
  }

  return h(
    'div',
    { className: 'ws-detail' },
    h(
      'div',
      { className: 'ws-detailTabs', role: hasTabs ? 'tablist' : undefined },
      hasTabs
        ? tabs.map((tab, index) =>
            h(
              'button',
              {
                key: tab.id,
                type: 'button',
                role: 'tab',
                'aria-selected': active === tab.id,
                tabIndex: active === tab.id ? 0 : -1,
                className: 'ws-tab',
                'data-active': active === tab.id,
                onClick: () => onTab && onTab(tab.id),
                onKeyDown: (event) => onTabKeyDown(event, index),
              },
              tab.label,
            ),
          )
        : null,
      onClose
        ? h(
            'button',
            { key: 'close', type: 'button', className: 'ws-detailClose', 'aria-label': '关闭详情', onClick: onClose },
            h(CloseIcon),
          )
        : null,
    ),
    h('div', { className: 'ws-detailScroll' }, children),
    footer,
  );
}

function DetailTitle({ title, children }) {
  return h(
    'h2',
    { className: 'ws-detailTitle' },
    h('span', { className: 'ws-titleText' }, title),
    children,
  );
}

function SectionTitle({ children, end }) {
  return h('div', { className: 'ws-sectionTitle' }, h('span', null, children), end || null);
}

function FieldGroup({ children }) {
  return h('div', { className: 'ws-fieldGroup' }, children);
}

function FieldRow({ label, children, onClick }) {
  return h(
    'button',
    { type: 'button', className: 'ws-fieldRow', onClick, style: onClick ? { cursor: 'pointer' } : undefined },
    h('span', { className: 'ws-fieldLabel' }, label),
    h('span', { className: 'ws-fieldBody' }, children),
  );
}

function ValueFace({ children, title }) {
  return h('span', { className: 'ws-valueFace', title }, h('span', { className: 'ws-valueMain' }, children));
}

function Badge({ tone = 'neutral', children, dot }) {
  return h(
    'span',
    { className: cx('ws-badge', `ws-badge${tone[0].toUpperCase()}${tone.slice(1)}`) },
    dot ? h('span', { className: 'ws-badgeDot', style: { background: 'currentColor' } }) : null,
    children,
  );
}

function Instruction(props) {
  return h('textarea', Object.assign({ className: 'ws-instruction' }, props));
}

function SaveFooter({ left, right, notice }) {
  return h(
    'div',
    { className: 'ws-saveFooter' },
    h('div', { className: 'ws-saveSide' }, Array.isArray(left) ? K(...left) : left),
    notice ? h('span', { className: 'ws-saveNotice' }, notice) : null,
    h('div', { className: 'ws-saveSide' }, Array.isArray(right) ? K(...right) : right),
  );
}

/* ------------------------------------------------------------- 时间线 --- */

function TimeLine({ records }) {
  return h(
    'div',
    { className: 'ws-timeline' },
    records.map((record, index) =>
      h(
        'div',
        { key: `${index}-${record.text}`, className: 'ws-tlRow' },
        h('span', { className: 'ws-tlIcon' }, h(ClockIcon)),
        h(
          'div',
          { className: 'ws-tlBody' },
          h('div', { className: 'ws-tlText' }, record.text),
          record.time ? h('div', { className: 'ws-tlTime' }, record.time) : null,
        ),
      ),
    ),
  );
}

/* ------------------------------------------------------- 就地编辑行 --- */

/**
 * InlineEditRow：点击整行进入编辑；单行 Enter / 失焦提交，多行失焦提交，Esc 取消。
 * props: { label, value, placeholder, multiline, onSave }
 */
function InlineEditRow({ label, value, placeholder = '未填写', multiline, onSave }) {
  const current = value === null || value === undefined ? '' : String(value);
  const [editing, setEditing] = useState(false);
  const [draft, setDraft] = useState('');

  if (!editing) {
    return h(
      'button',
      {
        type: 'button',
        className: 'ws-fieldRow ws-inlineRow',
        onClick: () => {
          setDraft(current);
          setEditing(true);
        },
      },
      h('span', { className: 'ws-fieldLabel' }, label),
      h(
        'span',
        { className: 'ws-fieldBody' },
        current ? h(ValueFace, null, current) : h('span', { className: 'ws-inlinePlaceholder' }, placeholder),
      ),
    );
  }

  const finish = (commit) => {
    setEditing(false);
    if (commit && draft !== current) onSave(draft);
  };
  const control = multiline
    ? h('textarea', {
        className: 'ws-inlineArea',
        rows: 2,
        autoFocus: true,
        value: draft,
        placeholder,
        onChange: (event) => setDraft(event.target.value),
        onBlur: () => finish(true),
        onKeyDown: (event) => {
          if (event.key === 'Escape') {
            event.preventDefault();
            finish(false);
          }
        },
      })
    : h('input', {
        className: 'ws-inlineInput',
        autoFocus: true,
        value: draft,
        placeholder,
        onChange: (event) => setDraft(event.target.value),
        onBlur: () => finish(true),
        onKeyDown: (event) => {
          if (event.key === 'Enter') {
            event.preventDefault();
            finish(true);
          }
          if (event.key === 'Escape') {
            event.preventDefault();
            finish(false);
          }
        },
      });

  return h(
    'div',
    { className: 'ws-fieldRow' },
    h('span', { className: 'ws-fieldLabel' }, label),
    h('span', { className: 'ws-fieldBody' }, control),
  );
}

/* ---------------------------------------------------------- 确认弹窗 --- */

function ConfirmDialog({ open, title, message, confirmText = '确认', danger, onConfirm, onCancel }) {
  if (!open) return null;
  return h(
    'div',
    { className: 'ws-confirmBackdrop', onMouseDown: (event) => event.target === event.currentTarget && onCancel && onCancel() },
    h(
      'div',
      { className: 'ws-confirm', role: 'dialog', 'aria-modal': true },
      h('div', { className: 'ws-confirmBody' }, h('h3', { className: 'ws-confirmTitle' }, title),
        message ? h('p', { className: 'ws-confirmMsg' }, message) : null),
      h(
        'div',
        { className: 'ws-confirmFooter' },
        h(OutlineButton, { onClick: onCancel }, '取消'),
        h(OutlineButton, { danger, onClick: onConfirm }, confirmText),
      ),
    ),
  );
}

function FormDialog({ open, title, subtitle, notice, confirmText = '创建', confirmDisabled, children, onConfirm, onCancel }) {
  const rootRef = React.useRef(null);

  React.useEffect(() => {
    if (!open || !rootRef.current) return;
    try {
      const first = rootRef.current.querySelector('input, textarea, select, button');
      if (first && typeof first.focus === 'function') first.focus();
    } catch (_) {
      /* noop */
    }
  }, [open]);

  if (!open) return null;
  return h(
    'div',
    {
      ref: rootRef,
      className: 'ws-confirmBackdrop',
      onMouseDown: (event) => event.target === event.currentTarget && onCancel && onCancel(),
      onKeyDown: (event) => {
        // Tab 焦点圈定：在对话框内循环
        if (event.key !== 'Tab' || !rootRef.current) return;
        try {
          const nodes = Array.prototype.slice.call(rootRef.current.querySelectorAll('input, textarea, select, button:not([disabled]), [tabindex]:not([tabindex="-1"])'));
          if (!nodes.length) return;
          const firstNode = nodes[0];
          const lastNode = nodes[nodes.length - 1];
          if (event.shiftKey && document.activeElement === firstNode) {
            event.preventDefault();
            lastNode.focus();
          } else if (!event.shiftKey && document.activeElement === lastNode) {
            event.preventDefault();
            firstNode.focus();
          }
        } catch (_) {
          /* noop */
        }
      },
    },
    h(
      'div',
      { className: 'ws-dialog', role: 'dialog', 'aria-modal': true, 'aria-label': title },
      h(
        'div',
        { className: 'ws-dialogHead' },
        h('h3', { className: 'ws-dialogTitle' }, title),
        subtitle ? h('p', { className: 'ws-dialogSubtitle' }, subtitle) : null,
      ),
      h('div', { className: 'ws-dialogBody' }, children),
      h(
        'div',
        { className: 'ws-dialogFoot' },
        notice ? h('span', { className: 'ws-dialogNotice' }, notice) : h('span', { className: 'ws-dialogNotice' }),
        h(OutlineButton, { onClick: onCancel }, '取消'),
        h(PrimaryButton, { onClick: onConfirm, disabled: confirmDisabled }, confirmText),
      ),
    ),
  );
}

module.exports = {
  when,
  dateText,
  fmt: F,
  cx,
  K,
  CSS,
  ClockIcon,
  SearchIcon,
  PlusIcon,
  ChevronIcon,
  CloseIcon,
  Page,
  PageScroll,
  PageContent,
  PageHeading,
  PrimaryButton,
  SplitPrimary,
  OutlineButton,
  ChipBar,
  SearchTools,
  Meta,
  RowList,
  Detail,
  DetailTitle,
  SectionTitle,
  FieldGroup,
  FieldRow,
  InlineEditRow,
  ValueFace,
  Badge,
  Instruction,
  SaveFooter,
  TimeLine,
  ConfirmDialog,
  FormDialog,
};