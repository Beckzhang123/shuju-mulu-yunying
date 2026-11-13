// src/panels/console.tsx
import { useState as useState9 } from "react";

// src/libs/platform.module.css
var platform_default = {
  app: "platform_app",
  topbar: "platform_topbar",
  brand: "platform_brand",
  topdim: "platform_topdim",
  topRight: "platform_topRight",
  pill: "platform_pill",
  mainBody: "platform_mainBody",
  nav: "platform_nav",
  navSub: "platform_navSub",
  navItem: "platform_navItem",
  navItemActive: "platform_navItemActive",
  navIcon: "platform_navIcon",
  main: "platform_main",
  card: "platform_card",
  cardTitle: "platform_cardTitle",
  dim: "platform_dim",
  grid: "platform_grid",
  row: "platform_row",
  tag: "platform_tag",
  tagY: "platform_tagY",
  tagR: "platform_tagR",
  tagC: "platform_tagC",
  stateBadge: "platform_stateBadge",
  confBadge: "platform_confBadge",
  dotC: "platform_dotC",
  dashGrid: "platform_dashGrid",
  factors: "platform_factors",
  factor: "platform_factor",
  f: "platform_f",
  redf: "platform_redf",
  healthRow: "platform_healthRow",
  health: "platform_health",
  v: "platform_v",
  bad: "platform_bad",
  board: "platform_board",
  stateCell: "platform_stateCell",
  n: "platform_n",
  s: "platform_s",
  triBar: "platform_triBar",
  triLegend: "platform_triLegend",
  fmRow: "platform_fmRow",
  tcWrap: "platform_tcWrap",
  taskItem: "platform_taskItem",
  taskItemActive: "platform_taskItemActive",
  progressOuter: "platform_progressOuter",
  progressInner: "platform_progressInner",
  assemblyTbl: "platform_assemblyTbl",
  cliRow: "platform_cliRow",
  code0: "platform_code0",
  code1: "platform_code1",
  code2: "platform_code2",
  code3: "platform_code3",
  stopReport: "platform_stopReport",
  orcGrid: "platform_orcGrid",
  laneRow: "platform_laneRow",
  laneLabel: "platform_laneLabel",
  laneBody: "platform_laneBody",
  laneNode: "platform_laneNode",
  laneNodeHot: "platform_laneNodeHot",
  selWarn: "platform_selWarn",
  resGrid: "platform_resGrid",
  groupItem: "platform_groupItem",
  groupItemActive: "platform_groupItemActive",
  seatCard: "platform_seatCard",
  skillCard: "platform_skillCard",
  kv: "platform_kv",
  boundary: "platform_boundary",
  domTile: "platform_domTile",
  domTileActive: "platform_domTileActive",
  fiveEl: "platform_fiveEl",
  kTable: "platform_kTable",
  layerPill: "platform_layerPill",
  tabs: "platform_tabs",
  tab: "platform_tab",
  tabActive: "platform_tabActive",
  inputRow: "platform_inputRow",
  inp: "platform_inp",
  qbtn: "platform_qbtn",
  qbtnOn: "platform_qbtnOn",
  palette: "platform_palette",
  palItem: "platform_palItem",
  palPick: "platform_palPick",
  palUsed: "platform_palUsed",
  canvas: "platform_canvas",
  canvasEmpty: "platform_canvasEmpty",
  stCard: "platform_stCard",
  stHead: "platform_stHead",
  slotRow: "platform_slotRow",
  slot: "platform_slot",
  slotHot: "platform_slotHot",
  slotReady: "platform_slotReady",
  slotPulse: "platform_slotPulse",
  chipB: "platform_chipB",
  xbtn: "platform_xbtn",
  attachBanner: "platform_attachBanner",
  undoBtn: "platform_undoBtn",
  todoItem: "platform_todoItem",
  imCard: "platform_imCard",
  scroll: "platform_scroll",
  modalMask: "platform_modalMask",
  modal: "platform_modal",
  modalHead: "platform_modalHead",
  modalBody: "platform_modalBody",
  modalFoot: "platform_modalFoot",
  formRow: "platform_formRow",
  formLabel: "platform_formLabel",
  formInp: "platform_formInp",
  formSel: "platform_formSel",
  formTa: "platform_formTa",
  chipSel: "platform_chipSel",
  chipOpt: "platform_chipOpt",
  chipOptOn: "platform_chipOptOn",
  miniBtn: "platform_miniBtn",
  miniPrimary: "platform_miniPrimary",
  miniGhost: "platform_miniGhost",
  treeNode: "platform_treeNode",
  treeRow: "platform_treeRow",
  treeRowOn: "platform_treeRowOn",
  treeCount: "platform_treeCount",
  treeKids: "platform_treeKids",
  editBtn: "platform_editBtn",
  customBadge: "platform_customBadge",
  overrideBadge: "platform_overrideBadge",
  cpWrap: "platform_cpWrap",
  cpHead: "platform_cpHead",
  cpBadge: "platform_cpBadge",
  cpModeBtn: "platform_cpModeBtn",
  cpModeOn: "platform_cpModeOn",
  cpCfg: "platform_cpCfg",
  cpCtx: "platform_cpCtx",
  cpCardBox: "platform_cpCardBox",
  cpCard: "platform_cpCard",
  cpMsgs: "platform_cpMsgs",
  cpUser: "platform_cpUser",
  cpAI: "platform_cpAI",
  cpSys: "platform_cpSys",
  cpRun: "platform_cpRun",
  cpDiff: "platform_cpDiff",
  cpChip: "platform_cpChip",
  cpLedger: "platform_cpLedger",
  cpInputRow: "platform_cpInputRow",
  cpInp: "platform_cpInp",
  cpSend: "platform_cpSend"
};

// src/views/Dashboard.tsx
import { useEffect, useState } from "react";

// src/libs/elements.ts
var SEATS = [
  { id: "catalog-lead", name: "\u6B63\u961F\u957F\xB7\u5224\u5B9A\u9762\u603B\u63A7", role: "\u6307\u6325", tier: "\u91CD", model: "Qwen3.5-122B-A10B", skills: ["system-architecture-design", "scope-diff-tagger", "decision-card", "mention-instant-reply"] },
  { id: "architect", name: "\u526F\u961F\u957F\u2460\xB7\u6267\u884C\u9762", role: "\u6307\u6325", tier: "\u91CD", model: "Qwen3.5-122B-A10B", skills: ["system-architecture-design", "decision-card"] },
  { id: "vice-lead-quality", name: "\u526F\u961F\u957F\u2461\xB7\u8D28\u91CF\u4FEE\u590D\u9762", role: "\u6307\u6325", tier: "\u4E2D", model: "Qwen3.6-35B-A3B", skills: [] },
  { id: "table-profiler", name: "\u5DE5\u5E8F\u4E13\u5458\xB7\u753B\u50CF", role: "\u4E13\u5458", tier: "\u4E2D", model: "Qwen3.6-35B-A3B", skills: ["table-profile"] },
  { id: "meta-completer", name: "\u5DE5\u5E8F\u4E13\u5458\xB7\u8865\u5168", role: "\u4E13\u5458", tier: "\u4E2D", model: "Qwen3.6-35B-A3B", skills: ["metadata-completion"] },
  { id: "object-matcher", name: "\u5DE5\u5E8F\u4E13\u5458\xB7\u5224\u5B9A", role: "\u4E13\u5458", tier: "\u91CD", model: "Qwen3.5-122B-A10B", skills: ["business-object-identification", "semantic-catalog-match"] },
  { id: "logic-modeler", name: "\u5DE5\u5E8F\u4E13\u5458\xB7\u5EFA\u6A21", role: "\u4E13\u5458", tier: "\u4E2D", model: "Qwen3.6-35B-A3B", skills: ["l4-merge"] },
  { id: "mount-matcher", name: "\u5DE5\u5E8F\u4E13\u5458\xB7\u6302\u8F7D", role: "\u4E13\u5458", tier: "\u4E2D", model: "Qwen3.6-35B-A3B", skills: ["catalog-mount", "human-adjudication-list"] },
  { id: "template-formatter", name: "\u5DE5\u5E8F\u4E13\u5458\xB7\u586B\u8868", role: "\u4E13\u5458", tier: "\u4E2D", model: "Qwen3.6-35B-A3B", skills: ["bdc-template-filling"] },
  { id: "qc-auditor", name: "\u8D28\u68C0\u5458\u2460\xB7\u9996\u5E2D", role: "\u8D28\u68C0", tier: "\u91CD", model: "Qwen3.5-122B-A10B", skills: ["bdc-official-rules-digest", "scope-diff-tagger"] },
  { id: "qc-2", name: "\u8D28\u68C0\u5458\u2461\xB7\u4EA4\u53C9", role: "\u8D28\u68C0", tier: "\u7701", model: "Qwen3.8-27B", skills: ["bdc-official-rules-digest", "scope-diff-tagger"] },
  { id: "fix-runner", name: "\u4FEE\u7406\u5DE5\u2460", role: "\u4FEE\u590D", tier: "\u7701", model: "Qwen3.8-27B", skills: [] },
  { id: "fix-runner-2", name: "\u4FEE\u7406\u5DE5\u2461", role: "\u4FEE\u590D", tier: "\u7701", model: "Qwen3.8-27B", skills: [] },
  { id: "flex-executor-2", name: "\u673A\u52A8\u5E2D\u2461", role: "\u673A\u52A8", tier: "\u7701", model: "Qwen3.8-27B", skills: [] },
  { id: "Mika", name: "\u524D\u53F0\u5E55\u50DA\u957F", role: "\u524D\u53F0", tier: "\u91CD", model: "Qwen3.5-122B-A10B", skills: ["mention-instant-reply"] }
];
var MODELS = [
  { id: "Qwen3.5-122B-A10B", tier: "\u91CD", use: "\u5224\u5B9A/\u6307\u6325/\u8D28\u68C0" },
  { id: "Qwen3-235B-A22B-2507", tier: "\u91CD\u65D7\u8230", use: "\u7EAF\u6DF1\u5EA6\u63A8\u7406" },
  { id: "Qwen3.6-35B-A3B", tier: "\u4E2D", use: "\u91CF\u4EA7\u5E76\u53D110" },
  { id: "Qwen3.8-27B", tier: "\u7701", use: "\u7CBE\u786E\u6267\u884C/\u4EA4\u53C9\u7EC8\u68C0" },
  { id: "Qwen2.5-32B-Instruct", tier: "\u4E2D\u7A33\u5065", use: "\u6279\u91CF\u753B\u50CF/\u89C4\u5219\u6267\u884C" },
  { id: "Qwen2.5-VL-32B-AWQ", tier: "\u89C6\u89C9", use: "\u622A\u56FE\u6838\u9A8C" },
  { id: "Qwen3-Embedding-0.6B", tier: "\u975E\u5BF9\u8BDD", use: "S3\u5411\u91CF\u7D22\u5F15" },
  { id: "Qwen3-Reranker-0.6B", tier: "\u975E\u5BF9\u8BDD", use: "S3\u53EC\u56DE\u7CBE\u6392" },
  { id: "StartLux-Decision-v1.1", tier: "\u88C1\u5B9A\u8BD5\u70B9", use: "\u88C1\u5B9A\u5361\u9884\u7B5B" }
];
var SKILLS = [
  { id: "table-profile", name: "\u8868\u753B\u50CF", station: ["S0", "S2"], out: "\u5341\u5217\u753B\u50CF" },
  { id: "metadata-completion", name: "\u8865\u4E2D\u6587\u540D", station: ["S1"], out: "12\u5217CSV" },
  { id: "semantic-catalog-match", name: "\u8BED\u4E49\u5339\u914D(\u53EC\u56DE)", station: ["S3"], out: "top-k\u5019\u9009+\u8BC1\u636E\u94FE" },
  { id: "business-object-identification", name: "\u4E1A\u52A1\u5BF9\u8C61\u5224\u5B9A", station: ["S3", "S4"], out: "\u56DB\u4EF6\u5957" },
  { id: "l4-merge", name: "\u5B9E\u4F53\u5408\u5E76", station: ["S5", "S6"], out: "L4\u5BF9\u6BD4\u62A5\u544A" },
  { id: "catalog-mount", name: "\u6302\u8F7D\u5B9A\u4F4D", station: ["S7"], out: "\u6302\u63A5\u65B9\u6848\u4E09sheet" },
  { id: "bdc-template-filling", name: "\u586B\u6807\u51C6\u8868", station: ["S8"], out: "\u4E24\u6A21\u677F\u586B\u5199\u4EF6" },
  { id: "bdc-official-rules-digest", name: "\u5E73\u53F0\u6821\u9A8C\u901F\u67E5", station: ["S9"], out: "\u7EC8\u68C0\u62A5\u544A" },
  { id: "human-adjudication-list", name: "\u5199\u62CD\u677F\u6E05\u5355", station: ["S7"], out: "\u4EBA\u5DE5\u62CD\u677F\u6E05\u5355" },
  { id: "scope-diff-tagger", name: "\u8303\u56F4\u6838\u5BF9", station: ["\u53F0\u524D"], out: "\u8303\u56F4\u6807\u6CE8\u4EF6" },
  { id: "system-architecture-design", name: "\u961F\u4F0D\u8BBE\u8BA1", station: ["\u4F53\u7CFB"], out: "\u67B6\u6784\u62A5\u544A" },
  { id: "decision-card", name: "\u51B3\u7B56\u5361", station: ["\u88C1\u5B9A"], out: "\u516D\u6BB5\u5361+\u56DE\u5B57\u6BCD" },
  { id: "mention-instant-reply", name: "\u70B9\u540D\u79D2\u56DE", station: ["IM"], out: "\u5355\u8F6E\u95ED\u73AF" },
  { id: "kongzhilun-methods", name: "\u63A7\u5236\u8BBA\u65B9\u6CD5\u5361", station: ["\u65B9\u6CD5\u8BBA"], out: "23\u5361\u8DEF\u7531" },
  { id: "verification-skill-template", name: "\u9A8C\u8BC1\u4E94\u6B65", station: ["\u9A8C\u8BC1"], out: "\u9A8C\u8BC1\u62A5\u544A" },
  { id: "biz-interview-asking", name: "\u4E1A\u52A1\u8BBF\u8C08\u63D0\u95EE", station: ["S3\u524D"], out: "\u8BBF\u8C08\u8BB0\u5F55" },
  { id: "interview-adjudge", name: "\u8BBF\u8C08\u5F52\u7EB3\u6302\u8F7D", station: ["S3/S7\u6865"], out: "\u8BBF\u8C08\u6302\u8F7D\u884C" },
  { id: "stage-dispatch-template", name: "\u53F0\u524D\u53D1\u5355", station: ["\u53D1\u5355"], out: "stage\u94FE\u5EFA\u5355" }
];
var KNOWS = [
  { id: "K01", name: "\u76EE\u5F55\u951A\u70B9", version: "614", scale: "L1\xD79/L2\xD751/L3\xD7453" },
  { id: "K02", name: "BI\u53E3\u5F84\u6750\u6599", version: "\u534E\u4E3A\u5C01\u88C5p32-47", scale: "\u6743\u5A01\u51FA\u5904" },
  { id: "K03", name: "\u8868\u753B\u50CF\u57FA\u51C6", version: "v2-20261103", scale: "591\u8868\xD710\u5217" },
  { id: "K04", name: "\u6DF7\u5408\u76EE\u5F55", version: "20261103", scale: "47,375\u884C\xD727\u5217" },
  { id: "K05", name: "\u8BCD\u6839\u8BCD\u5178", version: "776\u6761-8\u57DF", scale: "\u6E90\u5FEB\u716759,630\u884C" },
  { id: "K06", name: "\u8865\u5168\u6210\u54C1", version: "20261103", scale: "56,654\u884C\xD710\u5217" },
  { id: "K14", name: "\u8D28\u68C0\u4E09\u5305", version: "K16@commit", scale: "qc-meta/model/template" },
  { id: "K16", name: "\u89C4\u5219\u6B63\u672C", version: "K16@commit", scale: "158\u6761\u5B9A\u4E49\u6BB5" },
  { id: "K18", name: "\u65AD\u8A00\u5E93", version: "A0-20261110", scale: "AS-01~23" },
  { id: "K19", name: "\u541E\u5410\u57FA\u7EBF", version: "V1", scale: "\u8F6E\u6B21\u22482+\u8DE8\u5E93/6" },
  { id: "domain-pack", name: "\u57DF\u4E0A\u4E0B\u6587\u5305", version: "\u5185\u5BB9\u5BFB\u5740", scale: "5\u57DFJSON+2654\u884C\u7D22\u5F15" },
  { id: "evals-golden", name: "evals\u9EC4\u91D1\u96C6", version: "35\u7528\u4F8B", scale: "\u53D8\u66F4\u81EA\u52A8\u56DE\u5F52" }
];
var RULE_FAMS = [
  { id: "R-N", name: "\u547D\u540D\u5F52\u4F4D\u65CF", count: 36, anchor: "K16@commit" },
  { id: "R-A", name: "\u6302\u8F7D\u88C1\u5B9A\u65CF", count: 63, anchor: "K16@commit" },
  { id: "SP", name: "\u5DE5\u5E8F\u5F3A\u5316\u65CF", count: 7, anchor: "S1-S7\u9010\u6761" },
  { id: "R-D", name: "\u4EA4\u4ED8\u7EA2\u7EBF\u65CF", count: 2, anchor: "\u6B7B\u7EBF\u94C1\u5F8B" },
  { id: "R-O", name: "\u6210\u672C\u4F18\u5316\u65CF", count: 4, anchor: "\u6267\u884C\u89C4\u8303" },
  { id: "R-U", name: "\u901A\u7528\u7EAA\u5F8B\u65CF", count: 46, anchor: "\u901A\u7528\u6267\u884C\u7EAA\u5F8B.md" }
];
var ASSERTS = [
  { id: "AS-01", name: "\u8865\u5168\u7387100%" },
  { id: "AS-02", name: "\u540D\u79F0\u5B57\u7B26\u96C6" },
  { id: "AS-03", name: "\u884C\u6570\u5BF9\u8D26" },
  { id: "AS-04", name: "\u5FC5\u586B\u96F6\u7A7A" },
  { id: "AS-05", name: "\u679A\u4E3E\u5168\u91CF" },
  { id: "AS-06", name: "\u6761\u4EF6\u4E92\u65A5" },
  { id: "AS-07", name: "\u793A\u4F8B\u884C\u6E05\u96F6" },
  { id: "AS-08", name: "\u540C\u540D\u9884\u68C0\u7559\u75D5" },
  { id: "AS-09", name: "\u5E42\u7B49\u91CD\u8DD1" },
  { id: "AS-10", name: "\u8303\u56F4\u53CC\u5411" },
  { id: "AS-11", name: "\u53CC\u89C6\u56FE\u5BF9\u8D26" },
  { id: "AS-12", name: "md5\u56DE\u8BFB" },
  { id: "AS-13", name: "\u591A\u5377\u5E8F\u53F7\u8FDE\u7EED" },
  { id: "AS-14", name: "\u5DEE\u5F02\u884C\u53F7\u56DE\u7B97" },
  { id: "AS-15", name: "\u8C41\u514D\u6E05\u5355\u53CC\u5411" },
  { id: "AS-16", name: "\u5224\u636E\u89E3\u6790\u8986\u76D6" },
  { id: "AS-17", name: "\u7ED3\u8BBA\u6807\u7B7E\u4E92\u65A5" },
  { id: "AS-18", name: "\u89C4\u5219\u5F15\u7528\u95ED\u5408" },
  { id: "AS-19", name: "\u5BF9\u771F\u6E90\u9010\u683C" },
  { id: "AS-20", name: "\u65AD\u8A00\u4E0D\u7A7A\u8F6C" },
  { id: "AS-21", name: "\u7EC8\u88C17\u503C\u95ED\u5408" },
  { id: "AS-22", name: "\u7F3A\u5931\u503C\u4E24\u6876" },
  { id: "AS-23", name: "\u5224\u636E\u5BF9\u7EC8\u6001\u6C42\u503C" }
];
var TOOLS = [
  { id: "T01", name: "multica CLI", use: "\u4EFB\u52A1\u603B\u7EBF" },
  { id: "T02", name: "\u5DE5\u7A0B\u4ED3\u5E93git", use: "\u4EA7\u7269\u771F\u6E90" },
  { id: "T03", name: "Python3+pandas", use: "\u65AD\u8A00\u6267\u884C\u5E95\u5EA7" },
  { id: "T04", name: "Workflow Handoff", use: "in_review\u81EA\u52A8\u6D3E\u68C0" },
  { id: "T05", name: "Autopilot", use: "\u5B9A\u65F6\u89E6\u53D1" },
  { id: "T06", name: "Javis env-var", use: "\u51ED\u8BC1\u707E\u5907" },
  { id: "T07", name: "\u673A\u68B0\u9762\u5168\u91CF\u68C0\u67E5", use: "\u516B\u7C7B\u673A\u68B0\u68C0\u67E5" },
  { id: "T08", name: "\u952E\u7D22\u5F15\u5207\u7247", use: "\u5927\u4EF6\u5207\u7247" },
  { id: "T09", name: "\u57DF\u4E0A\u4E0B\u6587\u5305", use: "\u540C\u57DF\u5171\u4EAB\u5305" },
  { id: "T10", name: "\u98DE\u4E66\u76F4\u6295", use: "\u505C\u6446\u4E0A\u62A5" }
];
var TPLS = [
  { id: "TPL-L3", name: "L3\u53D8\u66F4\u7533\u8BF7", cols: 9, required: true },
  { id: "TPL-L4L5", name: "L4L5\u53D8\u66F4\u7533\u8BF7", cols: 12, required: true },
  { id: "TPL-DISPATCH", name: "\u6D3E\u53D1\u5355V1.3", cols: 0, required: true },
  { id: "TPL-STAGE", name: "\u53F0\u524D\u53D1\u5355V1", cols: 0, required: false },
  { id: "TPL-CARD", name: "\u51B3\u7B56\u5361\u516D\u6BB5", cols: 0, required: false },
  { id: "TPL-SELF", name: "\u81EA\u8BC1\u4EF65\u5217", cols: 5, required: false },
  { id: "TPL-NOTARY", name: "\u516C\u8BC1\u4EF6\u4E09\u4EF6\u5957", cols: 0, required: false },
  { id: "TPL-6Q", name: "\u516D\u95EE\u5951\u7EA6", cols: 0, required: false }
];
var k = (id, version) => ({ id, version });
var WORKFLOWS = [
  { id: "S0", name: "\u57DF\u7EA7\u8868\u5256\u6790", seats: ["table-profiler"], skills: ["table-profile"], knowledge: [k("domain-pack", "\u5185\u5BB9\u5BFB\u5740"), k("K01", "614")], rules: ["Mq0-1~3"], tools: ["T09"], tier: "\u4E2D", duration_min: 30, outputs: "\u6279\u6B21\u8303\u56F4\u5E95\u7A3F" },
  { id: "S1", name: "\u5143\u6570\u636E\u8865\u5168", seats: ["meta-completer"], skills: ["metadata-completion"], knowledge: [k("K05", "776\u6761"), k("K06", "20261103")], rules: ["SP1", "AS-01"], tools: ["T03"], tier: "\u4E2D", duration_min: 60, outputs: "12\u5217\u8865\u5168\u4EF6" },
  { id: "S2", name: "\u8868\u753B\u50CF", seats: ["table-profiler"], skills: ["table-profile"], knowledge: [k("K03", "v2"), k("K02", "p32-47")], rules: ["\u4E5D\u6761\u7504\u522B", "R-A21b"], tools: [], tier: "\u4E2D", duration_min: 60, outputs: "\u5341\u5217\u8868\u753B\u50CF" },
  { id: "S3", name: "\u5B9E\u4F53\u5F52\u5C5EL4", seats: ["object-matcher"], skills: ["semantic-catalog-match", "business-object-identification"], knowledge: [k("K04", "20261103")], rules: ["R-A37", "R-A38"], tools: [], tier: "\u91CD", duration_min: 90, outputs: "S3\u5224\u5B9A\u4EF6" },
  { id: "S4", name: "\u5BF9\u8C61\u5F52\u5C5EL3", seats: ["object-matcher"], skills: ["business-object-identification"], knowledge: [k("K01", "614")], rules: ["T1-T6\u901A\u9053", "R-N1/N2/N3", "SP2", "SP3"], tools: [], tier: "\u91CD", duration_min: 90, outputs: "L4\u5EFA\u6A21+\u8F6CS5\u6E05\u5355" },
  { id: "S5", name: "\u5EFA\u6A21\u4E13\u5BB6\u4F1A\u5BA1", seats: ["logic-modeler"], skills: ["l4-merge"], knowledge: [k("K04", "20261103")], rules: ["R-N15\u4E09\u5224\u636E", "R-N12\u4E09\u6BB5\u95E8", "SP4\u6253\u56DE"], tools: [], tier: "\u4E2D", duration_min: 90, outputs: "\u6302\u63A5\u5339\u914D\u4EF6" },
  { id: "S6", name: "\u53CC\u6CD5\u4E92\u8BC1", seats: ["object-matcher", "logic-modeler"], dual: true, skills: ["l4-merge"], knowledge: [k("K16", "commit")], rules: ["SP5", "R-U45\u5F02\u6E90", "Md-S5-1~4"], tools: [], tier: "\u91CD\xD72", duration_min: 45, outputs: "\u4E24\u6CD5\u5BF9\u7167+\u7ED3\u6784\u5B9A\u7A3F" },
  { id: "S7", name: "\u5B9A\u6302\u8F7D\u65B9\u6848", seats: ["mount-matcher"], skills: ["catalog-mount", "human-adjudication-list"], knowledge: [k("K04", "20261103")], rules: ["\u4E94\u7EA7\u7EA7\u8054", "margin<10\u8F6C\u4EBA\u5DE5", "SP6"], tools: [], tier: "\u4E2D", duration_min: 90, outputs: "11\u5217\u6302\u8F7D\u65B9\u6848" },
  { id: "S8", name: "\u586B\u4E24\u5F20\u5BFC\u5165\u8868", seats: ["template-formatter"], skills: ["bdc-template-filling"], knowledge: [k("\u5B98\u65B9\u6A21\u677F\u539F\u4EF6", "\u73B0\u884C\u53E3\u5F84")], rules: ["\u503C\u7EA716\u6761", "AS-13/19/20", "R-A26-34"], tools: [], tier: "\u4E2D", duration_min: 45, outputs: "\u4E24\u6A21\u677F\u586B\u5199\u4EF6" },
  { id: "S9", name: "\u5168\u91CF\u8D28\u68C0", seats: ["qc-auditor", "qc-2"], dual: true, skills: ["bdc-official-rules-digest"], knowledge: [k("K14", "K16@commit"), k("K18", "A0")], rules: ["R-D1", "\u62BD\u68C0\u226525%", "\u65AD\u8A00\u5E93K18\u540C\u7248\u672C\u5168\u91CF\u8DD1\u5206", "\u5217\u6307\u7EB9F1-F6"], tools: ["T07"], tier: "\u91CD+\u7701", duration_min: 120, outputs: "\u7EC8\u68C0\u62A5\u544A" },
  { id: "S10", name: "\u4EA4\u4ED8\u68C0\u67E5", seats: ["catalog-lead"], skills: [], knowledge: [], rules: ["\u7EC8\u5BA1\u56DE\u5199\u53F0\u8D26"], tools: ["T01"], tier: "\u91CD", duration_min: 30, outputs: "\u4EA4\u4ED8\u5305\u6838\u9A8C" },
  { id: "S11", name: "\u590D\u68C0\u8FD4\u5DE5", seats: ["fix-runner", "fix-runner-2"], skills: [], knowledge: [], rules: ["SP7\u4E09\u8F6E\u4E0A\u9650", "R-U6\u56DB\u4EF6\u5957", "T3\u767D\u540D\u5355"], tools: [], tier: "\u7701", duration_min: 60, outputs: "\u8865\u6B63\u4EF6" },
  { id: "S12", name: "\u590D\u68C0\u88C1\u5B9A", seats: ["qc-auditor", "qc-2"], skills: [], knowledge: [], rules: ["\u7EC8\u88C17\u503C\u679A\u4E3E"], tools: [], tier: "\u91CD", duration_min: 30, outputs: "\u88C1\u5B9A\u4E66" }
];
var DOMAINS = ["\u96F6\u552E", "\u8D22\u52A1", "\u751F\u4EA7\u5236\u9020", "\u4FE1\u606F\u79D1\u6280", "\u5546\u54C1\u91C7\u8D2D", "\u8DE8\u57DF"];
var SEAT_MAP = Object.fromEntries(SEATS.map((s) => [s.id, s]));
var SKILL_MAP = Object.fromEntries(SKILLS.map((s) => [s.id, s]));
var KNOW_MAP = Object.fromEntries(KNOWS.map((x) => [x.id, x]));
var KNOWN_KNOWS = [...KNOWS.map((x) => x.id), "\u5B98\u65B9\u6A21\u677F\u539F\u4EF6"];
var WF_MAP = Object.fromEntries(WORKFLOWS.map((w) => [w.id, w]));
var REG_COUNTS = {
  seats: SEATS.length,
  models: MODELS.length,
  skills: SKILLS.length,
  knowledge: KNOWS.length,
  rules: RULE_FAMS.reduce((a, b) => a + b.count, 0),
  assertions: ASSERTS.length,
  tools: TOOLS.length,
  templates: TPLS.length,
  workflows: WORKFLOWS.length
};

// src/libs/platform.ts
var ASSISTANT_CATS = [
  { id: "biz", name: "\u4E1A\u52A1\u52A9\u7406", note: "\u9762\u5411\u4E1A\u52A1\u4FA7\u7684\u52A9\u7406\uFF08\u6682\u65E0\u5E2D\u4F4D\uFF0C\u9884\u7559\u6269\u5C55\uFF09", seats: [] },
  { id: "mgmt", name: "\u7BA1\u7406\u52A9\u7406", note: "\u6307\u6325\u7EC4\uFF1A\u8C03\u5EA6\xB7\u88C1\u51B3\xB7\u628A\u5173\u2014\u2014catalog-lead/architect/vice-lead-quality", seats: ["catalog-lead", "architect", "vice-lead-quality"] },
  {
    id: "division",
    name: "\u5206\u5DE5\u52A9\u7406",
    note: "\u5DE5\u5E8F\u6267\u884C\xB7\u8D28\u91CF\u95F8\u95E8\xB7\u4FEE\u590D\xB7\u673A\u52A8\xB7\u670D\u52A1\uFF0812\u5E2D\uFF09",
    seats: ["table-profiler", "meta-completer", "object-matcher", "logic-modeler", "mount-matcher", "template-formatter", "qc-auditor", "qc-2", "fix-runner", "fix-runner-2", "flex-executor-2", "Mika"],
    subgroups: [
      { name: "\u5DE5\u5E8F\u6267\u884C", seats: ["table-profiler", "meta-completer", "object-matcher", "logic-modeler", "mount-matcher", "template-formatter"] },
      { name: "\u8D28\u91CF\u95F8\u95E8", seats: ["qc-auditor", "qc-2"] },
      { name: "\u4FEE\u590D", seats: ["fix-runner", "fix-runner-2"] },
      { name: "\u673A\u52A8", seats: ["flex-executor-2"] },
      { name: "\u670D\u52A1", seats: ["Mika"] }
    ]
  }
];
var SKILL_DOMAINS = [
  { id: "D0", name: "\u6CBB\u7406\u54A8\u8BE2\u57DF", skills: ["system-architecture-design", "decision-card", "biz-interview-asking", "interview-adjudge", "stage-dispatch-template"], note: "\u5BF9\u8BDD/\u88C1\u5B9A/\u8BBF\u8C08/\u53D1\u5355" },
  { id: "D1", name: "\u5143\u6570\u636E\u57DF", skills: ["metadata-completion", "scope-diff-tagger"], note: "\u8865\u5168/\u8303\u56F4\u6838\u5BF9" },
  { id: "D2", name: "\u6570\u636E\u6807\u51C6\u57DF", skills: ["business-object-identification"], note: "\u5BF9\u8C61\u5224\u5B9A" },
  { id: "D3", name: "\u6570\u636E\u8D28\u91CF\u57DF", skills: ["bdc-official-rules-digest", "verification-skill-template"], note: "\u5E73\u53F0\u6821\u9A8C/\u9A8C\u8BC1\u4E94\u6B65" },
  { id: "D4", name: "\u6570\u636E\u6A21\u578B\u57DF", skills: ["l4-merge", "semantic-catalog-match"], note: "\u5B9E\u4F53\u5408\u5E76/\u8BED\u4E49\u5339\u914D" },
  { id: "D5", name: "\u6570\u636E\u96C6\u6210\u57DF", skills: [], note: "\u9884\u7559\uFF08\u5BF9\u6807OPT\u5168\u57DF\u80FD\u529B\u9762\uFF09" },
  { id: "D6", name: "\u6570\u636E\u5F00\u53D1\u57DF", skills: [], note: "\u9884\u7559" },
  { id: "D7", name: "\u4E3B\u6570\u636E\u57DF", skills: [], note: "\u9884\u7559" },
  { id: "D8", name: "\u6570\u636E\u5B89\u5168\u57DF", skills: [], note: "\u9884\u7559" },
  { id: "D9", name: "\u6570\u636E\u8D44\u4EA7\u57DF", skills: ["table-profile", "catalog-mount", "human-adjudication-list", "bdc-template-filling"], note: "\u753B\u50CF/\u6302\u8F7D/\u62CD\u677F\u6E05\u5355/\u586B\u8868" },
  { id: "D10", name: "\u6570\u636E\u751F\u547D\u5468\u671F\u57DF", skills: [], note: "\u9884\u7559" },
  { id: "D11", name: "\u5143\u6280\u80FD\u57DF", skills: ["kongzhilun-methods", "mention-instant-reply"], note: "\u65B9\u6CD5\u8BBA/\u4EA4\u4E92" }
];
var FORM_OF = {
  "table-profile": "SKILL\u5305",
  "metadata-completion": "SKILL\u5305",
  "semantic-catalog-match": "SKILL\u5305",
  "business-object-identification": "SKILL\u5305",
  "l4-merge": "SKILL\u5305",
  "catalog-mount": "SKILL\u5305",
  "bdc-template-filling": "SKILL\u5305",
  "bdc-official-rules-digest": "SKILL\u5305",
  "human-adjudication-list": "SKILL\u5305",
  "scope-diff-tagger": "SKILL\u5305",
  "system-architecture-design": "SKILL\u5305",
  "decision-card": "\u6DF7\u5408",
  "mention-instant-reply": "SKILL\u5305",
  "kongzhilun-methods": "SKILL\u5305",
  "verification-skill-template": "SKILL\u5305",
  "biz-interview-asking": "SKILL\u5305",
  "interview-adjudge": "SKILL\u5305",
  "stage-dispatch-template": "CLI\u547D\u4EE4"
};
var KNOW_HEALTH = [
  { id: "\u6D3B\u6027", value: "83%", line: "\u226560%", pass: true, note: "\u8FD190\u5929\u88AB\u4E13\u5BB6\u68C0\u7D22\u5F15\u7528\u5360\u6BD4\uFF0812D\u53E3\u5F84\uFF09" },
  { id: "\u65F6\u6548\u7387", value: "0\u843D\u540E", line: "=0", pass: true, note: "\u5185\u5BB9\u7248\u672C\u843D\u540E\u4E8E\u6240\u4F9D\u6807\u51C6\u7684\u5E93\u6570" },
  { id: "\u7A7A\u5E93\u7387", value: "0%", line: "=0", pass: true, note: "\u6709\u6548\u5185\u5BB9\u4E3A\u96F6\u7684\u5E93\u5360\u6BD4" }
];
var STATE_COLOR = {
  "\u5F85\u786E\u8BA4": "#ffc94d",
  "\u88C5\u914D\u4E2D": "#4dd7ff",
  "\u6392\u961F": "#7d948a",
  "\u6267\u884C\u4E2D": "#37e05a",
  "\u7B49\u5F85\u6F84\u6E05": "#ffc94d",
  "\u91CD\u8BD5\u4E2D": "#ff9d4d",
  "\u5931\u8D25\u5F85\u63A5\u7BA1": "#ff5d5d",
  "\u5DF2\u5B8C\u6210\u5F85\u5BA1\u5B9A": "#b48cff",
  "\u5DF2\u4EA4\u4ED8": "#00b900"
};
var TASKS = [
  { id: "T-20261112-01", name: "\u7B2C2.9\u6279\xB7\u5355\u5E93290\u8868", domain: "\u751F\u4EA7\u5236\u9020", tables: 290, state: "\u6267\u884C\u4E2D", progress: 42, green: 186, yellow: 11, red: 3, trace: "trc-9f21ab", deadline: "2026-11-14", stations: ["S0", "S1", "S2"] },
  { id: "T-20261112-02", name: "\u7B2C2.8\u6279\xB7\u8D22\u52A1291\u8868", domain: "\u8D22\u52A1", tables: 291, state: "\u6267\u884C\u4E2D", progress: 67, green: 174, yellow: 9, red: 0, trace: "trc-4d88c0", deadline: "2026-11-13", stations: ["S2", "S3", "S4"] },
  { id: "T-20261111-03", name: "\u7B2C2.7\u6279\xB7\u7AEF\u5230\u7AEF296\u8868", domain: "\u8DE8\u57DF", tables: 296, state: "\u5DF2\u5B8C\u6210\u5F85\u5BA1\u5B9A", progress: 100, green: 227, yellow: 11, red: 0, trace: "trc-77b2e9", deadline: "2026-11-12", stations: ["S5", "S6", "S7", "S8"] },
  { id: "T-20261110-04", name: "\u7B2C2.6\u6279\xB7\u8DE8\u57DF434\u8868", domain: "\u8DE8\u57DF", tables: 434, state: "\u5DF2\u4EA4\u4ED8", progress: 100, green: 70, yellow: 339, red: 25, trace: "trc-31aa07", deadline: "2026-11-11", stations: ["S0", "S1", "S2", "S3", "S4", "S7", "S8", "S9"], note: "\u7EC8\u88C170/\u6682\u7F13339/\u6392\u966425\uFF08\u4E09\u8272\u5206\u6D41\u5178\u578B\u6837\u672C\uFF09" },
  { id: "T-20261112-05", name: "\u7B2C3.0\u6279\xB7\u5904\u5973\u5730196\u8868", domain: "\u8DE8\u57DF", tables: 196, state: "\u88C5\u914D\u4E2D", progress: 8, green: 0, yellow: 0, red: 0, trace: "trc-c5e610", deadline: "2026-11-16", stations: ["S0"] },
  { id: "T-20261112-06", name: "\u5143\u6570\u636E\u8865\u5168\u4E13\u9879", domain: "\u4FE1\u606F\u79D1\u6280", tables: 62, state: "\u91CD\u8BD5\u4E2D", progress: 55, green: 40, yellow: 18, red: 4, trace: "trc-b0f392", deadline: "2026-11-13", stations: ["S1"], note: "\u540C\u7C7BFAIL\u7B2C2\u8F6E\uFF08RETRY-2/3\uFF09\uFF0C\u4E09\u8F6E\u7194\u65AD\u7EBF\u5728\u671B" },
  { id: "T-20261112-07", name: "\u4E34\u65F6\u5B57\u5178\u8868\u6E05\u7406", domain: "\u96F6\u552E", tables: 18, state: "\u5931\u8D25\u5F85\u63A5\u7BA1", progress: 30, green: 6, yellow: 4, red: 8, trace: "trc-e17d44", deadline: "2026-11-12", stations: ["S2"], note: "\u505C\u6B62\u62A5\u544A\uFF1A\u65AD\u8A00AS-01\u8FDE\u7EED\u7EA2\xB7\u963B\u585E\u70B9=\u6E90\u6587\u4EF6\u7F3A\u4E2D\u6587\u540D\u5217" }
];
var CLI_LOGS = {
  "T-20261112-01": [
    { time: "11:02:14", cmd: "orch dispatch create --task 2.9\u6279 --stage 1", code: 0, msg: "stage chain created, 3 sub-issues", data: '{parent:"iss_9k2", stages:3}', trace: "trc-9f21ab", dur: 412, ver: "0.8.0", who: "expert://catalog-lead" },
    { time: "11:04:36", cmd: "meta complete --source oracle_290 --fill zh", code: 0, msg: "290 tables, 9,134 fields filled", data: '{fill_rate:1.0, source:"\u5B58\u686362%/\u56DE\u586B31%/\u63A8\u65AD7%"}', trace: "trc-9f21ab", dur: 8821, ver: "1.3.2", who: "expert://meta-completer" },
    { time: "11:18:02", cmd: "quality assert --lib AS@A0 --run S1", code: 1, msg: "6 asserts, 1 failed", data: '{AS-01:"FAIL", blank:3, tables:["t_cfg_dict"]}', trace: "trc-9f21ab", dur: 640, ver: "1.3.2", who: "expert://qc-auditor" },
    { time: "11:19:40", cmd: "fix apply --list MUL-401 --scope t_cfg_dict", code: 0, msg: "3 cells patched, zero side-effect", data: "{diff_cells:3, files_touched:1}", trace: "trc-9f21ab", dur: 205, ver: "1.3.2", who: "expert://fix-runner" }
  ],
  "T-20261112-07": [
    { time: "09:40:11", cmd: "profile run --domain \u96F6\u552E --tables 18", code: 1, msg: "18 tables, 8 blocked", data: '{blocked:8, reason:"\u7F3A\u4E2D\u6587\u540D\u5217(AS-01)"}', trace: "trc-e17d44", dur: 1980, ver: "1.3.2", who: "expert://table-profiler" },
    { time: "09:41:02", cmd: "stop report --rule L2", code: 2, msg: "\u505C\u6EDE\u7194\u65AD\uFF1A\u540C\u7C7BFAIL\xD73", data: '{fm:"FM-2.3", retried:3, need:"\u4EBA\u5DE5\u63A5\u7BA1"}', trace: "trc-e17d44", dur: 12, ver: "0.8.0", who: "expert://catalog-lead" }
  ]
};
var FACTORS = [
  { f: "1", name: "\u6307\u6325\u8005", value: "1\u4EBA", metric: "\u88C1\u51B3\u541E\u5410 2.6\u6761/h", zero: "\u4E0D\u4F1A\u6307\u6325\u21920", light: "green" },
  { f: "M", name: "\u7845\u57FA\u4E13\u5BB6", value: "15\u5E2D", metric: "\u590D\u6838FAIL\u7387 4.2%", zero: "\u5224\u65AD\u8D28\u91CF\u4E3A\u96F6\u21920", light: "green" },
  { f: "N\xB2", name: "\u6280\u80FD\u5305", value: "18\u6280\u80FD", metric: "\u7EC4\u5408\u8C03\u7528\u7387 61%", zero: "50\u4E2A\u6B7B\u5305\u21920", light: "green" },
  { f: "K", name: "\u77E5\u8BC6\u8D28\u91CF", value: "12\u5E93", metric: "\u5065\u5EB7\u5EA6\u4E09\u6307\u6807\u5168\u7EFF", zero: "\u5E93\u52A3\u8D28\u8FC7\u671F\u21920", light: "yellow", note: "\u53D9\u8BCD\u8868\u5C42\u7F3A\u4F4D\uFF0812A/12D\u4E92\u8BC1\uFF09" },
  { f: "C", name: "\u6BD4\u8F83\u5668", value: "\u53CC\u68C0\u5F02\u6E90", metric: "\u53CC\u68C0\u5DEE\u5F02\u7387\u21920", zero: "\u53E3\u5F84\u4E0D\u540C\u6E90\u21920", light: "green", note: "MUL-129\u6559\u8BAD\u5DF2\u95ED\u73AF" }
];
var FAIL_DICT = [
  { id: "FM-1.2", name: "\u540C\u6E90\u4E92\u8BC1\u5931\u6548", count: 1, guard: "V5/R-U30" },
  { id: "FM-2.3", name: "\u65AD\u8A00\u8FDE\u7EED\u7EA2\uFF08\u6E90\u7F3A\u5217\uFF09", count: 3, guard: "AS-01/SP7" },
  { id: "FM-3.1", name: "\u8303\u56F4\u5916\u952E\u6DF7\u5165", count: 2, guard: "AS-10" },
  { id: "FM-4.2", name: "\u591A\u5377\u5E8F\u53F7\u65AD\u70B9", count: 1, guard: "AS-13" }
];
var ADJ_STATS = { hourly: "2.6\u6761/h", precipitated: 164, machineRate: "10.1%\u2192100%", goldCard: "G20\u6BCF2h" };
var REG_SUM = {
  seats: SEATS.length,
  skills: SKILLS.length,
  knows: KNOWS.length,
  rules: RULE_FAMS.reduce((a, b) => a + b.count, 0),
  stations: WORKFLOWS.length
};
var CONF = {
  bands: [
    { id: "green", range: ">0.8", action: "\u81EA\u52A8\u653E\u884C\uFF08\u53EA\u8BA1\u6570\u4E0D\u6253\u6270\uFF09", color: "#37e05a" },
    { id: "yellow", range: "0.6-0.8", action: "\u590D\u6838\u961F\u5217\uFF08\u4EBA\u673A\u534F\u540C\uFF09", color: "#ffc94d" },
    { id: "red", range: "<0.6", action: "\u62E6\u622A\uFF08\u8F6C\u4EBA\u5DE5\u88C1\u51B3\uFF09", color: "#ff5d5d" }
  ],
  thresholds: { metadata: [0.8, 0.6], master: [0.95, 0.75] },
  humanOnly: ["\u8D8A\u9608\u5F02\u5E38", "\u8DE8\u7EC4\u51B2\u7A81", "\u5173\u952E\u4EBA\u673A\u534F\u540C\u70B9"]
};
var SEED_TODOS = [
  { id: "td-1", type: "\u6D3E\u5355", title: "\u7B2C3.0\u6279\xB7\u5904\u5973\u5730196\u8868 \u9884\u5EFAS0\u57DF\u7EA7\u5256\u6790", meta: "catalog-lead \u6D3E\u53D1 \xB7 \u8DE8\u57DF \xB7 \u5206\u72473", due: "11-16", done: false },
  { id: "td-2", type: "\u6D3E\u5355", title: "\u7B2C2.8\u6279\xB7\u8D22\u52A1291\u8868 S3-S4 \u5224\u5B9A\u590D\u6838", meta: "object-matcher \xB7 11\u6761QC\u5FC5\u6539", due: "11-13", done: false },
  { id: "td-3", type: "\u6D3E\u5355", title: "\u5143\u6570\u636E\u8865\u5168\u4E13\u9879 \u9A8C\u6536\u5355\u7B7E\u7F72", meta: "qc-auditor \u7EC8\u68C0 \xB7 62\u8868", due: "11-13", done: false },
  { id: "td-4", type: "\u6D3E\u5355", title: "\u7B2C2.9\u6279\xB7\u5355\u5E93290\u8868 S2\u753B\u50CF\u542F\u52A8", meta: "table-profiler \xB7 \u751F\u4EA7\u5236\u9020\u57DF", due: "11-14", done: true },
  { id: "td-5", type: "\u8BA2\u9605", title: "[\u8D22\u52A1\u57DF] \u7B2C2.8\u6279\u8FDB\u5EA6\u65E5\u62A5", meta: "\u8BA2\u9605\u6E90\uFF1A\u8D22\u52A1\u57DF\u65B0\u6279\u6B21", due: "\u6BCF\u65E5", done: false },
  { id: "td-6", type: "\u8BA2\u9605", title: "[\u8DE8\u57DF] \u7B2C3.0\u6279\u88C1\u5B9A\u52A8\u6001", meta: "\u8BA2\u9605\u6E90\uFF1A\u8DE8\u57DF\u65B0\u88C1\u5B9A", due: "\u5B9E\u65F6", done: false }
];
var BOARD_PROJECTS = [
  { batch: "2.9\u6279", domain: "\u751F\u4EA7\u5236\u9020", tables: 290, state: "\u6267\u884C\u4E2D", progress: 42, deadline: "11-14" },
  { batch: "2.8\u6279", domain: "\u8D22\u52A1", tables: 291, state: "\u6267\u884C\u4E2D", progress: 67, deadline: "11-13" },
  { batch: "2.7\u6279", domain: "\u8DE8\u57DF", tables: 296, state: "\u5F85\u5BA1\u5B9A", progress: 100, deadline: "11-12" },
  { batch: "2.6\u6279", domain: "\u8DE8\u57DF", tables: 434, state: "\u5DF2\u4EA4\u4ED8", progress: 100, deadline: "11-11" },
  { batch: "2.5\u6279", domain: "\u8D22\u52A1\u7CFB\u7EDF\u90E8", tables: 375, state: "\u5DF2\u4EA4\u4ED8", progress: 100, deadline: "11-10" },
  { batch: "2.4\u6279", domain: "\u8DE8\u57DF", tables: 224, state: "\u5DF2\u4EA4\u4ED8", progress: 100, deadline: "11-10" },
  { batch: "2.3\u6279", domain: "\u8DE8\u57DF", tables: 292, state: "\u5DF2\u4EA4\u4ED8", progress: 100, deadline: "11-09" },
  { batch: "2.2\u6279", domain: "\u8DE8\u57DF", tables: 72, state: "\u5DF2\u4EA4\u4ED8", progress: 100, deadline: "11-09" },
  { batch: "2.1\u6279", domain: "\u96F6\u552EISP", tables: 76, state: "\u5DF2\u4EA4\u4ED8", progress: 100, deadline: "11-09" }
];
var BOARD_COST = {
  budgetDaily: "1\u4EBF tokens",
  usedPct: 63,
  trend: "\u6392\u4EA7 P0\u751F\u4EA760%/P1\u4F53\u7CFB20%/P2\u56DE\u5F5210%/P3\u53EF\u5EF610%",
  perTable: "\xA50.70/\u8868 \u2192 \u79C1\u6709\u90E8\u7F72(11-11\u8D77) \xA50",
  tiers: [
    { name: "\u91CD\u6863 122B", seats: "\u5224\u5B9A/\u6307\u6325/\u8D28\u68C0\xD74\u5E2D", share: 38 },
    { name: "\u4E2D\u6863 35B", seats: "\u5DE5\u5E8F\u91CF\u4EA7\xD76\u5E2D", share: 44 },
    { name: "\u7701\u6863 27B", seats: "\u4FEE\u590D/\u673A\u52A8/\u4EA4\u53C9\xD75\u5E2D", share: 18 }
  ],
  audit: "\u5BA1\u8BA1\u4EF6:\u4EA4\u4ED8\u4EF6 \u2248 1:3\uFF08647:~200\uFF09"
};
var BOARD_DEMAND = {
  domains: [{ d: "\u8DE8\u57DF", n: 1046 }, { d: "\u8D22\u52A1", n: 666 }, { d: "\u751F\u4EA7\u5236\u9020", n: 290 }, { d: "\u96F6\u552E", n: 76 }],
  trend: "\u6279\u6B21\u8868\u6570 76\u219272\u2192292\u2192224\u2192375\u2192434\u2192296\u2192291\u2192290\uFF08\u4E5D\u6279\u7D2F\u8BA1 3,350 \u8868\uFF09",
  gap: "\u9700\u6C42-\u4EA4\u4ED8\u7F3A\u53E3\uFF1A196 \u8868\uFF08\u7B2C3.0\u6279\u5904\u5973\u5730\u5728\u9014\uFF09\uFF5C \u6CBF\u88AD\u901A\u9053\u4F7F\u8FB9\u9645\u6210\u672C\u9012\u51CF\uFF08\u8868\u6570\xD75.7 \u63D0\u4EA4\u6570\u53CD\u964D\uFF09"
};
var SEED_IMCARDS = [
  { id: "im-1", kind: "\u51B3\u7B56\u5361", title: "\u7B2C3.0\u6279\xB7196\u8868\u56DB\u65CF\u88C1\u5B9A", body: "\u56DB\u65CF\u88C1\u5B9A\u5EFA\u8BAE\uFF1A\u5B57\u5178\u65CF T2\u89C4\u5219\u6302\u8F7D\uFF5C\u65E5\u5FD7\u65CF EXCLUDE\uFF5C\u4E1A\u52A1\u65CF T1\u6302\u9760\uFF5C\u5B6A\u751F\u65CF\u590D\u6838\u3002\u8BC1\u636E\uFF1A\u8DE8\u65CF\u5B6A\u751F\u6838\u5BF93\u5BF9\u3002", options: ["A \u5168\u90E8\u91C7\u7EB3", "B \u5B57\u5178\u65CF\u6539T4\u6CBF\u7528", "C \u4E0A\u5448\u5357\u5C71\u7EC8\u5BA1"], advice: "\u5EFA\u8BAEA", level: "info" },
  { id: "im-2", kind: "\u51B3\u7B56\u5361", title: "S6\u53CC\u7B7E\u5E2D\u4F4D\u8865\u5145\u88C1\u5B9A", body: "2.8\u6279\u51FA\u73B0 qc \u5E2D\u4F4D\u517C\u4EFB\u751F\u4EA7\u9762\uFF08R-U45\uFF09\uFF0C\u9700\u88C1\u5B9A\u662F\u5426\u589E\u8BBE qc-3 \u4E13\u804C\u7EC8\u68C0\u3002\u89E6\u53D1\u6761\u4EF6\uFF1A\u53CC\u5E2D\u5728\u9014>6 \u6301\u7EED3\u5929\u3002", options: ["A \u589E\u8BBEqc-3", "B \u7EF4\u6301\u53CC\u5E2D+\u5E73\u8861\u8DEF\u7531", "C \u89E6\u53D1\u5F0F\u5907\u7F16"], advice: "\u5EFA\u8BAEC\uFF08\u89E6\u53D1\u5F0F\uFF09", level: "info" },
  { id: "im-3", kind: "\u98CE\u9669\u9884\u8B66", title: "\u{1F534} \u540C\u6E90\u4E92\u8BC1\u98CE\u9669", body: "\u67D0\u7F16\u6392\u8349\u6848 S6 \u53CC\u7B7E\u4E24\u5E2D\u540C\u4E3A Qwen3.5-122B\u2014\u2014\u4E92\u8BC1\u5931\u6548\uFF08R-U30\uFF09\u3002\u6C99\u76D8\u5DF2\u62E6\u622A\uFF0C\u9700\u4EBA\u5DE5\u8C03\u6574\u5E2D\u4F4D\u3002", options: ["\u5347\u7EA7\u7ED9catalog-lead", "\u5FFD\u7565"], level: "danger" },
  { id: "im-4", kind: "\u98CE\u9669\u9884\u8B66", title: "\u{1F7E1} \u6B7B\u7EBF\u4F59\u91CF\u4E0D\u8DB3", body: "\u7B2C2.8\u6279 K19 \u4F30\u7A97 18.7h > \u6B7B\u7EBF\u4F59\u91CF 12h\u3002\u5EFA\u8BAE\u52A0\u5206\u7247\u6216\u987A\u5EF6\u4E00\u5929\uFF08SP7 \u4E09\u8F6E\u4E0A\u9650\uFF09\u3002", options: ["\u987A\u5EF6\u4E00\u5929", "\u52A0\u5206\u7247", "\u5FFD\u7565"], level: "warn" },
  { id: "im-5", kind: "\u8D85\u652F\u9884\u8B66", title: "\u{1F7E1} Token \u9884\u7B97 63%", body: "\u4ECA\u65E5\u5DF2\u8017 6,300 \u4E07/1 \u4EBF\u3002\u6309\u6392\u4EA7\u77E9\u9635 P3 \u53EF\u5EF6\u4EFB\u52A1\u5EFA\u8BAE\u8F6C\u591C\u95F4\u8C37\u65F6\uFF08R-O4\uFF09\u300280% \u89E6\u53D1\u81EA\u52A8\u505C P3\u3002", options: ["\u786E\u8BA4\u8F6C\u591C\u95F4", "\u5FFD\u7565"], level: "warn" },
  { id: "im-6", kind: "\u51B3\u7B56\u5361", title: "\u6539\u53C2\u653E\u884C \xB7 S7 \u6302\u8F7D\u65B9\u6848\u9608\u503C", body: "AI \u5EFA\u8BAE margin<10 \u8F6C\u4EBA\u5DE5\u7684\u9608\u503C\u6536\u7D27\u4E3A <8\uFF08\u672C\u8F6E 3 \u8868\u8D34\u8FB9\uFF09\u3002\u4EBA\u53EF\u6539\u53C2\u6570\u540E\u653E\u884C\u2014\u2014\u56DE\u590D\u503C\u5C06\u8986\u76D6 AI \u8C03\u7528\u5165\u53C2\u3002", input: { placeholder: "\u8F93\u5165\u65B0\u9608\u503C\uFF0C\u5982 8" }, advice: "\u9ED8\u8BA4\u5EFA\u8BAE 8", level: "info" }
];
var AI_ASSETS = [
  {
    id: "K04",
    name: "\u6DF7\u5408\u76EE\u5F55\uFF08\u5B58\u91CF+\u589E\u5F3A\uFF09",
    l4: "\u4E8B\u5B9E",
    l4sub: "\u7ED3\u6784\u5316\u4E8B\u5B9E",
    l5: ["\u5B57\u6BB5", "\u6587\u4EF6"],
    owner: "catalog-lead",
    version: "20261103",
    privacyTag: "\u5185\u90E8",
    admit: { quality: true, owner: true, privacy: true, source: true },
    updated: "2026-11-03",
    scale: "47,375\u884C\xD727\u5217",
    points: ["46,443 \u5B58\u6863 + 932 \u589E\u5F3A", "L1-L5 \u6302\u8F7D\u5173\u7CFB\u5168\u91CF", "\u73AF\u82828 L0 \u663E\u5F0F\u767B\u8BB0\u76F4\u67E5\u6E90"],
    source: "\u4E1A\u52A1\u6570\u636E\u76EE\u5F55_\u6DF7\u540820261103"
  },
  {
    id: "K06",
    name: "\u8865\u5168\u6210\u54C1",
    l4: "\u4E8B\u5B9E",
    l4sub: "\u7ED3\u6784\u5316\u4E8B\u5B9E",
    l5: ["\u5B57\u6BB5"],
    owner: "meta-completer",
    version: "20261103",
    privacyTag: "\u5185\u90E8",
    admit: { quality: true, owner: true, privacy: true, source: true },
    updated: "2026-11-03",
    scale: "56,654\u884C\xD710\u5217",
    points: ["\u8865\u5168\u540E\u5168\u91CF", "\u8865\u5168\u660E\u7EC61,883\xD77", "business_system_name \u4FE1\u53F7\u6E90"],
    source: "\u9700\u8981\u6302\u8F7D\u8868_\u5143\u6570\u636E\u8865\u5168"
  },
  {
    id: "K05",
    name: "\u8BCD\u6839\u8BCD\u5178",
    l4: "\u4E8B\u5B9E",
    l4sub: "\u7ED3\u6784\u5316\u4E8B\u5B9E",
    l5: ["\u5B57\u6BB5"],
    owner: "meta-completer",
    version: "776\u6761-8\u57DF",
    privacyTag: "\u5185\u90E8",
    admit: { quality: true, owner: true, privacy: true, source: true },
    updated: "2026-11-12",
    scale: "8\u57DF776\u6761",
    points: ["\u8D22\u52A1169/\u96F6\u552E154/\u751F\u4EA7143\u2026", "\u6E90\u5FEB\u716759,630\u884C\u5E42\u7B49\u91CD\u5EFA", "S1\u63A8\u65AD\u901A\u9053\u8BCD\u5178"],
    source: "\u8BCD\u6839\u8BCD\u5178/8\u57DFCSV"
  },
  {
    id: "K01",
    name: "\u76EE\u5F55\u951A\u70B9\uFF08614\u6743\u5A01\u6E90\uFF09",
    l4: "\u4E8B\u5B9E",
    l4sub: "\u7ED3\u6784\u5316\u4E8B\u5B9E",
    l5: ["\u5B57\u6BB5"],
    owner: "catalog-lead",
    version: "614",
    privacyTag: "\u5185\u90E8",
    admit: { quality: true, owner: true, privacy: true, source: true },
    updated: "2026-11-12",
    scale: "L1\xD79/L2\xD751/L3\xD7453",
    points: ["\u5168\u5224\u5B9A\u9762\u5BF9\u9F50\u57FA\u51C6", "\u4E0E\u65E7\u53E3\u5F8459/614\u5DEE\u5F02\u5F85\u4E0A\u6E38\u88C1\u5B9A"],
    source: "\u767E\u4E3D\u76EE\u5F55\u951A\u70B9.txt"
  },
  {
    id: "K03",
    name: "\u8868\u753B\u50CF\u57FA\u51C6",
    l4: "\u4E8B\u5B9E",
    l4sub: "\u7ED3\u6784\u5316\u4E8B\u5B9E",
    l5: ["\u6587\u4EF6"],
    owner: "table-profiler",
    version: "v2-20261103",
    privacyTag: "\u5185\u90E8",
    admit: { quality: true, owner: true, privacy: true, source: true },
    updated: "2026-11-03",
    scale: "591\u8868\xD710\u5217",
    points: ["\u4E1A\u52A1412/\u975E\u4E1A\u52A1179", "\u8D28\u68C0PASS\u5BF9\u8D26\u57FA\u51C6"],
    source: "\u8868\u753B\u50CFv2\u7EC8\u7248"
  },
  {
    id: "domain-pack",
    name: "\u57DF\u4E0A\u4E0B\u6587\u5305",
    l4: "\u4E8B\u5B9E",
    l4sub: "\u975E\u7ED3\u6784\u5316\u4E8B\u5B9E",
    l5: ["Chunk", "\u5355\u6761\u8BED\u4E49"],
    owner: "architect",
    version: "\u5185\u5BB9\u5BFB\u5740",
    privacyTag: "\u5185\u90E8",
    admit: { quality: true, owner: true, privacy: true, source: true },
    updated: "2026-11-12",
    scale: "5\u57DFJSON+2654\u884C\u7D22\u5F15",
    points: ["11\u952E\uFF1A\u951A\u70B9/\u7D22\u5F15/\u8BCD\u8868/\u7F3A\u53E3", "\u7248\u672C=\u5185\u5BB9\u786E\u5B9A\u6027\u8BA1\u7B97"],
    source: "\u57DF\u4E0A\u4E0B\u6587\u5305/"
  },
  {
    id: "evals-golden",
    name: "\u9EC4\u91D1\u96C6\uFF08\u8BC4\u6D4B\u8D44\u4EA7\u5316\uFF09",
    l4: "\u8BAD\u7EC3\u6570\u636E\u96C6",
    l4sub: "\u8BC4\u6D4B\u96C6\uFF08SFT/COT\u9A8C\u8BC1\u7528\uFF09",
    l5: ["\u6587\u4EF6", "\u5355\u6761\u8BED\u4E49"],
    owner: "vice-lead-quality",
    version: "35\u7528\u4F8B",
    privacyTag: "\u5185\u90E8",
    admit: { quality: true, owner: true, privacy: true, source: true },
    updated: "2026-11-11",
    scale: "\u5FEB12/\u4E2D12/\u61626+\u53CD\u4F8B9",
    points: ["\u53D8\u66F4\u81EA\u52A8\u56DE\u5F52\u89E6\u53D1\u5668", "\u901A\u8FC7\u7387<100%\u4E0D\u5F97\u4E0A\u7EBF", "2\u4EFD\u6A21\u578B\u5207\u6362\u56DE\u5F52\u62A5\u544A"],
    source: "evals/\u9EC4\u91D1\u96C6/"
  },
  {
    id: "K19",
    name: "\u541E\u5410\u57FA\u7EBF\u6570\u636E\u70B9",
    l4: "\u8BAD\u7EC3\u6570\u636E\u96C6",
    l4sub: "\u5B9E\u6D4B\u57FA\u7EBF\uFF08D1-D4\uFF09",
    l5: ["\u5B57\u6BB5"],
    owner: "catalog-lead",
    version: "V1",
    privacyTag: "\u5185\u90E8",
    admit: { quality: true, owner: true, privacy: true, source: true },
    updated: "2026-11-10",
    scale: "4\u5B9E\u6D4B\u70B9",
    points: ["76\u886813h\u2192224\u886811h", "\u8F6E\u6B21\u22482+\u8DE8\u5E93/6\u516C\u5F0F\u6E90"],
    source: "\u541E\u5410\u57FA\u7EBF\u8868_V1"
  },
  {
    id: "K16",
    name: "\u89C4\u5219\u6B63\u672C\uFF08\u516D\u65CF158\u6761\uFF09",
    l4: "\u4E8B\u7406\u6A21\u578B",
    l4sub: "\u547D\u540D\u6CBB\u7406/\u88C1\u5B9A\u89C4\u5219",
    l5: ["\u5355\u6761\u8BED\u4E49", "Triple"],
    owner: "catalog-lead",
    version: "K16@commit",
    privacyTag: "\u5185\u90E8",
    admit: { quality: true, owner: true, privacy: true, source: true },
    updated: "2026-11-11",
    scale: "R-N36/R-A63/SP7/R-D2/R-O4/R-U46",
    points: ["\u7248\u672C\u951A=commit", "\u56DB\u5C42\u843D\u76D8hash\u76F8\u7B49", "R-U22\u4E09\u5C42\u5206\u79BB\u6837\u677F"],
    source: "\u547D\u540D\u6CBB\u7406\u89C4\u5219.md"
  },
  {
    id: "K18",
    name: "\u65AD\u8A00\u5E93\uFF08AS-01~23\uFF09",
    l4: "\u4E8B\u7406\u6A21\u578B",
    l4sub: "\u673A\u68B0\u9762\u5224\u636E",
    l5: ["\u5355\u6761\u8BED\u4E49"],
    owner: "qc-auditor",
    version: "A0-20261110",
    privacyTag: "\u5185\u90E8",
    admit: { quality: true, owner: true, privacy: true, source: true },
    updated: "2026-11-10",
    scale: "23\u6761\u65AD\u8A00",
    points: ["S8/S9\u540C\u5E93\u540C\u7248\u672C", "\u65E0\u53CD\u4F8B\u4E0D\u5165\u5E93\uFF08\u53CC\u8F6C\u9A8C\u8BC1\uFF09", "\u65AD\u8A00\u5728\u5E93\u2260\u88AB\u6267\u884C"],
    source: "\u65AD\u8A00\u5E93/README"
  },
  {
    id: "K14",
    name: "\u8D28\u68C0\u4E09\u5305\u89C4\u5219",
    l4: "\u4E8B\u7406\u6A21\u578B",
    l4sub: "qc-meta/model/template",
    l5: ["\u5355\u6761\u8BED\u4E49", "\u6587\u4EF6"],
    owner: "qc-auditor",
    version: "K16@acf8399",
    privacyTag: "\u5185\u90E8",
    admit: { quality: true, owner: true, privacy: true, source: true },
    updated: "2026-11-07",
    scale: "\u4E09\u5305+\u603B\u7EB2",
    points: ["\u62BD\u68C0\u226525%\u4E0D\u964D\u7A7F", "R-N1/2/3\u56FA\u5B9AFAIL\u9879", "\u81EA\u8BC1\u4EF6\u4E94\u5217\u5951\u7EA6"],
    source: "qc \u89C4\u5219\u5305/"
  },
  {
    id: "K02",
    name: "BI\u53E3\u5F84\uFF08\u534E\u4E3A\u65B9\u6CD5\u8BBA\uFF09",
    l4: "\u4E8B\u7406\u6A21\u578B",
    l4sub: "\u4E1A\u52A1\u8981\u7D20\u53E3\u5F84",
    l5: ["\u5355\u6761\u8BED\u4E49"],
    owner: "table-profiler",
    version: "p32-p47",
    privacyTag: "\u5185\u90E8",
    admit: { quality: true, owner: true, privacy: true, source: true },
    updated: "2026-11-12",
    scale: "\u5C01\u88C5\u7248+3A",
    points: ["BI=\u4E1A\u52A1\u8981\u7D20\u6743\u5A01\u53E3\u5F84", "\u7269\u7406\u8868\u2192BI\u5F52\u7EB3\u8DEF\u5F84"],
    source: "bi_\u53E3\u5F84\u6750\u6599"
  },
  {
    id: "ADJ",
    name: "\u88C1\u5B9A\u53F0\u8D26\uFF08164\u6761\uFF09",
    l4: "\u63A8\u7406\u7ED3\u679C",
    l4sub: "\u88C1\u5B9A\u5B9E\u4F8B",
    l5: ["\u63A8\u7406\u5B9E\u4F8B"],
    owner: "catalog-lead",
    version: "\u6EDA\u52A8",
    privacyTag: "\u5185\u90E8",
    admit: { quality: true, owner: true, privacy: true, source: true },
    links: ["\u6765\u6E90\u4EFB\u52A1(MUL)", "\u4E8B\u7406(\u6C89\u6DC0\u89C4\u5219R-xx)", "\u884C\u52A8(\u89C4\u5219\u5165\u5E93)", "\u8BC4\u6D4B(\u540C\u7C7B\u76F4\u5224\u7387)"],
    audit: "\u53EF\u5BA1\u8BA1\uFF1A\u53F0\u8D26\u9489commit\u53EF\u590D\u8DD1",
    updated: "2026-11-11",
    scale: "ADJ-01~164",
    points: ["\u95EE\u9898/\u7ED3\u8BBA/\u6C89\u6DC0\u89C4\u5219\u95ED\u73AF", "\u62CD\u677F\u2192R-D2\u7ACB\u5373\u843D\u89C4\u5219", "\u540C\u7C7B\u95EE\u9898\u673A\u5668\u76F4\u5224R-A1~A5"],
    source: "\u88C1\u5B9A\u53F0\u8D26.csv"
  },
  {
    id: "SIM",
    name: "\u6C99\u76D8\u9884\u6F14\u95EE\u9898\u5361",
    l4: "\u63A8\u7406\u7ED3\u679C",
    l4sub: "\u98CE\u9669\u9884\u6D4B\u5B9E\u4F8B",
    l5: ["\u63A8\u7406\u5B9E\u4F8B"],
    owner: "architect",
    version: "P1-P9",
    privacyTag: "\u5185\u90E8",
    admit: { quality: true, owner: true, privacy: true, source: true },
    links: ["\u6765\u6E90\u4EFB\u52A1(\u7F16\u6392\u8349\u6848)", "\u4E8B\u7406(K19/R-U30\u4F9D\u636E)", "\u884C\u52A8(\u8C03\u6574\u5E2D\u4F4D/\u5206\u7247)", "\u8BC4\u6D4B(\u9A8C\u8BC1\u95E8V5/V6/V7)"],
    audit: "\u53EF\u89E3\u91CA\uFF1A\u6BCF\u5361\u5E26\u89C4\u5219\u51FA\u5904",
    updated: "2026-11-13",
    scale: "9\u7C7B\u9884\u6D4B",
    points: ["\u540C\u6E90\u4E92\u8BC1P2(R-U30)", "\u6B7B\u7EBF\u4E0D\u8DB3P7(SP7)", "\u5E26\u5916\u9884\u8B66P9(K19\u5B9E\u6D4B\u5E26)"],
    source: "\u4EFB\u52A1\u4E2D\u5FC3\u6C99\u76D8\u5F15\u64CE"
  },
  {
    id: "DECISION",
    name: "\u51B3\u7B56\u5361\u56DE\u6267\uFF08IM\u5361\uFF09",
    l4: "\u63A8\u7406\u7ED3\u679C",
    l4sub: "\u51B3\u7B56\u5EFA\u8BAE\u5B9E\u4F8B",
    l5: ["\u63A8\u7406\u5B9E\u4F8B"],
    owner: "Mika",
    version: "S17\u516D\u6BB5\u5361",
    privacyTag: "\u5185\u90E8",
    admit: { quality: true, owner: true, privacy: true, source: true },
    links: ["\u6765\u6E90\u4EFB\u52A1(\u5F85\u88C1\u5B9A\u4E8B\u9879)", "\u4E8B\u7406(\u516D\u6BB5\u5361\u7ED3\u6784)", "\u884C\u52A8(\u9009\u9879A/B/C)", "\u8BC4\u6D4B(\u6C89\u6DC0\u89C4\u5219\u8BA1\u6570)"],
    audit: "\u53EF\u63A7\uFF1A\u53EA\u6539\u8FF0\u4E0D\u6539\u5224",
    updated: "2026-11-13",
    scale: "2\u5F20\u5728\u529E",
    points: ["R-D1\u56DE\u4E00\u4E2A\u5B57\u6BCD", "\u56DE\u6267\u5373\u6C89\u6DC0\u89C4\u5219+1", "\u56DB\u65CF\u88C1\u5B9A/S6\u589E\u5E2D\u7B49\u5B9E\u4F8B"],
    source: "\u9A7E\u9A76\u8231IM\u5361"
  }
];

// src/views/Dashboard.tsx
import { jsx, jsxs } from "react/jsx-runtime";
var stateCount = (s) => TASKS.filter((t) => t.state === s).length;
var STATES = ["\u5F85\u786E\u8BA4", "\u88C5\u914D\u4E2D", "\u6392\u961F", "\u6267\u884C\u4E2D", "\u7B49\u5F85\u6F84\u6E05", "\u91CD\u8BD5\u4E2D", "\u5931\u8D25\u5F85\u63A5\u7BA1", "\u5DF2\u5B8C\u6210\u5F85\u5BA1\u5B9A", "\u5DF2\u4EA4\u4ED8"];
var g = TASKS.reduce((a, t) => a + t.green, 0);
var y = TASKS.reduce((a, t) => a + t.yellow, 0);
var r = TASKS.reduce((a, t) => a + t.red, 0);
var tot = Math.max(1, g + y + r);
function Dashboard({ workspaceId }) {
  const KEY = `dgp-dash-${workspaceId || "default"}`;
  const [todos, setTodos] = useState(SEED_TODOS);
  const [todoFilter, setTodoFilter] = useState("\u5168\u90E8");
  const [subs, setSubs] = useState(["\u8D22\u52A1", "\u8DE8\u57DF"]);
  const [board, setBoard] = useState("\u9879\u76EE");
  const [cards, setCards] = useState(SEED_IMCARDS);
  const [decided, setDecided] = useState([]);
  const [customIn, setCustomIn] = useState({});
  useEffect(() => {
    try {
      const raw = localStorage.getItem(KEY);
      if (raw) {
        const d = JSON.parse(raw);
        setTodos(d.todos || SEED_TODOS);
        setSubs(d.subs || ["\u8D22\u52A1", "\u8DE8\u57DF"]);
        setDecided(d.decided || []);
      }
    } catch {
    }
  }, [KEY]);
  const persist = (t = todos, s = subs, dc = decided) => {
    setTodos(t);
    setSubs(s);
    setDecided(dc);
    try {
      localStorage.setItem(KEY, JSON.stringify({ todos: t, subs: s, decided: dc }));
    } catch {
    }
  };
  const toggleTodo = (id) => persist(todos.map((t) => t.id === id ? { ...t, done: !t.done } : t));
  const toggleSub = (d) => {
    const s2 = subs.includes(d) ? subs.filter((x) => x !== d) : [...subs, d];
    const t2 = s2.includes(d) ? [...todos, { id: "sub-" + d + "-" + Date.now() % 1e4, type: "\u8BA2\u9605", title: `[${d}\u57DF] \u65B0\u6279\u6B21\u52A8\u6001\u8BA2\u9605`, meta: "\u8BA2\u9605\u6E90\uFF1A" + d + "\u57DF", due: "\u5B9E\u65F6", done: false }] : todos.filter((t) => !(t.type === "\u8BA2\u9605" && t.meta.includes(d)));
    persist(t2, s2);
  };
  const decide = (id, pick) => persist(todos, subs, [...decided.filter((x) => x.id !== id), { id, pick }]);
  const dropCard = (id) => setCards((cs) => cs.filter((c) => c.id !== id));
  const shown = todos.filter((t) => todoFilter === "\u5168\u90E8" || t.type === todoFilter);
  const undone = todos.filter((t) => !t.done).length;
  return /* @__PURE__ */ jsxs("div", { className: `${platform_default.dashGrid} ${platform_default.scroll}`, children: [
    /* @__PURE__ */ jsxs("div", { className: platform_default.card, style: { gridColumn: "span 12" }, children: [
      /* @__PURE__ */ jsxs("div", { className: platform_default.cardTitle, children: [
        "\u4F53\u7CFB\u5065\u5EB7 \xB7 1\xD7M\xD7N\xB2\xD7K\xD7C \u8BDA\u5B9E\u516C\u5F0F",
        /* @__PURE__ */ jsx("span", { className: platform_default.dim, children: "\u4E58\u6CD5\u6700\u6B8B\u9177\u7684\u6027\u8D28\uFF1A1000\xD70=0 \u2014\u2014 \u77E5\u8BC6K\u4E0E\u6BD4\u8F83\u5668C\u90FD\u80FD\u8BA9\u5168\u5F0F\u5F52\u96F6\uFF0812E\uFF09" })
      ] }),
      /* @__PURE__ */ jsxs("div", { className: platform_default.factors, children: [
        FACTORS.map((f) => /* @__PURE__ */ jsxs("div", { className: `${platform_default.factor} ${f.light !== "green" ? platform_default.redf : ""}`, children: [
          /* @__PURE__ */ jsx("div", { className: platform_default.f, children: f.f }),
          /* @__PURE__ */ jsxs("div", { style: { fontWeight: 600 }, children: [
            f.name,
            " \xB7 ",
            f.value
          ] }),
          /* @__PURE__ */ jsx("div", { className: platform_default.dim, children: f.metric }),
          f.note ? /* @__PURE__ */ jsxs("div", { className: platform_default.dim, style: { color: "#fde047" }, children: [
            "\u26A0 ",
            f.note
          ] }) : null,
          /* @__PURE__ */ jsxs("div", { className: platform_default.dim, children: [
            "\u6E05\u96F6\u6761\u4EF6\uFF1A",
            f.zero
          ] })
        ] }, f.f)),
        KNOW_HEALTH.map((h) => /* @__PURE__ */ jsxs("div", { className: platform_default.health, children: [
          /* @__PURE__ */ jsx("div", { className: platform_default.v, children: h.value }),
          /* @__PURE__ */ jsxs("div", { style: { fontWeight: 600, fontSize: 11 }, children: [
            h.id,
            " ",
            /* @__PURE__ */ jsxs("span", { className: platform_default.dim, children: [
              "\u8B66\u6212",
              h.line
            ] })
          ] })
        ] }, h.id))
      ] })
    ] }),
    /* @__PURE__ */ jsxs("div", { className: platform_default.card, style: { gridColumn: "span 5", display: "flex", flexDirection: "column", minHeight: 0 }, children: [
      /* @__PURE__ */ jsxs("div", { className: platform_default.cardTitle, children: [
        "\u{1F4E5} \u7EDF\u4E00\u5F85\u529E ",
        /* @__PURE__ */ jsxs("span", { className: platform_default.dim, children: [
          "\u5F85\u529E ",
          undone,
          " \u9879"
        ] })
      ] }),
      /* @__PURE__ */ jsx("div", { className: platform_default.tabs, style: { margin: "0 0 8px" }, children: ["\u5168\u90E8", "\u6D3E\u5355", "\u8BA2\u9605"].map((f) => /* @__PURE__ */ jsxs("button", { className: `${platform_default.tab} ${todoFilter === f ? platform_default.tabActive : ""}`, onClick: () => setTodoFilter(f), children: [
        f,
        f !== "\u5168\u90E8" ? `\xB7${todos.filter((t) => t.type === f && !t.done).length}` : ""
      ] }, f)) }),
      /* @__PURE__ */ jsx("div", { className: platform_default.scroll, style: { overflowY: "auto", flex: 1, maxHeight: 260 }, children: shown.map((t) => /* @__PURE__ */ jsxs("div", { className: platform_default.todoItem, style: { opacity: t.done ? 0.45 : 1 }, children: [
        /* @__PURE__ */ jsx("input", { type: "checkbox", checked: t.done, onChange: () => toggleTodo(t.id), style: { accentColor: "#34d399", cursor: "pointer" } }),
        /* @__PURE__ */ jsxs("div", { style: { flex: 1, minWidth: 0 }, children: [
          /* @__PURE__ */ jsx("div", { style: { textDecoration: t.done ? "line-through" : "none", fontSize: 12 }, children: t.title }),
          /* @__PURE__ */ jsxs("div", { className: platform_default.dim, style: { fontSize: 10 }, children: [
            t.meta,
            " \uFF5C ",
            t.due
          ] })
        ] }),
        /* @__PURE__ */ jsx("span", { className: t.type === "\u6D3E\u5355" ? platform_default.tag : `${platform_default.tag} ${platform_default.tagY}`, children: t.type })
      ] }, t.id)) }),
      /* @__PURE__ */ jsxs("div", { style: { borderTop: "1px dashed rgba(255,255,255,.07)", paddingTop: 8, marginTop: 6 }, children: [
        /* @__PURE__ */ jsx("div", { className: platform_default.dim, style: { marginBottom: 5, fontSize: 10.5 }, children: "\u4E2A\u4EBA\u8BA2\u9605\uFF08\u52FE\u9009\u57DF \u2192 \u81EA\u52A8\u751F\u6210\u8BE5\u57DF\u65B0\u6279\u6B21\u5F85\u529E\uFF09" }),
        /* @__PURE__ */ jsx("div", { className: platform_default.row, style: { gap: 5 }, children: DOMAINS.map((d) => /* @__PURE__ */ jsxs("button", { className: `${platform_default.qbtn} ${subs.includes(d) ? platform_default.qbtnOn : ""}`, onClick: () => toggleSub(d), children: [
          subs.includes(d) ? "\u2713 " : "",
          d
        ] }, d)) })
      ] })
    ] }),
    /* @__PURE__ */ jsxs("div", { className: platform_default.card, style: { gridColumn: "span 7", display: "flex", flexDirection: "column", minHeight: 0 }, children: [
      /* @__PURE__ */ jsxs("div", { className: platform_default.cardTitle, children: [
        "\u{1F4AC} IM \u4E92\u52A8\u5361\u7247 ",
        /* @__PURE__ */ jsx("span", { className: platform_default.dim, children: "\u51B3\u7B56/\u98CE\u9669/\u8D85\u652F \u2014\u2014 \u70B9\u9009\u5373\u56DE\u6267" })
      ] }),
      /* @__PURE__ */ jsx("div", { className: platform_default.scroll, style: { overflowY: "auto", flex: 1, maxHeight: 300 }, children: cards.length ? cards.map((c) => {
        const d = decided.find((x) => x.id === c.id);
        return /* @__PURE__ */ jsxs("div", { className: platform_default.imCard, "data-level": c.level, children: [
          /* @__PURE__ */ jsxs("div", { style: { display: "flex", gap: 7, alignItems: "baseline" }, children: [
            /* @__PURE__ */ jsx("span", { className: platform_default.stateBadge, style: { background: c.level === "danger" ? "#ff5d5d" : c.level === "warn" ? "#fde047" : "#38bdf8" }, children: c.kind }),
            /* @__PURE__ */ jsx("b", { style: { fontSize: 12.5 }, children: c.title })
          ] }),
          /* @__PURE__ */ jsx("div", { className: platform_default.dim, style: { margin: "5px 0", fontSize: 11.5, lineHeight: 1.6 }, children: c.body }),
          c.advice ? /* @__PURE__ */ jsxs("div", { style: { fontSize: 11, color: "#7ef0b0", marginBottom: 4 }, children: [
            "\u5EFA\u8BAE\uFF1A",
            c.advice,
            c.kind === "\u51B3\u7B56\u5361" ? "\uFF08R-D1 \u56DE\u4E00\u4E2A\u5B57\u6BCD\u5373\u53EF\uFF09" : ""
          ] }) : null,
          /* @__PURE__ */ jsxs("div", { className: platform_default.row, style: { gap: 5 }, children: [
            d ? /* @__PURE__ */ jsxs("span", { className: platform_default.tag, style: { borderColor: "rgba(52,211,153,.4)" }, children: [
              "\u2705 \u5DF2\u56DE\u6267\uFF1A",
              d.pick,
              " \u2192 \u6C89\u6DC0\u89C4\u5219 +1\uFF08R-D2\uFF09"
            ] }) : c.input ? /* @__PURE__ */ jsxs("span", { style: { display: "flex", gap: 5, alignItems: "center" }, children: [
              /* @__PURE__ */ jsx(
                "input",
                {
                  className: platform_default.inp,
                  style: { width: 150, padding: "4px 8px" },
                  placeholder: c.input.placeholder,
                  value: customIn[c.id] || "",
                  onChange: (e) => setCustomIn({ ...customIn, [c.id]: e.target.value }),
                  onKeyDown: (e) => {
                    if (e.key === "Enter" && customIn[c.id]) decide(c.id, customIn[c.id]);
                  }
                }
              ),
              /* @__PURE__ */ jsx("button", { className: platform_default.qbtn, disabled: !customIn[c.id], onClick: () => decide(c.id, customIn[c.id]), children: "\u6539\u53C2\u9001\u51FA" }),
              /* @__PURE__ */ jsx("span", { className: platform_default.dim, style: { fontSize: 10 }, children: "\u4EBA\u53EF\u6539AI\u5165\u53C2\u540E\u653E\u884C\uFF08interrupt \u8986\u76D6\uFF09" })
            ] }) : (c.options || []).map((o) => /* @__PURE__ */ jsx("button", { className: platform_default.qbtn, onClick: () => c.kind === "\u51B3\u7B56\u5361" ? decide(c.id, o) : o === "\u5FFD\u7565" ? dropCard(c.id) : decide(c.id, o), children: o }, o)),
            d && c.kind === "\u51B3\u7B56\u5361" ? /* @__PURE__ */ jsx("span", { className: platform_default.dim, style: { fontSize: 10, alignSelf: "center" }, children: "\u62CD\u677F\u5DF2\u843D\u89C4\u5219 \xB7 \u540C\u7C7B\u95EE\u9898\u4E0B\u6B21\u673A\u5668\u76F4\u5224\uFF08R-A1~A5\uFF09" }) : null
          ] })
        ] }, c.id);
      }) : /* @__PURE__ */ jsx("div", { className: platform_default.dim, style: { padding: 20, textAlign: "center" }, children: "\u2705 \u5361\u7247\u5168\u90E8\u5904\u7406\u5B8C\u6BD5" }) })
    ] }),
    /* @__PURE__ */ jsxs("div", { className: platform_default.card, style: { gridColumn: "span 12" }, children: [
      /* @__PURE__ */ jsxs("div", { className: platform_default.cardTitle, children: [
        "\u{1F4C8} \u6570\u636E\u770B\u677F",
        /* @__PURE__ */ jsx("div", { className: platform_default.tabs, style: { margin: 0 }, children: ["\u9879\u76EE", "\u6210\u672C", "\u9700\u6C42\u5206\u6790"].map((b) => /* @__PURE__ */ jsx("button", { className: `${platform_default.tab} ${board === b ? platform_default.tabActive : ""}`, onClick: () => setBoard(b), children: b }, b)) })
      ] }),
      board === "\u9879\u76EE" ? /* @__PURE__ */ jsxs("table", { className: platform_default.kTable, children: [
        /* @__PURE__ */ jsx("thead", { children: /* @__PURE__ */ jsxs("tr", { children: [
          /* @__PURE__ */ jsx("th", { children: "\u6279\u6B21" }),
          /* @__PURE__ */ jsx("th", { children: "\u57DF" }),
          /* @__PURE__ */ jsx("th", { children: "\u8868\u6570" }),
          /* @__PURE__ */ jsx("th", { children: "\u72B6\u6001" }),
          /* @__PURE__ */ jsx("th", { style: { width: "30%" }, children: "\u8FDB\u5EA6" }),
          /* @__PURE__ */ jsx("th", { children: "\u6B7B\u7EBF" })
        ] }) }),
        /* @__PURE__ */ jsx("tbody", { children: BOARD_PROJECTS.map((p) => /* @__PURE__ */ jsxs("tr", { children: [
          /* @__PURE__ */ jsx("td", { children: /* @__PURE__ */ jsx("b", { style: { color: "#86e6b8" }, children: p.batch }) }),
          /* @__PURE__ */ jsx("td", { children: p.domain }),
          /* @__PURE__ */ jsx("td", { children: p.tables }),
          /* @__PURE__ */ jsx("td", { children: /* @__PURE__ */ jsx("span", { className: platform_default.stateBadge, style: { background: p.state === "\u5DF2\u4EA4\u4ED8" ? "#37e05a" : p.state === "\u5F85\u5BA1\u5B9A" ? "#b48cff" : "#38bdf8" }, children: p.state }) }),
          /* @__PURE__ */ jsx("td", { children: /* @__PURE__ */ jsx("div", { className: platform_default.progressOuter, style: { margin: 0 }, children: /* @__PURE__ */ jsx("div", { className: platform_default.progressInner, style: { width: `${p.progress}%` } }) }) }),
          /* @__PURE__ */ jsx("td", { className: platform_default.dim, children: p.deadline })
        ] }, p.batch)) })
      ] }) : null,
      board === "\u6210\u672C" ? /* @__PURE__ */ jsx("div", { children: /* @__PURE__ */ jsxs("div", { className: platform_default.row, style: { marginBottom: 10 }, children: [
        /* @__PURE__ */ jsxs("div", { className: platform_default.health, style: { minWidth: 200 }, children: [
          /* @__PURE__ */ jsxs("div", { className: platform_default.v, children: [
            BOARD_COST.usedPct,
            "%"
          ] }),
          /* @__PURE__ */ jsxs("div", { className: platform_default.dim, children: [
            "Token \u65E5\u9884\u7B97 ",
            BOARD_COST.budgetDaily,
            " \u5DF2\u8017"
          ] }),
          /* @__PURE__ */ jsx("div", { className: platform_default.progressOuter, style: { marginTop: 6 }, children: /* @__PURE__ */ jsx("div", { className: platform_default.progressInner, style: { width: `${BOARD_COST.usedPct}%`, background: BOARD_COST.usedPct > 80 ? "#fde047" : void 0 } }) }),
          /* @__PURE__ */ jsx("div", { className: platform_default.dim, style: { marginTop: 4, fontSize: 10 }, children: "80% \u89E6\u53D1\u81EA\u52A8\u505C P3 \u8F6C\u591C\u95F4" })
        ] }),
        /* @__PURE__ */ jsxs("div", { className: platform_default.health, style: { minWidth: 170 }, children: [
          /* @__PURE__ */ jsx("div", { className: platform_default.v, children: "\xA50" }),
          /* @__PURE__ */ jsx("div", { className: platform_default.dim, children: "\u5355\u8868\u6210\u672C\uFF08\u79C1\u6709\u90E8\u7F72 11-11 \u8D77\uFF09" }),
          /* @__PURE__ */ jsxs("div", { className: platform_default.dim, style: { marginTop: 4, fontSize: 10 }, children: [
            "\u539F ",
            BOARD_COST.perTable.split("\u2192")[0],
            " \xB7 ",
            BOARD_COST.audit
          ] })
        ] }),
        /* @__PURE__ */ jsxs("div", { style: { flex: 2, minWidth: 240 }, children: [
          BOARD_COST.tiers.map((t) => /* @__PURE__ */ jsxs("div", { style: { marginBottom: 7 }, children: [
            /* @__PURE__ */ jsxs("div", { style: { fontSize: 11.5, display: "flex", justifyContent: "space-between" }, children: [
              /* @__PURE__ */ jsxs("span", { children: [
                t.name,
                " ",
                /* @__PURE__ */ jsx("span", { className: platform_default.dim, children: t.seats })
              ] }),
              /* @__PURE__ */ jsxs("b", { style: { color: "#86e6b8" }, children: [
                t.share,
                "%"
              ] })
            ] }),
            /* @__PURE__ */ jsx("div", { className: platform_default.progressOuter, style: { marginTop: 3 }, children: /* @__PURE__ */ jsx("div", { className: platform_default.progressInner, style: { width: `${t.share}%` } }) })
          ] }, t.name)),
          /* @__PURE__ */ jsxs("div", { className: platform_default.dim, style: { fontSize: 10 }, children: [
            "\u6392\u4EA7\uFF1A",
            BOARD_COST.trend
          ] })
        ] })
      ] }) }) : null,
      board === "\u9700\u6C42\u5206\u6790" ? /* @__PURE__ */ jsxs("div", { children: [
        /* @__PURE__ */ jsx("div", { className: platform_default.row, style: { marginBottom: 10 }, children: BOARD_DEMAND.domains.map((d) => /* @__PURE__ */ jsxs("div", { className: platform_default.health, style: { minWidth: 130 }, children: [
          /* @__PURE__ */ jsx("div", { className: platform_default.v, children: d.n }),
          /* @__PURE__ */ jsxs("div", { className: platform_default.dim, children: [
            d.d,
            "\u57DF \xB7 \u7D2F\u8BA1\u6302\u8F7D\u8868"
          ] })
        ] }, d.d)) }),
        /* @__PURE__ */ jsxs("div", { className: platform_default.dim, children: [
          "\u8D8B\u52BF\uFF1A",
          BOARD_DEMAND.trend
        ] }),
        /* @__PURE__ */ jsx("div", { style: { marginTop: 6, fontSize: 12 }, children: BOARD_DEMAND.gap })
      ] }) : null
    ] }),
    /* @__PURE__ */ jsxs("div", { className: platform_default.card, style: { gridColumn: "span 7" }, children: [
      /* @__PURE__ */ jsxs("div", { className: platform_default.cardTitle, children: [
        "\u4EFB\u52A1\u961F\u5217\u770B\u677F \xB7 13\u6001\u6536\u655B9\u6001",
        /* @__PURE__ */ jsx("span", { className: platform_default.dim, children: "\u5DF2\u5B8C\u6210\u2260\u5DF2\u4EA4\u4ED8\uFF0C\u4EA4\u4ED8\u5FC5\u7ECF\u4EBA\u786E\u8BA4\u62C5\u8D23\uFF0812A\uFF09" })
      ] }),
      /* @__PURE__ */ jsx("div", { className: platform_default.board, children: STATES.map((s) => /* @__PURE__ */ jsxs("div", { className: platform_default.stateCell, children: [
        /* @__PURE__ */ jsx("div", { className: platform_default.n, style: { color: STATE_COLOR[s] }, children: stateCount(s) }),
        /* @__PURE__ */ jsx("div", { className: platform_default.s, children: s })
      ] }, s)) })
    ] }),
    /* @__PURE__ */ jsxs("div", { className: platform_default.card, style: { gridColumn: "span 5" }, children: [
      /* @__PURE__ */ jsxs("div", { className: platform_default.cardTitle, children: [
        "\u7F6E\u4FE1\u5EA6\u4E09\u6BB5\u5206\u6D41",
        /* @__PURE__ */ jsx("span", { className: platform_default.dim, children: "\u4EBA\u53EA\u6536\u4E09\u7C7B\u5361\uFF0812B\uFF09" })
      ] }),
      /* @__PURE__ */ jsxs("div", { className: platform_default.triBar, children: [
        /* @__PURE__ */ jsx("div", { style: { width: `${g / tot * 100}%`, background: "#37e05a" }, children: g }),
        /* @__PURE__ */ jsx("div", { style: { width: `${y / tot * 100}%`, background: "#ffc94d" }, children: y }),
        /* @__PURE__ */ jsx("div", { style: { width: `${r / tot * 100}%`, background: "#ff5d5d" }, children: r })
      ] }),
      /* @__PURE__ */ jsx("div", { className: platform_default.triLegend, children: CONF.bands.map((b) => /* @__PURE__ */ jsxs("span", { children: [
        /* @__PURE__ */ jsx("span", { className: platform_default.dotC, style: { background: b.color } }),
        b.range
      ] }, b.id)) }),
      /* @__PURE__ */ jsx("div", { className: platform_default.cardTitle, style: { marginTop: 10 }, children: "\u88C1\u5B9A\u4E0E\u6C89\u6DC0 \xB7 \u5931\u8D25\u5B57\u5178" }),
      /* @__PURE__ */ jsxs("div", { className: platform_default.kv, style: { fontSize: 11 }, children: [
        /* @__PURE__ */ jsxs("div", { children: [
          "\u541E\u5410 ",
          ADJ_STATS.hourly,
          " \uFF5C \u6C89\u6DC0 ",
          ADJ_STATS.precipitated,
          " \u6761 \uFF5C \u76F4\u5224\u7387 ",
          ADJ_STATS.machineRate
        ] }),
        FAIL_DICT.map((f) => /* @__PURE__ */ jsxs("div", { className: platform_default.fmRow, children: [
          /* @__PURE__ */ jsxs("span", { children: [
            f.id,
            " ",
            f.name
          ] }),
          /* @__PURE__ */ jsxs("span", { className: platform_default.dim, children: [
            "\xD7",
            f.count,
            " \uFF5C ",
            f.guard
          ] })
        ] }, f.id))
      ] })
    ] })
  ] });
}

// src/views/CapabilityCenter.tsx
import { useState as useState5 } from "react";

// src/views/SkillMarket.tsx
import { useEffect as useEffect2, useState as useState2 } from "react";
import { jsx as jsx2, jsxs as jsxs2 } from "react/jsx-runtime";
var BODY_TPL = "## \u9002\u7528\u573A\u666F\n\u2026\n\n## \u5F00\u59CB\u524D\u68C0\u67E5\n\u2026\n\n## \u6267\u884C\u6B65\u9AA4\n1. \u2026\n\n## \u7ED3\u679C\u63D0\u4EA4\u5F62\u5F0F\n\u2026\n\n## \u505C\u6B62\u5E76\u5411\u6210\u5458\u786E\u8BA4\u7684\u60C5\u51B5\n\u2026";
var DESC_TPL = "\u3010\u505A\u4EC0\u4E48\u3011\u2026\n\u3010\u4F55\u65F6\u7528\u6211\u3011\u2026\n\u3010NOT for\u3011\u2026\uFF08\u8D1F\u89E6\u53D1\uFF1A\u4F55\u65F6\u4E0D\u8981\u52A0\u8F7D\u6211\uFF09";
var blank = () => ({ id: "", name: "", desc: DESC_TPL, domain: "D0", form: "SKILL\u5305", body: BODY_TPL, files: [], version: "1.0.0", custom: true });
function SkillMarket({ workspaceId }) {
  const KEY = `dgp-skills-${workspaceId || "default"}`;
  const [customs, setCustoms] = useState2([]);
  const [overrides, setOverrides] = useState2({});
  const [d, setD] = useState2("D0");
  const [edit, setEdit] = useState2(null);
  useEffect2(() => {
    try {
      const s = JSON.parse(localStorage.getItem(KEY) || "{}");
      setCustoms(s.customs || []);
      setOverrides(s.overrides || {});
    } catch {
    }
  }, [KEY]);
  const persist = (c = customs, o = overrides) => {
    setCustoms(c);
    setOverrides(o);
    try {
      localStorage.setItem(KEY, JSON.stringify({ customs: c, overrides: o }));
    } catch {
    }
  };
  const save = () => {
    if (!edit) return;
    if (!edit.name.trim()) {
      alert("\u6280\u80FD\u540D\u5FC5\u586B");
      return;
    }
    if (edit.id) {
      if (customs.some((x) => x.id === edit.id)) persist(customs.map((x) => x.id === edit.id ? edit : x), overrides);
      else {
        const { id, custom, ...f } = edit;
        persist(customs, { ...overrides, [id]: f });
      }
    } else persist([{ ...edit, id: "sk-" + Date.now().toString(36) }, ...customs], overrides);
    setEdit(null);
  };
  const remove = (id) => persist(customs.filter((x) => x.id !== id), overrides);
  const resetOv = (id) => {
    const o = { ...overrides };
    delete o[id];
    persist(customs, o);
  };
  const dom = SKILL_DOMAINS.find((x) => x.id === d) || SKILL_DOMAINS[0];
  const customsInDom = customs.filter((s) => s.domain === dom.id);
  const builtinInDom = dom.skills;
  const ovOf = (id) => overrides[id] ? { ...SKILL_MAP[id], ...overrides[id] } : SKILL_MAP[id];
  const FILE_HINT = "\u652F\u6301\u6587\u4EF6\uFF08references/templates/scripts \u8DEF\u5F84\u540D\uFF0C\u56DE\u8F66\u6DFB\u52A0\uFF09";
  const Card = ({ sk, builtin, ov }) => /* @__PURE__ */ jsxs2("div", { className: platform_default.skillCard, style: { paddingTop: 14, position: "relative" }, children: [
    /* @__PURE__ */ jsxs2("div", { className: platform_default.editBtn, children: [
      /* @__PURE__ */ jsx2("button", { className: platform_default.xbtn, title: "\u7F16\u8F91", onClick: () => setEdit(builtin ? { ...blank(), id: sk.id, name: sk.name || "", desc: ovOf(sk.id).name !== sk.name ? sk.desc || DESC_TPL : DESC_TPL, domain: dom.id, form: FORM_OF[sk.id] || "SKILL\u5305", body: BODY_TPL, files: [], version: "1.0.0", custom: true, ...overrides[sk.id] || {} } : sk), children: "\u270E" }),
      !builtin ? /* @__PURE__ */ jsx2("button", { className: platform_default.xbtn, title: "\u5220\u9664", onClick: () => remove(sk.id), children: "\u{1F5D1}" }) : null,
      ov ? /* @__PURE__ */ jsx2("button", { className: platform_default.xbtn, title: "\u6062\u590D\u9ED8\u8BA4\uFF08\u5BF9\u6807refresh\u53CD\u5411\uFF09", onClick: () => resetOv(sk.id), children: "\u27F2" }) : null
    ] }),
    /* @__PURE__ */ jsxs2("h4", { style: { color: "#047857", fontSize: 13 }, children: [
      sk.name || sk.id,
      builtin ? /* @__PURE__ */ jsx2("span", { className: platform_default.tag, style: { marginLeft: 8 }, children: "\u5185\u7F6E\xB7\u6258\u7BA1" }) : /* @__PURE__ */ jsx2("span", { className: platform_default.customBadge, children: "\u81EA\u5EFA" }),
      ov ? /* @__PURE__ */ jsx2("span", { className: platform_default.overrideBadge, children: "\u5DF2\u6539" }) : null
    ] }),
    /* @__PURE__ */ jsxs2("div", { className: platform_default.dim, style: { fontSize: 10.5, marginBottom: 5 }, children: [
      sk.id,
      " \uFF5C ",
      sk.form || (builtin ? FORM_OF[sk.id] : "SKILL\u5305"),
      " \uFF5C v",
      sk.version || "\u2014"
    ] }),
    /* @__PURE__ */ jsx2("div", { className: platform_default.kv, children: /* @__PURE__ */ jsx2("div", { style: { whiteSpace: "pre-wrap", fontSize: 11, color: "#475569" }, children: (sk.desc || "").slice(0, 160) }) }),
    /* @__PURE__ */ jsxs2("details", { style: { marginTop: 6 }, children: [
      /* @__PURE__ */ jsx2("summary", { className: platform_default.dim, style: { cursor: "pointer", fontSize: 11 }, children: "SKILL.md\uFF08\u667A\u80FD\u4F53\u6309\u63CF\u8FF0\u5224\u65AD\u4F55\u65F6\u52A0\u8F7D\uFF09" }),
      /* @__PURE__ */ jsx2("div", { style: { whiteSpace: "pre-wrap", fontSize: 10.5, color: "#334155", background: "#f8fafc", borderRadius: 8, padding: 8, marginTop: 5, maxHeight: 200, overflow: "auto" }, children: sk.body || "\uFF08\u672A\u63D0\u4F9B\u6B63\u6587\uFF09" })
    ] }),
    sk.files && sk.files.length ? /* @__PURE__ */ jsxs2("div", { className: platform_default.dim, style: { fontSize: 10, marginTop: 5 }, children: [
      "\u{1F4CE} ",
      sk.files.join(" \uFF5C ")
    ] }) : null
  ] });
  return /* @__PURE__ */ jsxs2("div", { style: { height: "100%", display: "flex", flexDirection: "column", gap: 10 }, children: [
    /* @__PURE__ */ jsxs2("div", { className: platform_default.card, children: [
      /* @__PURE__ */ jsxs2("div", { className: platform_default.cardTitle, children: [
        "\u80FD\u529B\u5E93 \xB7 \u5206\u57DF\u8DEF\u7531\u5165\u53E3",
        /* @__PURE__ */ jsx2("span", { className: platform_default.dim, children: "\u4E24\u7EA7\u5BFB\u5740 + \u81EA\u7531\u7F16\u8F91\uFF08\u5BF9\u6807 Multica Skills\uFF09" })
      ] }),
      /* @__PURE__ */ jsx2("div", { className: platform_default.row, children: SKILL_DOMAINS.map((x) => {
        const n = x.skills.length + customs.filter((s) => s.domain === x.id).length;
        return /* @__PURE__ */ jsxs2("div", { className: `${platform_default.domTile} ${x.id === d ? platform_default.domTileActive : ""}`, onClick: () => setD(x.id), style: { minWidth: 126 }, children: [
          /* @__PURE__ */ jsxs2("div", { style: { fontWeight: 600 }, children: [
            x.id,
            " ",
            x.name
          ] }),
          /* @__PURE__ */ jsx2("div", { className: platform_default.dim, children: n ? `${n} \u5F20\u80FD\u529B\u5361` : x.note })
        ] }, x.id);
      }) })
    ] }),
    /* @__PURE__ */ jsxs2("div", { className: platform_default.card, style: { display: "flex", alignItems: "center", gap: 10 }, children: [
      /* @__PURE__ */ jsxs2("span", { className: platform_default.dim, children: [
        dom.id,
        " ",
        dom.name,
        " \xB7 ",
        customsInDom.length + builtinInDom.length,
        " \u5F20"
      ] }),
      /* @__PURE__ */ jsx2("span", { style: { flex: 1 } }),
      /* @__PURE__ */ jsx2("button", { className: `${platform_default.miniBtn} ${platform_default.miniPrimary}`, onClick: () => setEdit({ ...blank(), domain: dom.id }), children: "\uFF0B \u65B0\u5EFA\u6280\u80FD" })
    ] }),
    /* @__PURE__ */ jsx2("div", { className: platform_default.scroll, style: { overflowY: "auto", flex: 1 }, children: /* @__PURE__ */ jsxs2("div", { className: platform_default.grid, style: { gridTemplateColumns: "repeat(auto-fill, minmax(340px, 1fr))" }, children: [
      customsInDom.map((s) => /* @__PURE__ */ jsx2(Card, { sk: s }, s.id)),
      builtinInDom.map((id) => SKILL_MAP[id] ? /* @__PURE__ */ jsx2(Card, { sk: { id, ...overrides[id] || {} }, builtin: true, ov: !!overrides[id] }, id) : null)
    ] }) }),
    edit ? /* @__PURE__ */ jsx2("div", { className: platform_default.modalMask, onClick: (e) => {
      if (e.target === e.currentTarget) setEdit(null);
    }, children: /* @__PURE__ */ jsxs2("div", { className: platform_default.modal, children: [
      /* @__PURE__ */ jsxs2("div", { className: platform_default.modalHead, children: [
        edit.id ? "\u7F16\u8F91\u6280\u80FD" : "\u65B0\u5EFA\u6280\u80FD",
        /* @__PURE__ */ jsx2("button", { className: platform_default.xbtn, onClick: () => setEdit(null), children: "\u2715" })
      ] }),
      /* @__PURE__ */ jsxs2("div", { className: platform_default.modalBody, children: [
        /* @__PURE__ */ jsxs2("div", { className: platform_default.formRow, children: [
          /* @__PURE__ */ jsx2("div", { className: platform_default.formLabel, children: "\u6280\u80FD\u540D *" }),
          /* @__PURE__ */ jsx2("input", { className: platform_default.formInp, value: edit.name, onChange: (e) => setEdit({ ...edit, name: e.target.value }) })
        ] }),
        /* @__PURE__ */ jsxs2("div", { className: platform_default.formRow, children: [
          /* @__PURE__ */ jsx2("div", { className: platform_default.formLabel, children: "\u63CF\u8FF0\uFF08\u52A0\u8F7D\u4F9D\u636E\uFF09" }),
          /* @__PURE__ */ jsx2("textarea", { className: platform_default.formTa, style: { minHeight: 64 }, value: edit.desc, placeholder: DESC_TPL, onChange: (e) => setEdit({ ...edit, desc: e.target.value }) })
        ] }),
        /* @__PURE__ */ jsxs2("div", { className: platform_default.formRow, children: [
          /* @__PURE__ */ jsx2("div", { className: platform_default.formLabel, children: "\u6240\u5C5E\u57DF" }),
          /* @__PURE__ */ jsx2("select", { className: platform_default.formSel, value: edit.domain, onChange: (e) => setEdit({ ...edit, domain: e.target.value }), children: SKILL_DOMAINS.map((x) => /* @__PURE__ */ jsxs2("option", { value: x.id, children: [
            x.id,
            " ",
            x.name
          ] }, x.id)) })
        ] }),
        /* @__PURE__ */ jsxs2("div", { className: platform_default.formRow, children: [
          /* @__PURE__ */ jsx2("div", { className: platform_default.formLabel, children: "\u5F62\u6001" }),
          /* @__PURE__ */ jsx2("div", { className: platform_default.chipSel, children: ["SKILL\u5305", "CLI\u547D\u4EE4", "MCP\u5DE5\u5177", "\u6DF7\u5408"].map((f) => /* @__PURE__ */ jsx2("span", { className: `${platform_default.chipOpt} ${edit.form === f ? platform_default.chipOptOn : ""}`, onClick: () => setEdit({ ...edit, form: f }), children: f }, f)) })
        ] }),
        /* @__PURE__ */ jsxs2("div", { className: platform_default.formRow, children: [
          /* @__PURE__ */ jsx2("div", { className: platform_default.formLabel, children: "SKILL.md \u6B63\u6587" }),
          /* @__PURE__ */ jsx2("textarea", { className: platform_default.formTa, style: { minHeight: 200 }, value: edit.body, placeholder: BODY_TPL, onChange: (e) => setEdit({ ...edit, body: e.target.value }) })
        ] }),
        /* @__PURE__ */ jsxs2("div", { className: platform_default.formRow, children: [
          /* @__PURE__ */ jsx2("div", { className: platform_default.formLabel, children: "\u652F\u6301\u6587\u4EF6" }),
          /* @__PURE__ */ jsxs2("div", { children: [
            /* @__PURE__ */ jsx2(
              "input",
              {
                className: platform_default.formInp,
                placeholder: FILE_HINT,
                onKeyDown: (e) => {
                  if (e.key === "Enter" && e.currentTarget.value.trim()) {
                    setEdit({ ...edit, files: [...edit.files, e.currentTarget.value.trim()] });
                    e.currentTarget.value = "";
                  }
                }
              }
            ),
            /* @__PURE__ */ jsx2("div", { className: platform_default.chipSel, style: { marginTop: 5 }, children: edit.files.map((f) => /* @__PURE__ */ jsxs2("span", { className: platform_default.chipOpt, onClick: () => setEdit({ ...edit, files: edit.files.filter((x) => x !== f) }), children: [
              f,
              " \u2715"
            ] }, f)) }),
            /* @__PURE__ */ jsx2("div", { className: platform_default.dim, style: { fontSize: 10, marginTop: 4 }, children: "\u5178\u578B\u5E03\u5C40\uFF1Areferences/\u2026 templates/\u2026 scripts/\u2026\uFF08\u4E0E\u4E3B\u6587\u4EF6\u4E00\u540C\u63D0\u4F9B\u7ED9\u667A\u80FD\u4F53\uFF09" })
          ] })
        ] }),
        /* @__PURE__ */ jsxs2("div", { className: platform_default.formRow, children: [
          /* @__PURE__ */ jsx2("div", { className: platform_default.formLabel, children: "\u7248\u672C" }),
          /* @__PURE__ */ jsx2("input", { className: platform_default.formInp, style: { width: 110 }, value: edit.version, onChange: (e) => setEdit({ ...edit, version: e.target.value }) })
        ] })
      ] }),
      /* @__PURE__ */ jsxs2("div", { className: platform_default.modalFoot, children: [
        /* @__PURE__ */ jsx2("button", { className: `${platform_default.miniBtn} ${platform_default.miniGhost}`, onClick: () => setEdit(null), children: "\u53D6\u6D88" }),
        /* @__PURE__ */ jsx2("button", { className: `${platform_default.miniBtn} ${platform_default.miniPrimary}`, onClick: save, children: "\u4FDD\u5B58" })
      ] })
    ] }) }) : null
  ] });
}

// src/views/Knowledge.tsx
import { useState as useState3 } from "react";

// src/libs/catalog.ts
var BELLE_CATALOG = [
  { l1: "\u5546\u54C1\u4F01\u5212\u53CA\u8BBE\u8BA1\u7814\u53D1", l2: [
    { name: "2.2 \u8D8B\u52BF\u6D1E\u5BDF", l3: ["\u5B8F\u89C2\u8D8B\u52BF\u7814\u7A76\u4E0E\u60C5\u62A5\u805A\u5408", "\u6D41\u884C\u8D8B\u52BF\u9884\u6D4B\uFF08\u5BA1\u7F8E\u8F85\u52A9\u578B\uFF09", "\u7ADE\u54C1\u4E0E\u5E02\u573A\u6D1E\u5BDF", "\u6570\u636E\u6D1E\u5BDF\u4E0E\u5206\u6790", "\u8D8B\u52BF\u62A5\u544A\u751F\u6210"] },
    { name: "2.3 \u5546\u54C1\u6218\u7565\u89C4\u5212", l3: ["\u5B63\u5EA6\u5546\u54C1\u7ED3\u6784\u4F01\u5212", "\u6CE2\u6BB5\u4F01\u5212"] },
    { name: "2.4 \u5546\u54C1\u4F01\u5212\u6267\u884C\u4E0E\u590D\u76D8", l3: ["\u5546\u54C1\u4F01\u5212\u8FBE\u6210\u590D\u76D8\u4E0E\u5F52\u56E0"] },
    { name: "3.1 \u8BBE\u8BA1\u8D8B\u52BF\u7814\u7A76", l3: ["\u8BBE\u8BA1\u8D8B\u52BF\u591A\u6A21\u6001\u91C7\u96C6\u4E0E\u8BC6\u522B\uFF08\u5BA1\u7F8E\u8F85\u52A9\u578B\uFF09", "\u8BBE\u8BA1\u8D8B\u52BF\u5206\u6790\uFF08\u5BA1\u7F8E\u8F85\u52A9\u578B\uFF09", "\u8BBE\u8BA1\u8D8B\u52BF\u62A5\u544A\u751F\u6210\uFF08\u5BA1\u7F8E\u8F85\u52A9\u578B\uFF09"] },
    { name: "3.2 \u8BBE\u8BA1\u4F01\u5212", l3: ["\u5B63\u5EA6\u8BBE\u8BA1\u4E3B\u9898\u4F01\u5212\uFF08\u521B\u610F\u8F85\u52A9\u578B\uFF09", "\u7CFB\u5217\u8BBE\u8BA1\u89C4\u5212\u4E0E\u6B3E\u91CF\u914D\u989D\u5206\u914D"] },
    { name: "3.3 \u4EA7\u54C1\u8BBE\u8BA1\u5F00\u53D1", l3: ["\u978B\u7C7B/\u670D\u9970/\u914D\u4EF6 AI \u8F85\u52A9\u8BBE\u8BA1\u751F\u6210\uFF08\u5BA1\u7F8E\u8F85\u52A9\u578B\uFF09"] },
    { name: "3.4 \u6280\u672F\u5DE5\u827A\u5F00\u53D1", l3: ["\u6750\u6599\u8BC4\u4F30\u4E0E\u9009\u6750\u63A8\u8350", "\u5DE5\u827A\u65B9\u6848\u8BC4\u4F30\u4E0E\u5B9A\u578B\u5EFA\u8BAE"] },
    { name: "3.5 \u7248\u578B\u4E0E\u89C4\u683C\u7BA1\u7406", l3: ["\u978B\u6966/\u7248\u578B\u9009\u578B\u4E0E\u590D\u7528\u63A8\u8350"] },
    { name: "3.6 \u8BBE\u8BA1\u6837\u54C1\u8BC4\u5BA1\u4E0E\u786E\u8BA4", l3: ["\u8BBE\u8BA1\u6837\u54C1\u8BC4\u5BA1\u8F85\u52A9\u8BC4\u4F30\uFF08\u8F85\u52A9\u578B\uFF09"] },
    { name: "3.7 \u77E5\u8BC6\u4EA7\u6743\u7BA1\u7406", l3: ["\u8BBE\u8BA1\u77E5\u8BC6\u4EA7\u6743\u98CE\u9669\u68C0\u7D22\u4E0E\u5E03\u5C40", "\u4FB5\u6743\u76D1\u63A7\u4E0E\u7EF4\u6743\u8BC1\u636E\u6784\u5EFA"] }
  ] },
  { l1: "\u54C1\u724C\u521B\u610F\u4E0E\u8425\u9500", l2: [
    { name: "5.1 \u54C1\u724C\u7BA1\u7406", l3: ["\u54C1\u724C\u5065\u5EB7\u5EA6\u8BCA\u65AD\u4E0E\u54C1\u724C\u7B56\u7565\u751F\u6210\uFF08\u8F85\u52A9\uFF09", "\u54C1\u724C\u5B9A\u4F4D\u611F\u77E5\u5206\u6790\uFF08\u6D88\u8D39\u8005\u5FC3\u667A\u8BED\u4E49\u56FE\u8C31\uFF09", "\u54C1\u724C\u89C6\u89C9\u5408\u89C4\u68C0\u6D4B\uFF08VI \u89C4\u8303\u7B26\u5408\u6027\uFF09", "\u54C1\u724C\u4F20\u64AD\u5185\u5BB9\u751F\u6210\u4E0E\u58F0\u91CF\u6548\u679C\u8BC4\u4F30"] },
    { name: "5.2 \u5E02\u573A\u4E0E\u7528\u6237\u6D1E\u5BDF", l3: ["\u8206\u60C5\u76D1\u6D4B\u4E0E\u5371\u673A\u9884\u8B66 \u2605", "\u7ADE\u54C1\u52A8\u6001\u60C5\u62A5\u5206\u6790\uFF08\u8425\u9500\u5411\uFF09", "\u5E02\u573A\u89C4\u6A21\u4E0E\u884C\u4E1A\u8D8B\u52BF\u9884\u6D4B", "\u7528\u6237\u5206\u7FA4\u4E0E\u6807\u7B7E\u4F53\u7CFB\u7BA1\u7406 \u2605", "\u7528\u6237\u753B\u50CF\u4E0E\u9700\u6C42\u6D1E\u5BDF\u751F\u6210", "\u7528\u6237\u6EE1\u610F\u5EA6\u4E0E NPS \u5F52\u56E0\u5206\u6790"] },
    { name: "5.3 \u8425\u9500\u4F01\u5212", l3: ["\u5E74\u5EA6\u8425\u9500\u89C4\u5212\u8F85\u52A9\u751F\u6210\uFF08\u76EE\u6807\u5206\u89E3\u4E0E\u9884\u7B97\u603B\u76D8\uFF0C\u8F85\u52A9\uFF09", "\u8425\u9500\u65E5\u5386\u4E0E\u8282\u70B9\u8282\u594F\u63A8\u8350", "\u8425\u9500\u7EC4\u5408\u7B56\u7565\u4EFF\u771F\u4E0E\u4F18\u5316\uFF08\u6E20\u9053\xD7\u6D3B\u52A8\xD7\u4EF7\u683C\u5E26\uFF09"] },
    { name: "5.4 \u6574\u5408\u8425\u9500", l3: ["\u8425\u9500\u5168\u6848\u667A\u80FD\u7B56\u5212\uFF08\u65B9\u6848\u751F\u6210\uFF0C\u8F85\u52A9\uFF09", "\u8425\u9500\u9879\u76EE\u6267\u884C\u98CE\u9669\u9884\u8B66\uFF08\u8FDB\u5EA6/\u8D39\u7528\u504F\u5DEE\uFF09", "\u8DE8\u6E20\u9053\u6D3B\u52A8\u6392\u671F\u4E0E\u8D44\u6E90\u51B2\u7A81\u68C0\u6D4B", "\u8425\u9500\u590D\u76D8\u5F52\u56E0\u62A5\u544A\u751F\u6210"] },
    { name: "5.5 \u5185\u5BB9\u8425\u9500", l3: ["AIGC \u7D20\u6750\u5DE5\u5382\uFF08\u56FE\u6587/\u77ED\u89C6\u9891\u811A\u672C/\u8BE6\u60C5\u9875\u6279\u91CF\u751F\u6210\uFF09\u2605", "\u8425\u9500\u5185\u5BB9\u5408\u89C4\u68C0\u6D4B\uFF08\u5E7F\u544A\u6CD5/\u6781\u9650\u8BCD/\u77E5\u8BC6\u4EA7\u6743\uFF09", "\u8FBE\u4EBA\u667A\u80FD\u7B5B\u9009\u4E0E\u6295\u653E\u5339\u914D", "\u8FBE\u4EBA\u6295\u653E\u6548\u679C\u5F52\u56E0\u4E0E\u865A\u5047\u6570\u636E\u8BC6\u522B\uFF08\u5237\u91CF/\u6C34\u519B\u68C0\u6D4B\uFF09"] },
    { name: "5.6 \u6570\u5B57\u8425\u9500\u4E0E\u5A92\u4ECB\u6295\u653E", l3: ["\u5A92\u4ECB\u7EC4\u5408\u7B56\u7565\u4E0E\u9884\u7B97\u5206\u914D\u4F18\u5316\uFF08MMM\uFF09", "\u6295\u653E\u53D7\u4F17\u7B56\u7565\u4E0E\u4EBA\u7FA4\u5305\u63A8\u8350", "\u5E7F\u544A\u521B\u610F\u751F\u6210\uFF08AIGC \u7D20\u6750\u8D5B\u9A6C\uFF09", "\u521B\u610F\u6548\u679C\u9884\u6D4B\u4E0E\u7D20\u6750\u4F18\u9009\uFF08CTR/CVR \u9884\u4F30\uFF09", "\u6295\u653E\u667A\u80FD\u51FA\u4EF7\u4E0E\u81EA\u52A8\u8C03\u4EF7 \u2605", "\u6295\u653E\u5F02\u5E38\u68C0\u6D4B\u4E0E\u6D41\u91CF\u53CD\u4F5C\u5F0A\uFF08\u6D88\u8017\u5F02\u5E38/\u6548\u679C\u52A3\u5316\uFF09"] },
    { name: "5.7 \u79C1\u57DF\u8425\u9500\u4E0E\u7528\u6237\u8FD0\u8425", l3: ["\u79C1\u57DF\u7528\u6237\u65C5\u7A0B\u4E0E\u81EA\u52A8\u5316\u89E6\u8FBE\u7F16\u6392", "\u793E\u7FA4\u8FD0\u8425\u5185\u5BB9\u52A9\u624B\uFF08\u8F85\u52A9\u578B\u53EF\u6807\uFF09", "\u4F1A\u5458\u5206\u5C42\u4E0E\u6743\u76CA\u667A\u80FD\u63A8\u8350", "\u7528\u6237\u6D41\u5931\u9884\u8B66\u4E0E\u53EC\u56DE\u7B56\u7565"] },
    { name: "5.8 \u8425\u9500\u7EE9\u6548\u7BA1\u7406", l3: ["\u8425\u9500\u7D20\u6750\u667A\u80FD\u6253\u6807\u4E0E\u68C0\u7D22\u63A8\u8350", "\u8425\u9500\u6307\u6807\u5F02\u52A8\u5F52\u56E0 \u2605", "\u8425\u9500\u6570\u636E\u8D44\u4EA7\u7F16\u76EE\u4E0E\u53E3\u5F84\u6CBB\u7406", "\u8425\u9500 ROI \u5F52\u56E0\uFF08MTA/MMM\uFF09\u2605", "\u6E20\u9053\u4E0E\u4EE3\u7406\u5546\u7EE9\u6548\u5BF9\u6807\u8BC4\u7EA7"] }
  ] },
  { l1: "\u9884\u7B97\u4E0E\u7ECF\u8425\u8BA1\u5212", l2: [
    { name: "1.1 \u5E74\u5EA6\u9884\u7B97\u7F16\u5236", l3: ["\u5F00\u5173\u5E97\u4EF7\u503C\u8BC4\u4F30", "\u5F00\u5E97\u9009\u5740\u63A8\u8350", "\u6536\u5165\u9884\u7B97\u9884\u6D4B", "\u5546\u54C1\u9884\u7B97\uFF08OTB \u603B\u91CF\uFF09\u6D4B\u7B97", "\u8D39\u7528\u9884\u7B97\u9884\u6D4B\u4E0E\u8D39\u7528\u6807\u51C6\u63A8\u8350"] },
    { name: "1.2 \u6EDA\u52A8\u8BA1\u5212\u4E0E\u63A7\u5236", l3: ["OTB \u6708\u5EA6\u6EDA\u52A8\u9884\u6D4B\u4E0E\u8C03\u6574\u5EFA\u8BAE"] }
  ] },
  { l1: "\u5546\u54C1\u91C7\u8D2D", l2: [
    { name: "4.2 \u91C7\u8D2D", l3: ["\u4F9B\u5E94\u5546\u5BFB\u6E90\u7B5B\u9009", "\u4F9B\u5E94\u5546\u4E0E\u54C1\u724C\u8D44\u8D28\u6838\u9A8C", "\u4F9B\u5E94\u5546\u9A8C\u5382\u8BC4\u4F30", "\u4F9B\u5E94\u5546\u7EE9\u6548\u8BC4\u4EF7\u4E0E\u5B9A\u7EA7", "\u4F9B\u5E94\u5546\u8FDD\u7EA6\u7F5A\u6B3E\u5224\u5B9A", "\u8BE2\u62A5\u8BAE\u4EF7\u4E0E\u6838\u4EF7", "\u91C7\u8D2D\u5408\u540C\u5BA1\u67E5", "BOM \u7F16\u5236\u4E0E\u5206\u89E3\u6821\u9A8C", "MRP \u7269\u6599\u9700\u6C42\u6D4B\u7B97", "\u96C6\u4E2D\u91C7\u8D2D\u9700\u6C42\u8BC4\u5BA1", "\u62DB\u6295\u6807\u8BC4\u5BA1"] },
    { name: "4.3 \u91C7\u8D2D\u6267\u884C", l3: ["\u5305\u88C5\u4E0E\u6807\u7B7E\u5408\u89C4\u8BBE\u8BA1", "\u91C7\u8D2D\u5206\u7BB1\u914D\u6BD4", "\u8D27\u671F\u7BA1\u7406\u4E0E\u4EA4\u671F\u9884\u8B66", "\u68C0\u6D4B\u6807\u51C6\u7BA1\u7406", "\u8D28\u91CF\u68C0\u9A8C\u5224\u5B9A", "\u8D28\u91CF\u7A3D\u67E5", "\u4E0D\u5408\u683C\u539F\u56E0\u5206\u6790", "\u4E09\u5355\u5339\u914D\u4E0E\u7ED3\u7B97\u5BF9\u8D26"] }
  ] },
  { l1: "\u751F\u4EA7\u5236\u9020", l2: [
    { name: "4.1 \u8BA1\u5212", l3: ["\u9700\u6C42\u9884\u6D4B", "\u5E02\u573A\u8D8B\u52BF\u9884\u6D4B", "S&OP \u4F9B\u9700\u5E73\u8861\u51B3\u7B56", "\u518D\u8BA2\u8D2D\u4E0E\u8865\u8D27\u51B3\u7B56", "\u91C7\u8D2D\u8BA1\u5212", "\u751F\u4EA7\u8BA1\u5212\u4E0E\u6392\u7A0B", "\u7269\u6D41\u8FD0\u8F93\u8BA1\u5212\u4E0E\u627F\u8FD0\u65B9\u5F0F\u9009\u62E9"] },
    { name: "4.4 \u5236\u9020", l3: ["\u8BA2\u5355\u5206\u5355", "\u751F\u4EA7\u53D8\u66F4\u4E0E\u8865\u6599\u6838\u5B9A", "\u8BBE\u5907\u9884\u6D4B\u6027\u7EF4\u62A4"] },
    { name: "4.5 \u4EA4\u4ED8", l3: ["\u4ED3\u50A8\u50A8\u4F4D\u4E0E\u88C5\u8F7D\u4F18\u5316", "\u5E93\u5B58\u76D8\u70B9\u5DEE\u5F02\u5206\u6790", "\u7269\u6D41\u5728\u9014\u5F02\u5E38\u4E0E\u4EA4\u4ED8\u9A8C\u6536"] }
  ] },
  { l1: "\u96F6\u552E", l2: [
    { name: "6.1 \u5546\u54C1\u8D44\u6599\u7BA1\u7406", l3: ["\u5546\u54C1\u7D20\u6750\u751F\u6210\u4E0E\u7EF4\u62A4\uFF08\u4E3B\u56FE/\u8BE6\u60C5\u56FE/FAB\uFF09"] },
    { name: "6.2 \u5546\u54C1\u751F\u547D\u5468\u671F\u7BA1\u7406", l3: ["\u5E97\u8D27\u6807\u7B7E\u786E\u8BA4\uFF08\u9996\u8BA2/\u8FED\u4EE3\uFF09", "\u8BA2\u8D27\u4E0E\u8FED\u4EE3\u91CF\u8BA1\u5212", "\u9009\u6B3E\u8BC4\u7EA7\uFF08\u9996\u8BA2/\u8FED\u4EE3\uFF09", "\u94FA\u8D27\u4E0E\u4E0A\u67DC\u8282\u594F\u8BA1\u5212", "\u8865\u8D27\u7A7A\u95F4\u786E\u8BA4", "\u5355\u54C1\u5206\u6790\u4E0E\u5F00\u653E\u6B3E\u4E0B\u8FBE\uFF08\u8865\u8D27\u91CF\u9884\u6D4B\uFF09", "\u9500\u5B58\u7ED3\u6784\u5206\u6790\uFF08\u5E97\u94FA/\u5168\u56FD\uFF0C\u8C03\u8D27\u4E0E O2O \u4F9D\u636E\uFF09", "\u8C03\u8D27\u76EE\u6807\u4E0E\u6307\u4EE4\u751F\u6210\uFF08\u57DF\u5185\u8C03\u8D27\uFF09", "\u7EBF\u4E0B\u8C03\u7EBF\u4E0A\uFF08O2O\uFF09\u8C03\u8D27\u65B9\u6848", "\u4EF7\u683C\u548C\u7ED3\u6784\u5206\u6790\u53CA\u4EF7\u683C\u7BA1\u63A7\u7B56\u7565", "\u8C03\u4EF7\u5EFA\u8BAE\u4E0E\u5BA1\u6279"] },
    { name: "6.3 \u5E93\u5B58\u4E0E\u5904\u7F6E\u7BA1\u7406", l3: ["\u5E93\u5B58\u5DEE\u5F02\u8BA4\u8D23\u5F52\u56E0", "\u6B8B\u6B21\u4E0E\u8FD4\u4FEE\u54C1\u8D28\u9274\u5B9A\uFF08\u5BA2\u6B8B/\u95E8\u5E97\u6B8B\u6B21/\u7EF4\u4FEE\u9274\u5B9A\uFF09"] },
    { name: "6.4 \u6279\u53D1\u7BA1\u7406", l3: ["\u6279\u53D1\u5BA2\u6237\u4F59\u989D\u8D44\u8D28\u5BA1\u6838"] },
    { name: "7.1 \u6E20\u9053\u7BA1\u7406", l3: ["\u5F00\u5E97\u8BC4\u4F30\u4E0E\u9009\u5740\u9500\u552E\u9884\u6D4B \u2605", "\u5173\u5E97\u8BC4\u4F30\u4E0E\u6B62\u635F\u51B3\u7B56 \u2605", "\u8C03\u6539\u5E97\u65B9\u6848\u8BC4\u4F30\u4E0E\u6536\u76CA\u9884\u6D4B", "\u6E20\u9053\u5408\u540C\u6761\u6B3E\u4E0E\u88C5\u4FEE\u9020\u4EF7\u667A\u80FD\u5BA1\u67E5"] },
    { name: "7.2 \u7EBF\u4E0B\u95E8\u5E97\u8FD0\u8425", l3: ["\u95E8\u5E97\u9500\u552E\u9884\u6D4B\uFF08\u65E5/\u5468/\u5E97-SKU \u7EA7\uFF09\u2605", "\u95E8\u5E97\u9500\u552E\u5F52\u56E0\u7B80\u62A5\uFF08\u5E97\u957F AI \u52A9\u624B\xB7\u7EC4\u4EF6\u4E00\uFF09\u2605", "\u95E8\u5E97\u8D27\u54C1\u8BCA\u65AD\uFF1A\u65AD\u7801/\u6EDE\u9500/\u7ED3\u6784\uFF08\u5E97\u957F AI \u52A9\u624B\xB7\u7EC4\u4EF6\u4E8C\uFF09\u2605", "\u95E8\u5E97\u667A\u80FD\u6392\u73ED\uFF08\u5E97\u957F AI \u52A9\u624B\xB7\u7EC4\u4EF6\u4E09\uFF09\u2605", "\u95E8\u5E97\u9648\u5217\u63A8\u8350\u4E0E\u51FA\u6837\u7EC4\u5408 \u2605", "\u5DE1\u5E97\u667A\u80FD\u68C0\u67E5\uFF08\u9648\u5217/\u5E97\u52A1\u56FE\u50CF\u5408\u89C4\u68C0\u6D4B\uFF09"] },
    { name: "7.3 \u7EBF\u4E0A\u7535\u5546\u8FD0\u8425", l3: ["\u7535\u5546\u5546\u54C1\u8FD0\u8425\u4F18\u5316\uFF08\u9009\u54C1/\u6807\u9898/\u641C\u7D22\u6D41\u91CF\u5361\u4F4D\uFF09", "\u7535\u5546\u5E97\u94FA\u7ECF\u8425\u8BCA\u65AD\uFF08\u6D41\u91CF/\u8F6C\u5316\u6F0F\u6597/\u5927\u4FC3\u8282\u594F\uFF09", "\u7535\u5546\u8425\u9500\u6D3B\u52A8\u7B56\u5212\u4E0E\u6548\u679C\u590D\u76D8", "\u667A\u80FD\u5BA2\u670D\u4E0E\u552E\u540E\u5DE5\u5355\u667A\u80FD\u5904\u7F6E"] },
    { name: "7.4 \u5176\u4ED6\u8FD0\u8425", l3: ["\u5206\u9500\u4E0E\u6279\u53D1\u7EC8\u7AEF\u52A8\u9500\u5206\u6790\uFF08\u542B\u7A9C\u8D27\u68C0\u6D4B\uFF09"] }
  ] },
  { l1: "\u8D22\u52A1\u7BA1\u7406", l2: [
    { name: "8.1 \u8D22\u52A1\u4E3B\u6570\u636E", l3: ["\u8D22\u52A1\u4E3B\u6570\u636E\u67E5\u91CD\u4E0E\u53E3\u5F84\u4E00\u81F4\u6027\u68C0\u6838", "\u4F9B\u5E94\u5546&\u5BA2\u6237\u6536\u4ED8\u6B3E\u8D26\u6237\u53D8\u66F4\u6838\u9A8C\uFF08\u53CD\u6B3A\u8BC8\uFF09", "\u5E97\u94FA&\u90E8\u95E8\u8D39\u7528\u5206\u644A\u4E0E\u76C8\u5229\u6838\u7B97\u6A21\u62DF", "\u7528\u5370\u6587\u4EF6\u5408\u89C4\u6838\u9A8C\uFF08\u8F85\u52A9\uFF09"] },
    { name: "8.2 \u603B\u5E10\u53CA\u51ED\u8BC1\u5F15\u64CE", l3: ["\u4E1A\u8D22\u79D1\u76EE\u667A\u80FD\u6620\u5C04", "\u4F1A\u8BA1\u51ED\u8BC1\u5F02\u5E38\u68C0\u6D4B\u4E0E\u62E6\u622A", "\u5173\u8D26\u68C0\u67E5\u6E05\u5355\u4E0E\u671F\u672B\u7ED3\u8F6C\u5EFA\u8BAE\uFF08\u8F85\u52A9\uFF09", "\u5F80\u6765\u8D26\u9F84\u4E0E\u957F\u671F\u6302\u8D26\u6E05\u7406\u5EFA\u8BAE\uFF08\u8F85\u52A9\uFF09"] },
    { name: "8.3 \u6863\u6848\u7BA1\u7406", l3: ["\u4F1A\u8BA1\u6863\u6848\u667A\u80FD\u91C7\u96C6\u4E0E\u81EA\u52A8\u5206\u7C7B\u5F52\u6863", "\u6863\u6848\u5230\u671F\u9274\u5B9A\u4E0E\u9500\u6BC1\u5408\u89C4\uFF08\u8F85\u52A9\uFF09", "\u4F1A\u8BA1\u6863\u6848\u667A\u80FD\u68C0\u7D22\u4E0E\u95EE\u7B54", "\u5BA1\u8BA1\u68C0\u67E5\u53D6\u8BC1\u652F\u6491\uFF08\u8F85\u52A9\uFF09"] },
    { name: "8.4 \u5408\u5E76\u62A5\u8868", l3: ["\u5408\u5E76\u8303\u56F4\u4E0E\u6295\u8D44\u5173\u7CFB\u6821\u9A8C", "\u62B5\u9500\u5206\u5F55\u667A\u80FD\u751F\u6210\u4E0E\u5408\u5E76\u52FE\u7A3D", "\u5408\u5E76\u62A5\u8868\u5BA1\u9605\u5F02\u5E38\u68C0\u6D4B", "\u9644\u6CE8\u62AB\u9732\u5E95\u7A3F\u751F\u6210\u4E0E\u53E3\u5F84\u6838\u9A8C\uFF08\u8F85\u52A9\uFF09"] },
    { name: "8.5 \u7BA1\u7406\u62A5\u8868", l3: ["\u7BA1\u7406\u62A5\u8868\u6307\u6807\u4F53\u7CFB\u672C\u4F53\uFF08\u6218\u7565\u5FC5\u5EFA\uFF09", "\u7EBF\u4E0A\u7EBF\u4E0B\u62A5\u8868\u53E3\u5F84\u4E00\u81F4\u6027\u8BCA\u65AD", "\u7BA1\u62A5\u5F02\u52A8\u5F52\u56E0\u4E0E\u7ECF\u8425\u89E3\u8BFB", "\u7075\u6D3B\u62A5\u8868\u81EA\u7136\u8BED\u8A00\u53D6\u6570NL2SQL\uFF08\u8F85\u52A9\uFF09"] },
    { name: "8.6 \u7ED3\u7B97\u7BA1\u7406", l3: ["\u7ED3\u7B97\u5BF9\u8D26\u5DEE\u5F02\u5F52\u56E0\uFF08\u5BA2\u6237\u5BF9\u8D26+\u7535\u5546\u4E09\u65B9\u7A3D\u6838\uFF09", "\u5E94\u6536\u574F\u8D26\u98CE\u9669\u8BC4\u5206", "\u8FDB\u9879\u53D1\u7968\u8BC6\u522B\u9A8C\u771F\u67E5\u91CD", "\u4E09\u5355\u5339\u914D\uFF08\u8BA2\u5355-\u6536\u8D27-\u53D1\u7968\uFF09", "\u5B58\u8D27\u6210\u672C\u6BDB\u5229\u7387\u5F52\u56E0", "\u5B58\u8D27\u8DCC\u4EF7\u51C6\u5907\u5EFA\u8BAE", "\u6536\u5165\u786E\u8BA4\u5224\u5B9A"] },
    { name: "8.7 \u8D44\u91D1\u7BA1\u7406", l3: ["\u4ED8\u6B3E\u5BA1\u6838\u667A\u80FD\u6838\u9A8C", "\u4ED8\u6B3E\u6392\u7A0B\u4E0E\u4ED8\u6B3E\u6761\u6B3E\u4F18\u5316", "\u8D44\u91D1\u6C60\u5934\u5BF8\u9884\u6D4B\u4E0E\u5F52\u96C6\u5EFA\u8BAE", "\u94F6\u884C\u8D26\u6237\u76D1\u6D4B\u4E0E\u5F02\u5E38\u9884\u8B66", "\u94F6\u4F01\u5BF9\u8D26\u4E0E\u672A\u8FBE\u8D26\u9879\u5F52\u56E0"] },
    { name: "8.8 \u7A0E\u52A1\u7BA1\u7406", l3: ["\u9500\u9879\u7A0E\u7801\u5339\u914D\u4E0E\u5F00\u7968\u6838\u9A8C", "\u7EB3\u7A0E\u7533\u62A5\u5E95\u7A3F\u751F\u6210\u4E0E\u7A0E\u8D1F\u6D4B\u7B97"] }
  ] },
  { l1: "\u4EBA\u529B\u8D44\u6E90", l2: [
    { name: "9.1 \u7EC4\u7EC7\u7BA1\u7406", l3: ["\u7EC4\u7EC7\u6807\u7B7E\u667A\u80FD\u751F\u6210\u4E0E\u7EF4\u62A4", "\u8425\u8FD0\u7BA1\u5E97\u7F16\u5236\u6D4B\u7B97\uFF08\u5F85\u4E1A\u52A1\u786E\u8BA4\uFF09"] },
    { name: "9.2 \u4EBA\u5458\u7BA1\u7406", l3: ["\u4EBA\u4E8B\u6D41\u7A0B\u5F02\u5E38\u68C0\u6D4B", "\u79BB\u804C\u98CE\u9669\u9884\u8B66\u4E0E\u4FDD\u7559\u5EFA\u8BAE", "\u5458\u5DE5\u6863\u6848\u4E3B\u6570\u636E\u8D28\u91CF\u68C0\u6D4B", "\u52B3\u52A8\u5408\u540C\u667A\u80FD\u5BA1\u9A8C\u4E0E\u5230\u671F\u7BA1\u7406", "\u4EBA\u4E8B\u7A3D\u6838\u4EA4\u53C9\u6838\u9A8C"] },
    { name: "9.3 \u8003\u52E4\u7BA1\u7406", l3: ["\u95E8\u5E97\u667A\u80FD\u6392\u73ED\u4F18\u5316", "\u8003\u52E4\u5F02\u5E38\u68C0\u6D4B"] },
    { name: "9.4 \u4F63\u91D1\u7BA1\u7406", l3: ["\u9500\u552E\u76EE\u6807\u6D4B\u7B97\u4E0E\u5206\u89E3", "\u4F63\u91D1\u8BA1\u7B97\u6838\u9A8C", "\u9500\u552E\u4E1A\u7EE9\u5F52\u5C5E\u6838\u5B9A\u4E0E\u5F02\u5E38\u68C0\u6D4B"] },
    { name: "9.5 \u85AA\u916C\u7BA1\u7406", l3: ["\u5B9A\u85AA\u5EFA\u8BAE\u6D4B\u7B97\uFF08\u8F85\u52A9\u578B\uFF09", "\u8C03\u85AA\u5305\u5E72\u65B9\u6848\u6A21\u62DF\uFF08\u8F85\u52A9\u578B\uFF09", "\u85AA\u916C\u8BA1\u7B97\u5F02\u5E38\u68C0\u6D4B", "\u4EBA\u529B\u6210\u672C\u5206\u6790\u4E0E\u9884\u6D4B"] },
    { name: "9.6 \u57F9\u8BAD", l3: ["\u8BFE\u7A0B\u667A\u80FD\u751F\u6210\u4E0E\u63A8\u8350", "\u5B9E\u64CD\u4F5C\u4E1A\u667A\u80FD\u8BC4\u9605", "\u5B66\u4E60\u8DEF\u5F84\u89C4\u5212\u4E0E\u8FDB\u5EA6\u9884\u8B66", "\u8003\u8BD5\u667A\u80FD\u7EC4\u5377\u4E0E\u76D1\u8003\u9632\u4F5C\u5F0A"] },
    { name: "9.7 OA", l3: ["\u53D1\u7968\u667A\u80FD\u5BA1\u9A8C"] },
    { name: "9.8 \u62DB\u8058\u7BA1\u7406", l3: ["\u7B80\u5386\u7B5B\u9009\u4E0E\u4EBA\u5C97\u5339\u914D", "\u804C\u4F4DJD\u667A\u80FD\u751F\u6210\u4E0E\u4EFB\u804C\u8981\u6C42\u89E3\u6790\uFF08\u8F85\u52A9\u578B\uFF09", "\u4EBA\u624D\u5E93\u667A\u80FD\u68C0\u7D22\u4E0E\u6FC0\u6D3B"] },
    { name: "9.9 \u4EBA\u624D\u53D1\u5C55", l3: ["\u4EFB\u804C\u8D44\u683C\u6838\u9A8C\u4E0E\u6807\u51C6\u89E3\u6790", "\u80FD\u529B\u6D4B\u8BC4\u7EC4\u5377\u4E0E\u8BC4\u9605", "\u4EBA\u624D\u76D8\u70B9\u6821\u51C6\u4E0E\u7EE7\u4EFB\u6620\u5C04\uFF08\u8F85\u52A9\u578B\uFF09", "\u4EBA\u624D\u753B\u50CF\u751F\u6210\u4E0E\u7EF4\u62A4\uFF08\u5DF2\u6709\u767B\u8BB0L0\uFF09", "\u4EBA\u624D\u6807\u7B7E\u751F\u6210"] },
    { name: "9.10 \u7EE9\u6548\u7BA1\u7406", l3: ["\u7EC4\u7EC7\u7EE9\u6548\u5206\u6790\u4E0E\u76EE\u6807\u6821\u51C6", "\u7EE9\u6548\u7ED3\u679C\u5206\u5E03\u6D4B\u7B97\u4E0E\u5E94\u7528\u5EFA\u8BAE\uFF08\u8F85\u52A9\u578B\uFF09"] },
    { name: "9.11 \u798F\u5229\u7BA1\u7406", l3: [] }
  ] },
  { l1: "\u4FE1\u606F\u79D1\u6280", l2: [
    { name: "10.1 \u7BA1\u7406\u4E1A\u52A1\u7528\u6237\u5173\u7CFB", l3: ["IT\u5BA2\u6237\u9700\u6C42\u4FE1\u53F7\u6316\u6398", "IT\u5BA2\u6237\u80FD\u529B\u4E0E\u73AF\u5883\u8BC4\u4F30", "IT\u8D44\u4EA7\u76D8\u70B9\u4E0E\u8D44\u6E90\u9700\u6C42\u8BC4\u4F30", "IT\u670D\u52A1\u9700\u6C42\u9884\u6D4B", "IT\u673A\u4F1A\u8BC6\u522B\u4E0E\u4F18\u5148\u7EA7\u8BC4\u5206", "\u53D8\u9769\u65B9\u6848\u4E0E\u4E1A\u52A1\u6848\u4F8B\u751F\u6210\uFF08\u8F85\u52A9\uFF09", "IT\u670D\u52A1\u8425\u9500\u4E0E\u5BA3\u4F20\u5185\u5BB9\u751F\u6210", "SLA\u7EE9\u6548\u8BC4\u4F30\u4E0E\u6307\u6807\u63A8\u8350", "\u670D\u52A1\u7EE9\u6548\u95EE\u9898\u8BCA\u65AD\u4E0E\u6539\u8FDB\u5EFA\u8BAE", "\u5BA2\u6237\u53CD\u9988\u6EE1\u610F\u5EA6\u5206\u6790", "IT\u670D\u52A1\u76EE\u5F55\u6761\u76EE\u667A\u80FD\u7EF4\u62A4"] },
    { name: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", l3: ["IT\u6218\u7565\u60C5\u62A5\u6784\u5EFA\u4E0E\u5A01\u80C1\u673A\u4F1A\u8BC6\u522B", "\u65B0\u5174\u6280\u672F\u76D1\u63A7\u4E0E\u6280\u672F\u96F7\u8FBE\u6620\u5C04", "\u6570\u5B57\u5316\u8F6C\u578B\u6218\u7565\u8349\u6848\u751F\u6210\uFF08\u8F85\u52A9\uFF09", "IT\u4EF7\u503C\u6807\u51C6\u751F\u6210\u4E0E\u57FA\u51C6\u5BF9\u6807\uFF08\u8F85\u52A9\uFF09", "IT\u7EC4\u5408\u6295\u8D44\u5E73\u8861\u4F18\u5316\u5EFA\u8BAE", "IT\u6295\u8D44\u9879\u76EE\u667A\u80FD\u8BC4\u4F30\uFF08\u542B\u9879\u76EE\u7ACB\u9879\uFF09", "IT\u9879\u76EE\u4F18\u5148\u7EA7\u591A\u51C6\u5219\u6392\u5E8F", "IT\u8D44\u6E90\u4E0E\u6218\u7565\u4F18\u5148\u7EA7\u5339\u914D\u4F18\u5316", "IT\u7EC4\u5408\u4E0E\u4E1A\u52A1\u76EE\u6807\u5BF9\u9F50\u5206\u6790", "\u4F01\u4E1A\u67B6\u6784\u539F\u5219\u8349\u6848\u751F\u6210\uFF08\u8F85\u52A9\uFF09", "\u4F01\u4E1A\u67B6\u6784\u6CBB\u7406\u4E0E\u5408\u89C4\u5BA1\u67E5\uFF08\u542B\u6F02\u79FB/\u7B26\u5408\u6027\uFF09", "\u6280\u672F\u7814\u7A76\u6D1E\u5BDF\u751F\u6210", "EA\u89C6\u89D2\u9879\u76EE\u4EF7\u503C\u5206\u6790\u4E0E\u91CD\u6392\u5E8F\u8F93\u5165", "IT\u670D\u52A1\u8FD0\u8425\u4E0E\u6D41\u7A0B\u8981\u6C42\u8BC6\u522B", "IT\u670D\u52A1\u76EE\u5F55\u81EA\u52A8\u6784\u5EFA\u4E0E\u7EF4\u62A4", "IT\u7EE9\u6548\u76D1\u63A7\u5206\u6790\u4E0E\u504F\u5DEE\u9884\u8B66", "IT\u7EE9\u6548KPI\u4F53\u7CFB\u751F\u6210\uFF08\u8F85\u52A9\uFF09", "\u6574\u4F53IT\u7EE9\u6548\u6307\u6807\u5206\u6790\u4E0E\u8D28\u91CF\u7B26\u5408\u6027\u5224\u5B9A", "IT\u8D22\u52A1\u7EE9\u6548\u5206\u6790\u4E0E\u76C8\u5229\u9884\u6D4B", "IT\u4EF7\u503C\u4E0E\u6536\u76CA\u6210\u672C\u5206\u6790", "IT\u8D44\u6E90\u914D\u7F6E\u4F18\u5316\u5EFA\u8BAE\uFF08\u542B\u9879\u76EE\u8D44\u6E90\u6295\u5165\u5206\u6790\uFF09", "IT\u9879\u76EE-\u670D\u52A1\u4F9D\u8D56\u5173\u7CFB\u8BC6\u522B\u4E0E\u5F71\u54CD\u5206\u6790", "IT\u670D\u52A1\u4E0E\u9879\u76EE\u7EE9\u6548\u62A5\u544A\u81EA\u52A8\u751F\u6210\uFF08\u542B\u9879\u76EE\u8FD0\u8425\u5206\u6790\uFF09", "IT\u91C7\u8D2D\u9009\u578B\u8BC4\u4F30\uFF08\u8F85\u52A9\uFF09", "\u7EC4\u5408\u7EE9\u6548\u6309\u4EF7\u503C\u6807\u51C6\u8BC4\u4F30", "IT\u7EC4\u5408\u6295\u8D44\u4EF7\u503C\u91CF\u5316", "\u8D8B\u52BF\u9A71\u52A8\u7684IT\u7EC4\u5408\u8C03\u6574\u5EFA\u8BAE", "\u65B0\u5174\u6280\u672F\u6982\u5FF5\u4E0E\u7EC4\u7EC7\u9002\u914D\u6027\u8BC4\u4F30\uFF08AI\u8BC4\u4F30AI\uFF09", "\u6280\u672F\u6982\u5FF5\u4E0E\u80FD\u529B\u8981\u7D20\u8BC6\u522B", "IT\u7814\u7A76\u9879\u76EE\u6267\u884C\u52A0\u901F\uFF08\u8F85\u52A9\uFF09", "IT\u7814\u7A76\u9879\u76EE\u6210\u679C\u5BF9\u7167\u8BC4\u4F30", "\u521B\u65B0\u6982\u5FF5\u53EF\u884C\u6027\u8BC4\u4F30", "IT\u521B\u65B0\u6295\u8D44\u957F\u671F\u914D\u7F6E\u89C4\u5212\u6A21\u62DF\uFF08\u8F85\u52A9\uFF09"] },
    { name: "10.3 \u5B89\u5168\u4E0E\u98CE\u9669\u7BA1\u7406", l3: ["\u5B89\u5168\u98CE\u9669\u6301\u7EED\u8BC6\u522B\u4E0E\u5173\u952E\u98CE\u9669\u5224\u5B9A", "\u5A01\u80C1\u60C5\u62A5\u5206\u6790\u4E0E\u6076\u610F\u6D3B\u52A8\u5224\u5B9A", "IT\u8D44\u4EA7\u5B89\u5168\u98CE\u9669\u7EFC\u5408\u8BC4\u4F30\uFF08\u542B\u6F0F\u6D1E\u68C0\u6D4B/\u6E17\u900F\uFF09", "\u5B89\u5168\u6F0F\u6D1E\u4FEE\u590D\u4E0E\u7F13\u89E3\u65B9\u6848\u4F18\u9009", "\u5B89\u5168\u4E8B\u4EF6\u5206\u7EA7\u4E0E\u6839\u56E0\u8BC6\u522B", "\u5B89\u5168\u544A\u8B66\u5206\u6790\u4E0E\u5206\u7EA7\u9884\u8B66", "\u5B89\u5168\u9632\u62A4\u6709\u6548\u6027\u5206\u6790", "\u8EAB\u4EFD\u8BA4\u8BC1\u4E0E\u6743\u9650\u5F02\u5E38\u5224\u5B9A\u3010\u60AC\u7F6E\u3011", "\u5408\u89C4\u4E49\u52A1\u8BC6\u522B\u4E0E\u5DEE\u8DDD\u8BC4\u4F30\u3010\u60AC\u7F6E\u3011"] },
    { name: "10.4 IT\u4EA7\u54C1\u6784\u5EFA\u548C\u7BA1\u7406", l3: ["\u4EA7\u54C1\u5EFA\u8BBE\u65B9\u6848\u8BC4\u4F30\u4E0E\u7ACB\u9879\u5206\u6790", "\u4EA7\u54C1\u8DEF\u7EBF\u56FE\u4F18\u5148\u7EA7\u6392\u671F\u5EFA\u8BAE\uFF08\u8F85\u52A9\uFF09", "\u9700\u6C42\u627F\u63A5\u4E0E\u667A\u80FD\u5206\u6790\uFF08\u4EA7\u54C1/\u6570\u636E\u670D\u52A1/\u91C7\u8D2D\u4E09\u57DF\u540C\u578B\u5408\u5E76\uFF09", "\u4EA7\u54C1/\u6280\u672F\u65B9\u6848\u8BBE\u8BA1\u751F\u6210\uFF08\u542B\u7EA6\u675F\u8BC4\u4F30\uFF09", "AI\u7F16\u7801\u8F85\u52A9\u4E0E\u4EE3\u7801\u5BA1\u67E5", "\u8D28\u91CF\u9A8C\u8BC1\u4E0E\u6D4B\u8BD5\u7528\u4F8B\u751F\u6210", "\u53D1\u5E03\u90E8\u7F72\u65B9\u6848\u751F\u6210\u4E0E\u5C31\u7EEA\u6838\u9A8C", "\u90E8\u7F72\u540E\u9A8C\u8BC1\u4E0E\u504F\u5DEE\u8BC6\u522B\uFF08\u542B\u4EA4\u4ED8\u9A8C\u6536\u6838\u5BF9\uFF09", "\u4EA7\u54C1\u63A8\u5E7F\u5185\u5BB9\u4E0E\u4F7F\u7528\u5F15\u5BFC\u6750\u6599\u751F\u6210", "\u4EA7\u54C1\u4F7F\u7528\u6210\u6548\u8BC4\u4F30\uFF08\u542B\u9879\u76EE\u7ED3\u9879/\u8BC4\u4F30\u590D\u76D8\uFF09", "\u4EA7\u54C1\u6301\u7EED\u4F18\u5316\u4E0E\u8FED\u4EE3\u65B9\u6848\u751F\u6210"] },
    { name: "10.5 \u6570\u636E\u7BA1\u7406", l3: ["\u4E1A\u52A1/\u6307\u6807\u6570\u636E\u76EE\u5F55\u667A\u80FD\u7F16\u76EE\u3010\u76EE\u5F55\u81EA\u4E3E\u3011", "\u5143\u6570\u636E\u667A\u80FD\u751F\u6210\u4E0E\u8840\u7F18\u8865\u5168", "\u6570\u636E\u6A21\u578B\u667A\u80FD\u8BBE\u8BA1\uFF08\u6982\u5FF5/\u903B\u8F91/\u7269\u7406\u4E00\u4F53\uFF09", "\u5916\u90E8\u6570\u636E\u6E90\u53EF\u4FE1\u5EA6\u4E0E\u5B89\u5168\u8BC4\u4F30", "\u6570\u636E\u6807\u51C6\u4E0E\u6CBB\u7406\u89C4\u8303\u667A\u80FD\u751F\u6210\uFF08\u8F85\u52A9\uFF09", "\u6570\u636E\u8D28\u91CF\u68C0\u6838\u4E0E\u95EE\u9898\u8BCA\u65AD", "\u6570\u636E\u5206\u7C7B\u5206\u7EA7\u4E0E\u654F\u611F\u6253\u6807", "\u6570\u636E\u8BBF\u95EE\u8BF7\u6C42\u667A\u80FD\u5BA1\u67E5\uFF08\u542B\u63A5\u53E3\u8BA2\u9605\u5BA1\u6279\uFF09", "\u6570\u636E\u8BBF\u95EE\u4E0E\u4F7F\u7528\u5BA1\u8BA1\u5F02\u5E38\u68C0\u6D4B", "\u6570\u636E\u8D44\u4EA7\u8FD0\u8425\u5206\u6790\u4E0EOwner\u63A8\u8350\uFF08\u8F85\u52A9\uFF09", "\u6570\u636E\u8D44\u4EA7\u4EF7\u503C\u8BC4\u4F30", "\u975E\u7ED3\u6784\u5316\u6570\u636E\u667A\u80FD\u89E3\u6790\u4E0E\u7ED3\u6784\u5316\u5165\u5E93", "\u6570\u636E\u4EFB\u52A1\u8C03\u5EA6\u4F18\u5316\u4E0E\u4F5C\u4E1A\u5931\u8D25\u9884\u8B66", "\u670D\u52A1\u63A5\u53E3\u8BBE\u8BA1\u4E0E\u96C6\u6210\u9700\u6C42\u5206\u6790"] },
    { name: "10.6 \u670D\u52A1\u652F\u6301", l3: ["\u670D\u52A1\u8BF7\u6C42\u667A\u80FD\u5206\u6D41\u8DEF\u7531", "\u8BF7\u6C42\u5347\u7EA7\u65F6\u673A\u4E0E\u5C42\u7EA7\u5224\u5B9A", "\u652F\u6301\u8BF7\u6C42\u91CF\u9884\u6D4B", "\u4E8B\u4EF6\u5206\u7EA7\u4E0E\u4F18\u5148\u7EA7\u6392\u5E8F\uFF08\u542B\u4E0A\u7EBF\u95EE\u9898\u5206\u7C7B\uFF09", "\u95EE\u9898/\u6545\u969C\u6839\u56E0\u5206\u6790\u4E0E\u65B9\u6848\u63A8\u8350\uFF08\u94C1\u4E09\u89D2\u6838\u5FC3\uFF09", "\u53D8\u66F4\u5F71\u54CD\u5206\u6790\u4E0E\u98CE\u9669\u5408\u89C4\u8BC4\u4F30", "\u53D8\u66F4\u5BA1\u6279\u51B3\u7B56\u8F85\u52A9", "\u914D\u7F6E\u9879\u4F9D\u8D56\u5206\u6790\u4E0E\u6F02\u79FB\u68C0\u6D4B\uFF08\u542BCMDB\u5143\u6570\u636E\uFF09"] },
    { name: "10.7 \u8FD0\u7EF4\u7BA1\u7406", l3: ["\u5168\u57DF\u76D1\u63A7\u544A\u8B66\u5F02\u5E38\u68C0\u6D4B\u4E0E\u5DE1\u68C0\u5206\u6790\uFF088\u7C7B\u76D1\u63A7+4\u7C7B\u5DE1\u68C0\u540C\u578B\u5408\u5E76\uFF09", "\u5B89\u5168\u76D1\u63A7\u4E0E\u8FDD\u89C4\u68C0\u6D4B", "\u5E94\u7528\u8FDE\u7EED\u6027\u8BC4\u4F30\u4E0E\u6062\u590D\u4F18\u5148\u7EA7\u5224\u5B9A", "\u8FD0\u7EF4/\u5B89\u5168\u9884\u6848\u751F\u6210\u4E0E\u6545\u969C\u5339\u914D\u63A8\u8350", "\u6545\u969C\u89E3\u9664\u4E0E\u56DE\u6EDA\u89E6\u53D1\u5224\u5B9A", "\u5BB9\u91CF\u4E0E\u6027\u80FD\u5206\u6790\u9884\u6D4B\u4E0E\u6CBB\u7406\uFF08\u542B\u8D1F\u8F7D\u5E73\u8861\uFF09", "\u7EC4\u4EF6\u5065\u5EB7\u8BC4\u4F30\u4E0E\u7EF4\u62A4\u65F6\u673A\u9884\u6D4B", "\u7EC4\u4EF6\u9009\u578B\u4E0E\u590D\u7528\u63A8\u8350\uFF08\u542B\u7EC4\u5408\u4EF7\u503C\u8BC4\u4F30\uFF09", "\u7EC4\u4EF6\u9000\u5F79\u8BC4\u4F30\u4E0E\u4E0B\u7EBF\u65B9\u6848", "\u503C\u73ED\u6392\u73ED\u4E0E\u8D44\u6E90\u8C03\u5EA6\u4F18\u5316", "\u8BC1\u4E66\u4E0E\u57DF\u540D\u5408\u89C4\u68C0\u6D4B"] },
    { name: "10.8 IT\u8D44\u6E90\u7BA1\u7406", l3: ["\u4E91\u8D44\u6E90\u4F18\u5316\u4E0E\u6210\u672C\u5206\u6790\uFF08\u516C\u6709\u4E91/\u79C1\u6709\u4E91/\u5BB9\u5668\u4E91 FinOps\uFF09", "\u673A\u623F\u73AF\u5883\u5B89\u5168\u5F02\u5E38\u68C0\u6D4B", "IT\u8D44\u4EA7\u4E0E\u8BB8\u53EF\u8BC1\u4F7F\u7528\u4F18\u5316\u5206\u6790"] },
    { name: "10.9 \u9879\u76EE\u751F\u547D\u5468\u671F\u7BA1\u7406", l3: ["\u5B9E\u65BD\u6392\u7A0B\u4E0E\u63A8\u884C\u987A\u5E8F\u4F18\u5316", "\u77E5\u8BC6\u8BC6\u522B\u7B5B\u9009\u4E0E\u68C0\u7D22\u63A8\u8350\uFF08\u77E5\u8BC6\u5E93\u94C1\u4E09\u89D2\u4E00\u73AF\uFF09"] }
  ] }
];
var CATALOG_STATS = {
  l1: BELLE_CATALOG.length,
  l2: BELLE_CATALOG.reduce((a, t) => a + t.l2.length, 0),
  l3: BELLE_CATALOG.reduce((a, t) => a + t.l2.reduce((x, c) => x + c.l3.length, 0), 0)
};

// src/views/Knowledge.tsx
import { jsx as jsx3, jsxs as jsxs3 } from "react/jsx-runtime";
var L4_TABS = ["\u5168\u90E8", "\u8BAD\u7EC3\u6570\u636E\u96C6", "\u4E8B\u5B9E", "\u4E8B\u7406\u6A21\u578B", "\u63A8\u7406\u7ED3\u679C"];
var L4_COLOR = { "\u8BAD\u7EC3\u6570\u636E\u96C6": "#8b5cf6", "\u4E8B\u5B9E": "#0ea5e9", "\u4E8B\u7406\u6A21\u578B": "#10b981", "\u63A8\u7406\u7ED3\u679C": "#f59e0b" };
function Knowledge() {
  const [side, setSide] = useState3("\u8BAD\u7EC3\u8D44\u4EA7");
  const [l1, setL1] = useState3(null);
  const [l2, setL2] = useState3(null);
  const [l3, setL3] = useState3(null);
  const [l4, setL4] = useState3("\u5168\u90E8");
  const [sel, setSel] = useState3("K16");
  const [q, setQ] = useState3("");
  const [openL1, setOpenL1] = useState3([BELLE_CATALOG[0].l1]);
  const [openL2, setOpenL2] = useState3([BELLE_CATALOG[0].l2[0].name]);
  const sideAssets = AI_ASSETS.filter((a) => side === "\u8BAD\u7EC3\u8D44\u4EA7" ? a.l4 !== "\u63A8\u7406\u7ED3\u679C" : a.l4 === "\u63A8\u7406\u7ED3\u679C");
  const shown = sideAssets.filter((a) => {
    const hitQ = !q || a.id.includes(q.toUpperCase()) || a.name.includes(q);
    const hitL4 = l4 === "\u5168\u90E8" || a.l4 === l4;
    return hitQ && hitL4;
  });
  const cur = AI_ASSETS.find((a) => a.id === sel) || shown[0];
  const admitOk = cur && Object.values(cur.admit).every(Boolean);
  return /* @__PURE__ */ jsxs3("div", { style: { height: "100%", display: "flex", flexDirection: "column", gap: 10 }, children: [
    /* @__PURE__ */ jsxs3("div", { className: platform_default.card, style: { display: "flex", alignItems: "center", gap: 12, flexWrap: "wrap" }, children: [
      /* @__PURE__ */ jsxs3("div", { style: { fontWeight: 700 }, children: [
        "\u{1F9E0} AI\u6570\u636E\u8D44\u4EA7\u76EE\u5F55",
        /* @__PURE__ */ jsx3("span", { className: platform_default.dim, style: { fontWeight: 400 }, children: "\uFF08\u4EFF\u534E\u4E3A\u6846\u67B6\xB7\u7406\u8BBA\u6821\u6B63\u7248\uFF09" })
      ] }),
      /* @__PURE__ */ jsxs3("div", { className: platform_default.tabs, style: { margin: 0 }, children: [
        /* @__PURE__ */ jsx3("button", { className: `${platform_default.tab} ${side === "\u8BAD\u7EC3\u8D44\u4EA7" ? platform_default.tabActive : ""}`, onClick: () => {
          setSide("\u8BAD\u7EC3\u8D44\u4EA7");
          setL4("\u5168\u90E8");
          setSel("K16");
        }, children: "\u8BAD\u7EC3\u8D44\u4EA7\uFF08\u652F\u6491AI\u8BAD\u7EC3\uFF09" }),
        /* @__PURE__ */ jsx3("button", { className: `${platform_default.tab} ${side === "\u63A8\u7406\u8D44\u4EA7" ? platform_default.tabActive : ""}`, onClick: () => {
          setSide("\u63A8\u7406\u8D44\u4EA7");
          setL4("\u63A8\u7406\u7ED3\u679C");
          setSel("ADJ");
        }, children: "\u63A8\u7406\u8D44\u4EA7\uFF08\u652F\u6491AI\u63A8\u7406\uFF09" })
      ] }),
      /* @__PURE__ */ jsx3("input", { className: platform_default.inp, style: { width: 170 }, placeholder: "\u{1F50D} \u641C\u7D22\u8D44\u4EA7\u2026", value: q, onChange: (e) => setQ(e.target.value) }),
      KNOW_HEALTH.map((h) => /* @__PURE__ */ jsxs3("span", { className: platform_default.tag, style: { borderColor: "#a7f3d0", background: "#ecfdf5", color: "#047857" }, children: [
        h.id,
        " ",
        h.value
      ] }, h.id))
    ] }),
    /* @__PURE__ */ jsxs3("div", { style: { flex: 1, display: "grid", gridTemplateColumns: "225px 1fr", gap: 10, minHeight: 0 }, children: [
      /* @__PURE__ */ jsxs3("div", { className: `${platform_default.card} ${platform_default.scroll}`, style: { overflowY: "auto", padding: 10 }, children: [
        /* @__PURE__ */ jsxs3("div", { className: platform_default.dim, style: { fontSize: 10, letterSpacing: 1, marginBottom: 6 }, children: [
          CATALOG_STATS.l1,
          " \u4E3B\u9898\u57DF\u5206\u7EC4 \xB7 ",
          CATALOG_STATS.l2,
          " \u4E3B\u9898\u57DF \xB7 ",
          CATALOG_STATS.l3,
          " AI\u4EFB\u52A1\u951A\u70B9"
        ] }),
        BELLE_CATALOG.map((t) => {
          const anchorN = t.l2.reduce((a, c) => a + c.l3.length, 0);
          return /* @__PURE__ */ jsxs3("div", { className: platform_default.treeNode, children: [
            /* @__PURE__ */ jsxs3(
              "div",
              {
                className: `${platform_default.treeRow} ${l1 === t.l1 && !l2 ? platform_default.treeRowOn : ""}`,
                onClick: () => {
                  setL1(l1 === t.l1 ? null : t.l1);
                  setL2(null);
                  setL3(null);
                  setOpenL1((xs) => xs.includes(t.l1) ? xs.filter((x) => x !== t.l1) : [...xs, t.l1]);
                },
                children: [
                  /* @__PURE__ */ jsx3("span", { style: { width: 14, display: "inline-block", cursor: "pointer" }, onClick: (e) => {
                    e.stopPropagation();
                    setOpenL1((xs) => xs.includes(t.l1) ? xs.filter((x) => x !== t.l1) : [...xs, t.l1]);
                  }, children: openL1.includes(t.l1) ? "\u25BE" : "\u25B8" }),
                  /* @__PURE__ */ jsx3("b", { children: t.l1 }),
                  /* @__PURE__ */ jsxs3("span", { className: platform_default.treeCount, children: [
                    t.l2.length,
                    "\xB7",
                    anchorN
                  ] })
                ]
              }
            ),
            openL1.includes(t.l1) ? /* @__PURE__ */ jsx3("div", { className: platform_default.treeKids, children: t.l2.map((l2o) => /* @__PURE__ */ jsxs3("div", { children: [
              /* @__PURE__ */ jsxs3(
                "div",
                {
                  className: `${platform_default.treeRow} ${l2 === l2o.name ? platform_default.treeRowOn : ""}`,
                  onClick: () => {
                    setL1(t.l1);
                    setL2(l2 === l2o.name ? null : l2o.name);
                    setL3(null);
                    setOpenL2((xs) => xs.includes(l2o.name) ? xs.filter((x) => x !== l2o.name) : [...xs, l2o.name]);
                  },
                  children: [
                    /* @__PURE__ */ jsx3("span", { style: { width: 14, display: "inline-block", cursor: "pointer" }, onClick: (e) => {
                      e.stopPropagation();
                      setOpenL2((xs) => xs.includes(l2o.name) ? xs.filter((x) => x !== l2o.name) : [...xs, l2o.name]);
                    }, children: openL2.includes(l2o.name) ? "\u25BE" : "\u25B8" }),
                    l2o.name,
                    /* @__PURE__ */ jsx3("span", { className: platform_default.treeCount, children: l2o.l3.length })
                  ]
                }
              ),
              openL2.includes(l2o.name) ? /* @__PURE__ */ jsxs3("div", { className: platform_default.treeKids, children: [
                l2o.l3.map((a3) => /* @__PURE__ */ jsxs3(
                  "div",
                  {
                    className: `${platform_default.treeRow} ${l3 === a3 ? platform_default.treeRowOn : ""}`,
                    style: { fontSize: 10.5, paddingLeft: 6 },
                    onClick: () => {
                      setL1(t.l1);
                      setL2(l2o.name);
                      setL3(a3);
                    },
                    children: [
                      /* @__PURE__ */ jsx3("span", { className: platform_default.tag, style: { padding: "0 5px", fontSize: 8.5, background: "#f0f9ff", color: "#0369a1", borderColor: "#bae6fd" }, children: "\u4EFB\u52A1" }),
                      a3
                    ]
                  },
                  a3
                )),
                !l2o.l3.length ? /* @__PURE__ */ jsx3("div", { className: platform_default.dim, style: { fontSize: 10, padding: "2px 8px" }, children: "\uFF08\u96F6\u951A\u6CE8\u8BB0\xB7\u786E\u5B9A\u6027\u89C4\u5219\u4E0D\u5B9C\u6A21\u578B\u5316\uFF09" }) : null
              ] }) : null
            ] }, l2o.name)) }) : null
          ] }, t.l1);
        }),
        /* @__PURE__ */ jsxs3("div", { className: `${platform_default.treeRow} ${!l1 ? platform_default.treeRowOn : ""}`, style: { marginTop: 6 }, onClick: () => {
          setL1(null);
          setL2(null);
          setL3(null);
        }, children: [
          "\u{1F4D6} \u5168\u90E8\u57DF",
          /* @__PURE__ */ jsx3("span", { className: platform_default.treeCount, children: CATALOG_STATS.l3 })
        ] })
      ] }),
      /* @__PURE__ */ jsxs3("div", { style: { display: "flex", flexDirection: "column", gap: 10, minHeight: 0 }, children: [
        /* @__PURE__ */ jsxs3("div", { className: platform_default.card, style: { display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }, children: [
          /* @__PURE__ */ jsx3("span", { className: platform_default.dim, children: "L4 \u8D44\u4EA7\u7C7B\u578B" }),
          L4_TABS.filter((t) => side === "\u8BAD\u7EC3\u8D44\u4EA7" || t === "\u63A8\u7406\u7ED3\u679C" || t === "\u5168\u90E8").map((t) => /* @__PURE__ */ jsx3("span", { className: `${platform_default.chipOpt} ${l4 === t ? platform_default.chipOptOn : ""}`, onClick: () => setL4(t), children: t }, t)),
          /* @__PURE__ */ jsxs3("span", { className: platform_default.dim, style: { marginLeft: "auto" }, children: [
            l3 ? `${l1} \u203A ${l2} \u203A ${l3}` : l2 ? `${l1} \u203A ${l2}` : l1 || "\u672A\u9009\u76EE\u5F55\u4F4D",
            " \uFF5C ",
            shown.length,
            " \u9879\u8D44\u4EA7"
          ] })
        ] }),
        /* @__PURE__ */ jsx3("div", { className: `${platform_default.card} ${platform_default.scroll}`, style: { overflowY: "auto", maxHeight: 235 }, children: shown.map((a) => /* @__PURE__ */ jsxs3(
          "div",
          {
            onClick: () => setSel(a.id),
            style: { display: "flex", alignItems: "center", gap: 9, padding: "7px 8px", borderRadius: 9, cursor: "pointer", background: cur?.id === a.id ? "#ecfdf5" : void 0, borderBottom: "1px dashed #f1f5f9" },
            children: [
              /* @__PURE__ */ jsx3("span", { className: platform_default.layerPill, style: { background: L4_COLOR[a.l4] }, children: a.l4 }),
              /* @__PURE__ */ jsxs3("div", { style: { flex: 1, minWidth: 0 }, children: [
                /* @__PURE__ */ jsxs3("div", { style: { fontSize: 12, fontWeight: 600 }, children: [
                  a.id !== "ADJ" && a.id !== "SIM" && a.id !== "DECISION" ? `${a.id} ` : "",
                  a.name
                ] }),
                /* @__PURE__ */ jsxs3("div", { className: platform_default.dim, style: { fontSize: 10 }, children: [
                  a.l4sub,
                  " \uFF5C L5: ",
                  a.l5.join("/"),
                  " \uFF5C ",
                  a.scale
                ] })
              ] }),
              /* @__PURE__ */ jsx3("span", { className: platform_default.tag, style: { borderColor: a.privacyTag === "\u9AD8\u5BC6" ? "#fecaca" : "#a7f3d0", background: a.privacyTag === "\u9AD8\u5BC6" ? "#fef2f2" : "#ecfdf5", color: a.privacyTag === "\u9AD8\u5BC6" ? "#b91c1c" : "#047857" }, children: a.privacyTag }),
              /* @__PURE__ */ jsx3("span", { className: platform_default.dim, style: { fontSize: 10 }, children: a.updated })
            ]
          },
          a.id
        )) }),
        cur ? /* @__PURE__ */ jsxs3("div", { className: `${platform_default.card} ${platform_default.scroll}`, style: { overflowY: "auto", flex: 1 }, children: [
          /* @__PURE__ */ jsxs3("div", { className: platform_default.cardTitle, children: [
            cur.id.startsWith("K") || cur.id === "domain-pack" || cur.id === "evals-golden" ? `${cur.id} ` : "",
            cur.name,
            /* @__PURE__ */ jsxs3("span", { className: platform_default.dim, children: [
              cur.l4,
              "\xB7",
              cur.l4sub,
              " \uFF5C Owner ",
              cur.owner,
              " \uFF5C \u7248\u672C ",
              cur.version,
              " \uFF5C \u66F4\u65B0 ",
              cur.updated
            ] })
          ] }),
          /* @__PURE__ */ jsxs3("div", { className: platform_default.row, style: { marginBottom: 9 }, children: [
            /* @__PURE__ */ jsx3("span", { className: platform_default.layerPill, style: { background: L4_COLOR[cur.l4] }, children: cur.l4 }),
            cur.l5.map((u) => /* @__PURE__ */ jsxs3("span", { className: platform_default.tag, children: [
              "L5\xB7",
              u
            ] }, u)),
            /* @__PURE__ */ jsxs3("span", { className: platform_default.tag, style: { borderColor: cur.privacyTag === "\u9AD8\u5BC6" ? "#fecaca" : "#a7f3d0", background: cur.privacyTag === "\u9AD8\u5BC6" ? "#fef2f2" : "#ecfdf5", color: cur.privacyTag === "\u9AD8\u5BC6" ? "#b91c1c" : "#047857" }, children: [
              "\u5B89\u5168\u9690\u79C1\u6807\u7B7E\uFF1A",
              cur.privacyTag
            ] }),
            /* @__PURE__ */ jsx3("span", { className: `${platform_default.tag} ${platform_default.tagC}`, children: "\u25CF \u5DF2\u540C\u6B65\uFF08\u5FEB\u7167\u6E90\u81EA\u6743\u5A01\u6B63\u672C\uFF09" })
          ] }),
          /* @__PURE__ */ jsxs3("div", { style: { display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10, marginBottom: 9 }, children: [
            /* @__PURE__ */ jsxs3("div", { style: { border: "1px solid #e2e8f0", borderRadius: 10, padding: 9 }, children: [
              /* @__PURE__ */ jsx3("div", { style: { fontWeight: 700, fontSize: 11.5, marginBottom: 5 }, children: side === "\u8BAD\u7EC3\u8D44\u4EA7" ? "\u51C6\u5165\u56DB\u89C4\u5219\uFF08\u767B\u8BB0\u95E8\u69DB\uFF09" : "\u63A8\u7406\u7ED3\u679C\u56DB\u5173\u8054\uFF08\u56DE\u6D41\u95ED\u73AF\uFF09" }),
              side === "\u8BAD\u7EC3\u8D44\u4EA7" ? /* @__PURE__ */ jsxs3("div", { className: platform_default.kv, style: { fontSize: 11 }, children: [
                /* @__PURE__ */ jsxs3("div", { children: [
                  cur.admit.quality ? "\u2705" : "\u274C",
                  " \u8D28\u91CF\uFF08\u8D28\u68C0PASS/\u6821\u51C6\u5C65\u5386\uFF09"
                ] }),
                /* @__PURE__ */ jsxs3("div", { children: [
                  cur.admit.owner ? "\u2705" : "\u274C",
                  " Owner \u8D23\u4EFB\u5B57\u6BB5\uFF08",
                  cur.owner,
                  "\uFF09"
                ] }),
                /* @__PURE__ */ jsxs3("div", { children: [
                  cur.admit.privacy ? "\u2705" : "\u274C",
                  " \u5B89\u5168\u9690\u79C1\u6807\u7B7E\uFF08",
                  cur.privacyTag,
                  "\uFF09"
                ] }),
                /* @__PURE__ */ jsxs3("div", { children: [
                  cur.admit.source ? "\u2705" : "\u274C",
                  " \u5408\u6CD5\u6765\u6E90\uFF08",
                  cur.source,
                  "\uFF09"
                ] }),
                /* @__PURE__ */ jsx3("div", { className: platform_default.dim, style: { marginTop: 3 }, children: admitOk ? "\u56DB\u9879\u5168\u8FC7 \xB7 \u51C6\u5165\u653E\u884C" : "\u7F3A\u9879\u4E0D\u5F97\u767B\u8BB0" })
              ] }) : /* @__PURE__ */ jsxs3("div", { className: platform_default.kv, style: { fontSize: 11 }, children: [
                (cur.links || []).map((l) => /* @__PURE__ */ jsxs3("div", { children: [
                  "\u{1F517} ",
                  l
                ] }, l)),
                /* @__PURE__ */ jsx3("div", { className: platform_default.dim, style: { marginTop: 3 }, children: cur.audit })
              ] })
            ] }),
            /* @__PURE__ */ jsxs3("div", { style: { border: "1px solid #e2e8f0", borderRadius: 10, padding: 9 }, children: [
              /* @__PURE__ */ jsx3("div", { style: { fontWeight: 700, fontSize: 11.5, marginBottom: 5 }, children: "\u901A\u7528\u5B57\u6BB5\uFF08\u56DB\u4EF6\u627F\u88AD\u9AA8\u67B6\uFF09" }),
              /* @__PURE__ */ jsxs3("div", { className: platform_default.kv, style: { fontSize: 11 }, children: [
                /* @__PURE__ */ jsxs3("div", { children: [
                  "\u4E94\u5C42\u6302\u8F7D\u4F4D\u7F6E\uFF1A",
                  l1 || "\u672A\u9009\u57DF",
                  " / ",
                  cur.l4,
                  " / L5\xB7",
                  cur.l5[0]
                ] }),
                /* @__PURE__ */ jsxs3("div", { children: [
                  "Owner\uFF1A",
                  cur.owner
                ] }),
                /* @__PURE__ */ jsxs3("div", { children: [
                  "\u8BA4\u8BC1/\u51C6\u5165\u72B6\u6001\uFF1A",
                  admitOk ? "\u5DF2\u8BA4\u8BC1" : "\u5F85\u8865"
                ] }),
                /* @__PURE__ */ jsxs3("div", { children: [
                  "\u5206\u7C7B\u5206\u7EA7\u6807\u7B7E\uFF1A",
                  cur.privacyTag
                ] })
              ] })
            ] })
          ] }),
          /* @__PURE__ */ jsx3("div", { style: { fontWeight: 700, fontSize: 12, marginBottom: 5 }, children: "\u8D44\u4EA7\u5177\u4F53\u5185\u5BB9" }),
          cur.points.map((p, i) => /* @__PURE__ */ jsxs3("div", { style: { display: "flex", gap: 8, padding: "5px 0", borderBottom: "1px dashed #e2e8f0", fontSize: 12, color: "#334155" }, children: [
            /* @__PURE__ */ jsx3("span", { style: { color: "#10b981", fontWeight: 800 }, children: String(i + 1).padStart(2, "0") }),
            /* @__PURE__ */ jsx3("span", { children: p })
          ] }, i))
        ] }) : null
      ] })
    ] })
  ] });
}

// src/views/TaskCenter.tsx
import { useState as useState4 } from "react";
import { jsx as jsx4, jsxs as jsxs4 } from "react/jsx-runtime";
function StopReport({ t }) {
  return /* @__PURE__ */ jsxs4("div", { className: platform_default.stopReport, children: [
    /* @__PURE__ */ jsx4("div", { style: { color: "#ff5d5d", fontWeight: 700, marginBottom: 4 }, children: "\u23F9 \u505C\u6B62\u62A5\u544A\uFF08\u4E09\u8282 \xB7 L2\u505C\u6EDE\u7194\u65AD\uFF09" }),
    /* @__PURE__ */ jsxs4("div", { children: [
      /* @__PURE__ */ jsx4("b", { children: "\u2460 \u4ECD\u5931\u8D25\u9879" }),
      "\uFF1A",
      t.note || "\u2014"
    ] }),
    /* @__PURE__ */ jsxs4("div", { children: [
      /* @__PURE__ */ jsx4("b", { children: "\u2461 \u5DF2\u5C1D\u8BD5\u4FEE\u590D" }),
      "\uFF1ARETRY-3 \u5185\u81EA\u6108\u4E24\u8F6E\uFF08\u8865\u4E2D\u6587\u540D/\u8BCD\u6839\u56DE\u586B\uFF09\uFF0C\u5747\u590D\u7EA2"
    ] }),
    /* @__PURE__ */ jsxs4("div", { children: [
      /* @__PURE__ */ jsx4("b", { children: "\u2462 \u963B\u585E\u70B9\u5224\u65AD" }),
      "\uFF1A\u4E0A\u6E38\u6E90\u6587\u4EF6\u7F3A\u4E2D\u6587\u540D\u5217\uFF0C\u8D85\u51FA\u6267\u884C\u5E2D\u6743\u9650 \u2192 \u8F6C\u4EBA\u5DE5\u63A5\u7BA1\uFF08\u7ED3\u6784\u5316\u4EA4\u63A5\uFF09"
    ] }),
    /* @__PURE__ */ jsx4("div", { className: platform_default.dim, style: { marginTop: 4 }, children: "\u4E09\u7EA2\u7EBF\uFF1A\u4E0D\u5728\u65E0checker\u8F93\u51FA\u65F6\u62A5\u6210\u529F \xB7 \u4E0D\u5F31\u5316\u68C0\u67E5\u6C42\u7EFF\u706F \xB7 \u4E0D\u6539checker\u767D\u540D\u5355" })
  ] });
}
function TaskCenter() {
  const [sel, setSel] = useState4(TASKS[0].id);
  const t = TASKS.find((x) => x.id === sel) || TASKS[0];
  const logs = CLI_LOGS[t.id] || [];
  return /* @__PURE__ */ jsxs4("div", { className: platform_default.tcWrap, style: { height: "100%" }, children: [
    /* @__PURE__ */ jsx4("div", { className: `${platform_default.scroll}`, style: { overflowY: "auto", paddingRight: 4 }, children: TASKS.map((x) => /* @__PURE__ */ jsxs4("div", { className: `${platform_default.taskItem} ${x.id === sel ? platform_default.taskItemActive : ""}`, onClick: () => setSel(x.id), children: [
      /* @__PURE__ */ jsxs4("div", { style: { display: "flex", justifyContent: "space-between", gap: 6 }, children: [
        /* @__PURE__ */ jsx4("span", { style: { fontWeight: 600 }, children: x.name }),
        /* @__PURE__ */ jsx4("span", { className: platform_default.stateBadge, style: { background: STATE_COLOR[x.state] }, children: x.state })
      ] }),
      /* @__PURE__ */ jsxs4("div", { className: platform_default.dim, children: [
        x.id,
        " \xB7 ",
        x.domain,
        " \xB7 ",
        x.tables,
        "\u8868 \xB7 trace ",
        x.trace
      ] }),
      /* @__PURE__ */ jsx4("div", { className: platform_default.progressOuter, children: /* @__PURE__ */ jsx4("div", { className: platform_default.progressInner, style: { width: `${x.progress}%` } }) }),
      /* @__PURE__ */ jsxs4("div", { className: platform_default.dim, style: { marginTop: 3 }, children: [
        "\u{1F7E2}",
        x.green,
        " \u{1F7E1}",
        x.yellow,
        " \u{1F534}",
        x.red,
        " \uFF5C \u6B7B\u7EBF ",
        x.deadline
      ] })
    ] }, x.id)) }),
    /* @__PURE__ */ jsxs4("div", { className: platform_default.scroll, style: { overflowY: "auto" }, children: [
      /* @__PURE__ */ jsxs4("div", { className: platform_default.card, style: { marginBottom: 10 }, children: [
        /* @__PURE__ */ jsxs4("div", { className: platform_default.cardTitle, children: [
          t.name,
          /* @__PURE__ */ jsxs4("span", { className: platform_default.dim, children: [
            t.id,
            " \xB7 trace_id ",
            t.trace,
            "\uFF08\u4EFB\u52A1\u2192\u8C03\u7528\u2192\u5BA1\u8BA1\u4E09\u7EA7\u8DF3\u8F6C\u952E\uFF09"
          ] })
        ] }),
        /* @__PURE__ */ jsxs4("div", { className: platform_default.row, children: [
          /* @__PURE__ */ jsxs4("span", { className: platform_default.tag, children: [
            t.domain,
            "\u57DF"
          ] }),
          /* @__PURE__ */ jsxs4("span", { className: platform_default.tag, children: [
            t.tables,
            "\u8868"
          ] }),
          /* @__PURE__ */ jsx4("span", { className: platform_default.stateBadge, style: { background: STATE_COLOR[t.state] }, children: t.state }),
          /* @__PURE__ */ jsxs4("span", { className: platform_default.tagC + " " + platform_default.tag, children: [
            "\u8FDB\u5EA6 ",
            t.progress,
            "%"
          ] }),
          /* @__PURE__ */ jsxs4("span", { className: platform_default.dim, children: [
            "\u6B7B\u7EBF ",
            t.deadline
          ] })
        ] }),
        t.note ? /* @__PURE__ */ jsxs4("div", { className: platform_default.dim, style: { marginTop: 6 }, children: [
          "\u26A0 ",
          t.note
        ] }) : null
      ] }),
      /* @__PURE__ */ jsxs4("div", { className: platform_default.card, style: { marginBottom: 10 }, children: [
        /* @__PURE__ */ jsx4("div", { className: platform_default.cardTitle, children: "\u56DB\u5217\u88C5\u914D \xB7 \u6B65\u9AA4\xD7\u4E13\u5BB6\xD7\u6280\u80FD\xD7\u77E5\u8BC6\u6302\u8F7D\uFF0812A\uFF09" }),
        /* @__PURE__ */ jsxs4("table", { className: platform_default.assemblyTbl, children: [
          /* @__PURE__ */ jsx4("thead", { children: /* @__PURE__ */ jsxs4("tr", { children: [
            /* @__PURE__ */ jsx4("th", { children: "\u6B65\u9AA4" }),
            /* @__PURE__ */ jsx4("th", { children: "\u4E13\u5BB6(\u4E3B\u8D23\u5E2D)" }),
            /* @__PURE__ */ jsx4("th", { children: "\u6280\u80FD" }),
            /* @__PURE__ */ jsx4("th", { children: "\u77E5\u8BC6\u6302\u8F7D" }),
            /* @__PURE__ */ jsx4("th", { children: "\u4EA7\u51FA" })
          ] }) }),
          /* @__PURE__ */ jsx4("tbody", { children: t.stations.map((s) => {
            const w = WF_MAP[s];
            const b = w ? { seats: w.seats, skills: w.skills, knowledge: w.knowledge } : null;
            return b ? /* @__PURE__ */ jsxs4("tr", { children: [
              /* @__PURE__ */ jsxs4("td", { children: [
                s,
                " ",
                w.name
              ] }),
              /* @__PURE__ */ jsx4("td", { children: b.seats.map((x) => SEAT_MAP[x]?.name || x).join("\uFF0C") }),
              /* @__PURE__ */ jsx4("td", { children: b.skills.join(",") || "\u2014" }),
              /* @__PURE__ */ jsx4("td", { children: b.knowledge.map((k2) => `${k2.id}@${k2.version}`).join(";") || "\u2014" }),
              /* @__PURE__ */ jsx4("td", { children: w.outputs })
            ] }, s) : null;
          }) })
        ] })
      ] }),
      /* @__PURE__ */ jsxs4("div", { className: platform_default.card, style: { marginBottom: 10 }, children: [
        /* @__PURE__ */ jsxs4("div", { className: platform_default.cardTitle, children: [
          "CLI \u5951\u7EA6\u4E94\u6BB5\u5F0F \xB7 \u8C03\u7528\u6D41\u6C34/\u5BA1\u8BA1\u7EBF",
          /* @__PURE__ */ jsx4("span", { className: platform_default.dim, children: "code / data / meta.trace_id / auth_subject / cli_version" })
        ] }),
        logs.length ? logs.map((l, i) => /* @__PURE__ */ jsxs4("div", { className: platform_default.cliRow, children: [
          /* @__PURE__ */ jsxs4("span", { className: l.code === 0 ? platform_default.code0 : l.code === 2 ? platform_default.code2 : platform_default.code1, children: [
            "[",
            l.time,
            "] exit=",
            l.code
          ] }),
          " ",
          l.cmd,
          " \u2014 ",
          /* @__PURE__ */ jsx4("span", { style: { color: "#9fd8ab" }, children: l.msg }),
          /* @__PURE__ */ jsxs4("div", { className: platform_default.dim, children: [
            "data: ",
            l.data
          ] }),
          /* @__PURE__ */ jsxs4("div", { className: platform_default.dim, children: [
            "meta: trace_id=",
            l.trace,
            " \xB7 ",
            l.dur,
            "ms \xB7 ",
            l.ver,
            " \xB7 ",
            l.who
          ] })
        ] }, i)) : /* @__PURE__ */ jsx4("div", { className: platform_default.dim, children: "\u8BE5\u4EFB\u52A1\u5C1A\u65E0\u8C03\u7528\u6D41\u6C34" })
      ] }),
      t.state === "\u5931\u8D25\u5F85\u63A5\u7BA1" ? /* @__PURE__ */ jsx4(StopReport, { t }) : null
    ] })
  ] });
}

// src/views/CapabilityCenter.tsx
import { jsx as jsx5, jsxs as jsxs5 } from "react/jsx-runtime";
var SUBS = [
  { id: "skills", icon: "\u{1F9E9}", name: "\u80FD\u529B\u5E93", sub: "11\u57DF\u5165\u53E3\xB7\u80FD\u529B\u5361", count: 18 },
  { id: "knowledge", icon: "\u{1F4DA}", name: "\u77E5\u8BC6\u5E93", sub: "\u4E09\u5C42\xB7\u5065\u5EB7\u5EA6", count: 12 },
  { id: "tasks", icon: "\u{1F4CB}", name: "\u4EFB\u52A1\u5E93", sub: "13\u6001\xB7CLI\u5BA1\u8BA1\u7EBF", count: 7 },
  { id: "models", icon: "\u{1F9E0}", name: "\u6A21\u578B\u5E93", sub: "\u7F51\u5173\u767D\u540D\u5355\xB7\u4E09\u6863", count: 9 }
];
function ModelLibrary() {
  const tierOrder = ["\u91CD", "\u91CD\u65D7\u8230", "\u4E2D", "\u4E2D\u7A33\u5065", "\u7701", "\u89C6\u89C9", "\u975E\u5BF9\u8BDD", "\u88C1\u5B9A\u8BD5\u70B9"];
  const usedBy = (mid2) => SEATS.filter((s) => s.model === mid2).map((s) => s.id);
  return /* @__PURE__ */ jsxs5("div", { children: [
    /* @__PURE__ */ jsxs5("div", { className: platform_default.card, style: { marginBottom: 10 }, children: [
      /* @__PURE__ */ jsxs5("div", { className: platform_default.cardTitle, children: [
        "\u6A21\u578B\u5E93 \xB7 \u79C1\u6709\u7F51\u5173\u767D\u540D\u5355 9 \u6B3E",
        /* @__PURE__ */ jsx5("span", { className: platform_default.dim, children: "llm-gateway.belle.net.cn \xB7 \u767D\u540D\u5355\u5916\u4E00\u5F8B 403\uFF08\u786C\u9501\uFF09" })
      ] }),
      /* @__PURE__ */ jsx5("div", { className: platform_default.dim, children: "\u4E09\u6863\u7EAA\u5F8B\uFF1A\u5224\u5B9A/\u8D28\u68C0\u7528\u91CD\u6863 \xB7 \u5DE5\u5E8F\u4E2D\u6863 \xB7 \u4FEE\u590D/\u673A\u52A8\u7701\u6863 \xB7 \u591C\u5DE1\u6700\u7701\uFF08R-O4\uFF09\uFF5C \u5207\u6362\u4E09\u94C1\u5F8B\uFF1A\u4E0B\u4E00\u5F20\u65B0\u6D3E\u5355\u751F\u6548/\u4E09\u6CE2\u6E10\u520748h/\u5207\u540E\u9996\u6279\u62BD\u68C025%\u219250%" })
    ] }),
    /* @__PURE__ */ jsx5("div", { className: platform_default.grid, style: { gridTemplateColumns: "repeat(auto-fill, minmax(330px, 1fr))" }, children: tierOrder.flatMap((t) => MODELS.filter((m) => m.tier === t).map((m) => {
      const users = usedBy(m.id);
      return /* @__PURE__ */ jsxs5("div", { className: platform_default.skillCard, children: [
        /* @__PURE__ */ jsxs5("h4", { style: { color: "#7ef0b0", fontSize: 13 }, children: [
          m.id,
          /* @__PURE__ */ jsxs5("span", { className: `${platform_default.tag} ${t.includes("\u91CD") ? platform_default.tagY : t === "\u7701" ? platform_default.tagR : ""}`, style: { marginLeft: 8 }, children: [
            t,
            "\u6863"
          ] })
        ] }),
        /* @__PURE__ */ jsxs5("div", { className: platform_default.kv, children: [
          /* @__PURE__ */ jsxs5("div", { children: [
            /* @__PURE__ */ jsx5("b", { children: "\u7528\u9014" }),
            "\uFF1A",
            m.use
          ] }),
          /* @__PURE__ */ jsxs5("div", { children: [
            /* @__PURE__ */ jsx5("b", { children: "\u5728\u7528\u5E2D\u4F4D" }),
            "\uFF1A",
            users.length ? users.join("\u3001") + `\uFF08${users.length}\u5E2D\uFF09` : "\u2014\uFF08\u6309\u9700\u8C03\u7528/\u50A8\u5907\uFF09"
          ] }),
          /* @__PURE__ */ jsxs5("div", { children: [
            /* @__PURE__ */ jsx5("b", { children: "\u51C6\u5165\u72B6\u6001" }),
            "\uFF1A",
            /* @__PURE__ */ jsx5("span", { style: { color: "#7ef0b0" }, children: "\u767D\u540D\u5355\u5185" }),
            t === "\u91CD\u65D7\u8230" ? " \xB7 \u672A\u6807\u5DE5\u5177\u8C03\u7528\uFF08\u9650\u7EAF\u63A8\u7406\u5E2D\uFF09" : t === "\u89C6\u89C9" ? " \xB7 \u56FE\u50CF\u8BC1\u636E\u5148OCR/\u89C6\u89C9\u89E3\u6790" : ""
          ] })
        ] })
      ] }, m.id);
    })) })
  ] });
}
function CapabilityCenter({ workspaceId }) {
  const [sub, setSub] = useState5("skills");
  return /* @__PURE__ */ jsxs5("div", { className: platform_default.resGrid, style: { gridTemplateColumns: "190px 1fr" }, children: [
    /* @__PURE__ */ jsxs5("div", { className: platform_default.scroll, style: { overflowY: "auto" }, children: [
      SUBS.map((s) => /* @__PURE__ */ jsxs5("div", { className: `${platform_default.groupItem} ${sub === s.id ? platform_default.groupItemActive : ""}`, onClick: () => setSub(s.id), children: [
        /* @__PURE__ */ jsxs5("div", { style: { fontWeight: 600, display: "flex", alignItems: "center", gap: 7 }, children: [
          /* @__PURE__ */ jsx5("span", { className: platform_default.navIcon, style: { width: 22, height: 22, fontSize: 11 }, children: s.icon }),
          s.name
        ] }),
        /* @__PURE__ */ jsxs5("div", { className: platform_default.dim, children: [
          s.sub,
          " \xB7 ",
          s.count,
          "\u9879"
        ] })
      ] }, s.id)),
      /* @__PURE__ */ jsxs5("div", { className: platform_default.dim, style: { padding: "8px 2px" }, children: [
        "\u80FD\u529B\u4E2D\u5FC3\uFF1A\u53EF\u590D\u7528\u8D44\u4EA7\u56DB\u5E93",
        /* @__PURE__ */ jsx5("br", {}),
        "\u80FD\u529B(\u600E\u4E48\u505A)\xB7\u77E5\u8BC6(\u51ED\u4EC0\u4E48)\xB7\u4EFB\u52A1(\u505A\u4EC0\u4E48)\xB7\u6A21\u578B(\u7528\u54EA\u4E2A\u8111)"
      ] })
    ] }),
    /* @__PURE__ */ jsxs5("div", { className: platform_default.scroll, style: { overflowY: "auto", minHeight: 0 }, children: [
      sub === "skills" ? /* @__PURE__ */ jsx5(SkillMarket, {}) : null,
      sub === "knowledge" ? /* @__PURE__ */ jsx5(Knowledge, {}) : null,
      sub === "tasks" ? /* @__PURE__ */ jsx5(TaskCenter, {}) : null,
      sub === "models" ? /* @__PURE__ */ jsx5(ModelLibrary, {}) : null
    ] })
  ] });
}

// src/views/Studio.tsx
import { useEffect as useEffect4, useMemo, useRef as useRef2, useState as useState7 } from "react";

// src/libs/dsl.ts
function buildSnapshot(st, o, gates) {
  const manifest = { seats: [], skills: [], knowledge: [], rules: [], tools: [], models: [] };
  const uq = (arr, key) => {
    const seen = /* @__PURE__ */ new Set();
    return arr.filter((x) => {
      const k2 = key(x);
      if (seen.has(k2)) return false;
      seen.add(k2);
      return true;
    });
  };
  const allStations = st.stations.map((s) => st.bind[s]).filter(Boolean);
  manifest.seats = uq(allStations.flatMap((b) => b.seats || []), (x) => x);
  manifest.skills = uq(allStations.flatMap((b) => b.skills || []), (x) => x);
  manifest.knowledge = uq(allStations.flatMap((b) => (b.knowledge || []).map((k2) => ({ id: k2.id, version: k2.version || "" }))), (x) => `${x.id}@${x.version}`);
  manifest.rules = uq(allStations.flatMap((b) => b.rules || []), (x) => x);
  manifest.tools = uq(allStations.flatMap((b) => b.tools || []), (x) => x);
  manifest.models = uq(manifest.seats.map((s) => SEAT_MAP[s]?.model).filter((m) => !!m), (x) => x);
  const bind = {};
  for (const sid of st.stations) {
    const b = st.bind[sid];
    bind[sid] = {
      seats: [...b?.seats || []],
      skills: [...b?.skills || []],
      knowledge: (b?.knowledge || []).map((k2) => ({ id: k2.id, version: k2.version || "" })),
      rules: [...b?.rules || []],
      tools: [...b?.tools || []],
      tier: b?.tier || ""
    };
  }
  return {
    dsl: "dgp-workflow/1",
    meta: { task: st.task || null, status: o.status, version: o.version, publishedAt: o.status === "published" ? o.at : null, md5: null },
    params: { tables: st.params.tables, domain: st.params.domain, shards: st.params.shards, deadline: st.params.deadline, dbs: st.params.dbs },
    redlines: { ...st.redlines },
    stations: st.stations.map((id) => ({ id, name: WF_MAP[id]?.name || id })),
    bind,
    gates: { percent: gates.percent, passed: gates.passed },
    manifest
  };
}
function emitDsl(d) {
  const q = (s) => '"' + s.replace(/\\/g, "\\\\").replace(/"/g, '\\"') + '"';
  const sc = (v) => v === null || v === void 0 || v === "" ? "null" : typeof v === "number" || typeof v === "boolean" ? String(v) : q(v);
  const strs = (key, arr, ind) => !arr || !arr.length ? [`${ind}${key}: []`] : [`${ind}${key}:`, ...arr.map((x) => `${ind}  - ${q(x)}`)];
  const krefs = (key, arr, ind) => !arr || !arr.length ? [`${ind}${key}: []`] : [`${ind}${key}:`, ...arr.flatMap((k2) => [`${ind}  - id: ${q(k2.id)}`, `${ind}    version: ${sc(k2.version)}`])];
  const L = [];
  L.push(`dsl: ${q(d.dsl)}`);
  L.push("meta:");
  L.push(`  task: ${sc(d.meta.task)}`, `  status: ${sc(d.meta.status)}`, `  version: ${d.meta.version}`, `  publishedAt: ${sc(d.meta.publishedAt)}`, `  md5: ${sc(d.meta.md5)}`);
  L.push("params:");
  L.push(`  tables: ${d.params.tables}`, `  domain: ${sc(d.params.domain)}`, `  shards: ${d.params.shards}`, `  deadline: ${sc(d.params.deadline)}`, `  dbs: ${d.params.dbs}`);
  L.push(d.stations.length ? "redlines:" : "redlines: {}");
  for (const k2 of Object.keys(d.redlines).sort()) L.push(`  ${q(k2)}: ${d.redlines[k2]}`);
  L.push(d.stations.length ? "stations:" : "stations: []");
  for (const s of d.stations) L.push(`  - id: ${q(s.id)}`, `    name: ${q(s.name)}`);
  L.push("bind:");
  for (const sid of Object.keys(d.bind).sort()) {
    const b = d.bind[sid];
    L.push(`  ${q(sid)}:`);
    L.push(...strs("seats", b.seats, "    "), ...strs("skills", b.skills, "    "), ...krefs("knowledge", b.knowledge, "    "), ...strs("rules", b.rules, "    "), ...strs("tools", b.tools, "    "), `    tier: ${sc(b.tier)}`);
  }
  L.push("gates:", `  percent: ${d.gates.percent}`, `  passed: ${d.gates.passed}`);
  L.push("manifest:");
  L.push(...strs("seats", d.manifest.seats, "  "), ...strs("skills", d.manifest.skills, "  "), ...krefs("knowledge", d.manifest.knowledge, "  "), ...strs("rules", d.manifest.rules, "  "), ...strs("tools", d.manifest.tools, "  "), ...strs("models", d.manifest.models, "  "));
  return L.join("\n") + "\n";
}
var err = (line, msg) => new Error(`YAML\u7B2C${line}\u884C: ${msg}`);
function scalar(t, line) {
  if (t === "[]") return [];
  if (t === "{}") return {};
  if (t === "null" || t === "") return null;
  if (t === "true") return true;
  if (t === "false") return false;
  if (/^-?\d+(\.\d+)?$/.test(t)) return Number(t);
  if (t.length >= 2 && t.startsWith('"') && t.endsWith('"')) return t.slice(1, -1).replace(/\\"/g, '"').replace(/\\\\/g, "\\");
  throw err(line, `\u4E0D\u652F\u6301\u7684\u6807\u91CF "${t}"\uFF08\u672CDSL\u4EC5\u63A5\u53D7\u53CC\u5F15\u53F7\u4E32/\u6570\u5B57/\u5E03\u5C14/null/[]/{})`);
}
function splitKV(t, line) {
  const m = t.match(/^("[^"]*"|[A-Za-z0-9_\-]+):\s*(.*)$/);
  if (!m) throw err(line, `\u65E0\u6CD5\u89E3\u6790\u952E\u503C\u884C "${t}"`);
  const key = m[1].startsWith('"') ? m[1].slice(1, -1) : m[1];
  return { key, rest: m[2] };
}
var isKV = (t) => /^("[^"]*"|[A-Za-z0-9_\-]+):(\s|$)/.test(t);
function parseDsl(text) {
  const lines = text.split(/\r?\n/).map((raw, i) => ({ n: i + 1, raw })).filter((l) => l.raw.trim() !== "" && !l.raw.trim().startsWith("#"));
  let p = 0;
  const ind = (s) => s.match(/^ */)[0].length;
  function parseBlock(indent) {
    if (p >= lines.length) return null;
    if (lines[p].raw.trim().startsWith("- ")) {
      const arr = [];
      while (p < lines.length) {
        const l = lines[p];
        const i = ind(l.raw);
        const t = l.raw.trim();
        if (i < indent || i === indent && !t.startsWith("- ")) break;
        if (i > indent) throw err(l.n, "\u610F\u5916\u7684\u7F29\u8FDB");
        const rest = t.slice(2);
        p++;
        if (rest === "") arr.push(parseBlock(indent + 2));
        else if (isKV(rest)) {
          const m2 = {};
          const { key, rest: r2 } = splitKV(rest, l.n);
          m2[key] = r2 === "" ? parseBlock(indent + 4) : scalar(r2, l.n);
          parseMapInto(m2, indent + 2);
          arr.push(m2);
        } else arr.push(scalar(rest, l.n));
      }
      return arr;
    }
    const m = {};
    parseMapInto(m, indent);
    return m;
  }
  function parseMapInto(m, indent) {
    while (p < lines.length) {
      const l = lines[p];
      const i = ind(l.raw);
      const t = l.raw.trim();
      if (i < indent || t.startsWith("- ")) break;
      if (i > indent) throw err(l.n, "\u610F\u5916\u7684\u7F29\u8FDB");
      const { key, rest } = splitKV(t, l.n);
      p++;
      m[key] = rest === "" ? parseBlock(indent + 2) : scalar(rest, l.n);
    }
  }
  const root = parseBlock(0);
  if (!root || typeof root !== "object" || Array.isArray(root)) throw err(1, "\u6839\u8282\u70B9\u5FC5\u987B\u662F\u6620\u5C04");
  const R = root;
  if (R.dsl !== "dgp-workflow/1") throw err(1, `\u4E0D\u652F\u6301\u7684DSL\u7248\u672C: ${String(R.dsl)}`);
  const meta = R.meta;
  const params = R.params;
  const gates = R.gates;
  const mani = R.manifest;
  const strArr = (v, where) => {
    if (v === null || v === void 0) return [];
    if (!Array.isArray(v) || v.some((x) => typeof x !== "string")) throw err(1, `${where} \u5FC5\u987B\u662F\u5B57\u7B26\u4E32\u6570\u7EC4`);
    return v;
  };
  const krefArr = (v, where) => {
    if (v === null || v === void 0) return [];
    if (!Array.isArray(v)) throw err(1, `${where} \u5FC5\u987B\u662F\u6570\u7EC4`);
    return v.map((x) => ({ id: String(x.id), version: x.version === null || x.version === void 0 ? "" : String(x.version) }));
  };
  const stArr = Array.isArray(R.stations) ? R.stations : [];
  const bindIn = R.bind && typeof R.bind === "object" && !Array.isArray(R.bind) ? R.bind : {};
  const bind = {};
  for (const sid of Object.keys(bindIn)) {
    const b = bindIn[sid];
    bind[sid] = { seats: strArr(b.seats, `bind.${sid}.seats`), skills: strArr(b.skills, `bind.${sid}.skills`), knowledge: krefArr(b.knowledge, `bind.${sid}.knowledge`), rules: strArr(b.rules, `bind.${sid}.rules`), tools: strArr(b.tools, `bind.${sid}.tools`), tier: b.tier === null || b.tier === void 0 ? "" : String(b.tier) };
  }
  const rl = R.redlines && typeof R.redlines === "object" && !Array.isArray(R.redlines) ? R.redlines : {};
  const redlines = {};
  for (const k2 of Object.keys(rl)) redlines[k2] = rl[k2] === true;
  return {
    dsl: "dgp-workflow/1",
    meta: {
      task: meta.task === null || meta.task === void 0 ? null : String(meta.task),
      status: meta.status === "published" ? "published" : "draft",
      version: Number(meta.version || 0),
      publishedAt: meta.publishedAt ? String(meta.publishedAt) : null,
      md5: meta.md5 ? String(meta.md5) : null
    },
    params: {
      tables: Number(params.tables || 0),
      domain: params.domain ? String(params.domain) : null,
      shards: Number(params.shards || 1),
      deadline: params.deadline ? String(params.deadline) : null,
      dbs: Number(params.dbs || 1)
    },
    redlines,
    stations: stArr.map((s) => ({ id: String(s.id), name: String(s.name) })),
    bind,
    gates: { percent: Number(gates.percent || 0), passed: Number(gates.passed || 0) },
    manifest: {
      seats: strArr(mani.seats, "manifest.seats"),
      skills: strArr(mani.skills, "manifest.skills"),
      knowledge: krefArr(mani.knowledge, "manifest.knowledge"),
      rules: strArr(mani.rules, "manifest.rules"),
      tools: strArr(mani.tools, "manifest.tools"),
      models: strArr(mani.models, "manifest.models")
    }
  };
}
function dslFileName(d) {
  const base = (d.meta.task || "workflow").replace(/[\\/:*?"<>|\s]+/g, "_").slice(0, 40);
  return `${base}-v${d.meta.version}-${d.meta.status}.dgp.yaml`;
}

// src/libs/engine.ts
var PROD = new Set(Array.from({ length: 9 }, (_, i) => `S${i}`));
var K19_POINTS = [[76, 13], [72, 8], [292, 13], [224, 11]];
function newState() {
  return {
    task: null,
    stations: [],
    bind: {},
    params: { tables: 0, domain: null, shards: 1, deadline: null, dbs: 1 },
    redlines: {},
    history: [],
    status: "draft",
    pub: null,
    pending: []
  };
}
function stationBind(sid) {
  const w = WF_MAP[sid];
  return {
    seats: [...w.seats],
    skills: [...w.skills],
    knowledge: w.knowledge.map((k2) => ({ ...k2 })),
    rules: [...w.rules],
    tools: [...w.tools],
    tier: w.tier
  };
}
var tierModels = (b) => (b?.seats || []).filter((s) => SEAT_MAP[s]).map((s) => SEAT_MAP[s].model);
var hasAssert = (b) => (b?.rules || []).some((r2) => r2.includes("AS-") || r2.includes("\u65AD\u8A00"));
function producerSeats(st) {
  const ps = /* @__PURE__ */ new Set();
  for (const x of st.stations) if (PROD.has(x)) (st.bind[x]?.seats || []).forEach((s) => ps.add(s));
  return ps;
}
function validate(st) {
  const sel = st.stations;
  const gates = [];
  const miss = sel.filter((s) => !(st.bind[s]?.seats || []).length);
  gates.push({ id: "V1", name: "\u5B8C\u6574\u6027", pass: sel.length > 0 && miss.length === 0, detail: !sel.length ? "\u672A\u9009\u4EFB\u4F55\u5DE5\u5E8F" : miss.length ? `\u7F3A\u4E3B\u8D23\u5E2D: ${miss.join(",")}` : "\u6BCF\u7AD9\u6709\u4E3B\u8D23\u5E2D" });
  const nosk = [], noas = [];
  for (const s of sel) {
    const b = st.bind[s];
    if ((WF_MAP[s].skills || []).length && !(b?.skills || []).length) nosk.push(s);
    if (s === "S8" || s === "S9") {
      if (!hasAssert(b)) noas.push(s);
    }
  }
  gates.push({ id: "V2", name: "\u80FD\u529B\u7ED1\u5B9A", pass: !nosk.length && !noas.length, detail: !nosk.length && !noas.length ? "\u6280\u80FD+\u65AD\u8A00\u9F50" : `\u7F3A\u6280\u80FD:${nosk.join(",") || "\u65E0"} \u7F3A\u65AD\u8A00:${noas.join(",") || "\u65E0"}` });
  const nover = [];
  for (const s of sel) for (const kk of st.bind[s]?.knowledge || []) if (!kk.version) nover.push(`${s}:${kk.id}`);
  gates.push({ id: "V3", name: "\u7248\u672C\u951A", pass: !nover.length, detail: !nover.length ? "\u77E5\u8BC6\u5E26\u7248\u672C" : `\u7F3A\u7248\u672C: ${nover.join(",")}` });
  const bad = [];
  for (const s of sel) {
    const b = st.bind[s];
    (b?.seats || []).forEach((x) => {
      if (!SEAT_MAP[x]) bad.push(`\u5E2D\u4F4D${x}@${s}`);
    });
    (b?.skills || []).forEach((x) => {
      if (!SKILL_MAP[x]) bad.push(`\u6280\u80FD${x}@${s}`);
    });
    (b?.knowledge || []).forEach((kk) => {
      if (!KNOW_MAP[kk.id] && kk.id !== "\u5B98\u65B9\u6A21\u677F\u539F\u4EF6") bad.push(`\u77E5\u8BC6${kk.id}@${s}`);
    });
  }
  gates.push({ id: "V4", name: "\u5B58\u5728\u6027", pass: !bad.length, detail: !bad.length ? "\u8981\u7D20\u5728\u518C" : `\u4E0D\u5728\u518C: ${bad.slice(0, 4).join(",")}` });
  const v5d = [];
  if (sel.includes("S6")) {
    const ms = tierModels(st.bind.S6);
    if (new Set(ms).size < ms.length || ms.length < 2) v5d.push("S6\u53CC\u7B7E\u987B\u4E24\u5E2D\u4E14\u4E0D\u540C\u6A21\u578B(R-U30)");
  }
  if (sel.includes("S9")) {
    const q = new Set(st.bind.S9?.seats || []);
    const pr = producerSeats(st);
    const inter = [...q].filter((x) => pr.has(x));
    if (inter.length) v5d.push(`S9\u8D28\u68C0\u5E2D\u4E0E\u751F\u4EA7\u5E2D\u91CD\u53E0(R-U45):${inter.join(",")}`);
  }
  gates.push({ id: "V5", name: "\u5F02\u6E90\u7EAA\u5F8B", pass: !v5d.length, detail: !v5d.length ? "\u95F8\u95E8\u5F02\u6E90" : v5d.join(";") });
  const est = estimateWindow(st);
  let avail = null;
  if (st.params.deadline) {
    const d1 = /* @__PURE__ */ new Date(st.params.deadline + "T00:00:00");
    const d0 = /* @__PURE__ */ new Date();
    if (!isNaN(d1.getTime())) avail = Math.max(0.5, (d1.getTime() - d0.getTime()) / 36e5);
  }
  const v6 = !sel.length || avail == null || est.total_h <= avail;
  gates.push({ id: "V6", name: "\u53EF\u884C\u6027", pass: v6, detail: `K19\u4F30\u7A97${est.total_h}h${avail != null ? `\u2264\u6B7B\u7EBF${Math.round(avail)}h` : "(\u672A\u8BBE\u6B7B\u7EBF,\u4EC5\u4F30\u7A97)"}` });
  const ok7 = !sel.length || (st.params.tables <= 200 || st.params.shards >= 3);
  gates.push({ id: "V7", name: "\u9F50\u5957\u6027", pass: ok7, detail: !sel.length ? "\u672A\u9009\u5DE5\u5E8F" : ok7 ? "\u6A21\u677F\u968FS8\u6302\u8F7D;\u5206\u7247\u8FBE\u6807" : `${st.params.tables}\u8868>200\u987B\u5206\u7247\u22653(\u73B0${st.params.shards})` });
  const nOk = [1, 2, 3, 4, 5].filter((i) => st.redlines[String(i)]).length;
  gates.push({ id: "V8", name: "\u7EA2\u7EBF\u786E\u8BA4", pass: nOk === 5 && sel.length > 0, detail: `${nOk}/5\u5DF2\u786E\u8BA4${sel.length ? "" : ";\u672A\u9009\u5DE5\u5E8F"}` });
  const passed = gates.filter((g2) => g2.pass).length;
  return { gates, percent: Math.round(passed / gates.length * 100), passed };
}
function estimateWindow(st) {
  const { tables, dbs, shards } = st.params;
  const parallel = Math.max(1, new Set(st.stations.flatMap((s) => st.bind[s]?.seats || [])).size);
  let rounds = 2 + dbs / 6;
  if (st.params.domain && st.params.domain !== "\u8DE8\u57DF") rounds *= 0.6;
  const base = st.stations.reduce((a, s) => a + WF_MAP[s].duration_min, 0) / 60;
  const load = tables ? Math.max(1, tables / Math.max(1, shards) / 100) : 1;
  const flow = tables ? tables * 4 / 60 * Math.sqrt(rounds) / parallel : 0;
  return { rounds: Math.round(rounds * 10) / 10, parallel, total_h: Math.round((base * load + flow + 2) * 10) / 10 };
}
function baselineBand(tables) {
  const n = K19_POINTS.length;
  const sx = K19_POINTS.reduce((a, p) => a + p[0], 0), sy = K19_POINTS.reduce((a, p) => a + p[1], 0);
  const sxx = K19_POINTS.reduce((a, p) => a + p[0] * p[0], 0), sxy = K19_POINTS.reduce((a, p) => a + p[0] * p[1], 0);
  const b = (n * sxy - sx * sy) / (n * sxx - sx * sx);
  const a0 = (sy - b * sx) / n;
  const fit = a0 + b * Math.max(tables, 1);
  const r2 = (x) => Math.round(x * 10) / 10;
  return { fit_h: r2(fit), low_h: r2(fit * 0.6), high_h: r2(fit * 1.4), points: n };
}
function simulate(st) {
  const est = estimateWindow(st);
  if (!st.stations.length) {
    return { events: [], problems: [], window: est, baseline: baselineBand(st.params.tables || 100), ok: false, blocked: false };
  }
  const events = [];
  let clock = 0;
  const load = st.params.tables ? Math.max(1, st.params.tables / Math.max(1, st.params.shards) / 100) : 1;
  for (const s of st.stations) {
    const w = WF_MAP[s];
    const dur = w.duration_min / 60 * load;
    events.push({ t: Math.round(clock * 10) / 10, station: s, name: w.name, dur_h: Math.round(dur * 10) / 10, seats: st.bind[s]?.seats || [], tier: st.bind[s]?.tier || "" });
    clock += dur;
  }
  events.push({ t: Math.round(clock * 10) / 10, station: "DONE", name: "\u53D1\u5E03\u4EA4\u4ED8", dur_h: 2, seats: ["catalog-lead"], tier: "\u91CD" });
  const problems = [];
  const p = st.params;
  const addP = (id, level, gate, title, ref, advice) => problems.push({ id, level, gate, title, ref, advice });
  if (p.tables > 200 && p.shards < 3) addP("P1", "red", "V7", `${p.tables}\u8868>200\u672A\u5206\u7247`, "K19\u786C\u7EA6\u675F", "\u8BBE\u5206\u7247 3");
  const ms = tierModels(st.bind.S6);
  if (st.stations.includes("S6") && (new Set(ms).size < ms.length || ms.length < 2)) addP("P2", "red", "V5", "S6\u53CC\u7B7E\u540C\u6E90/\u7F3A\u5E2D\uFF0C\u4E92\u8BC1\u5931\u6548", "R-U30", "\u53CC\u7B7E\u4E24\u5E2D\u914D\u4E0D\u540C\u6863\u6A21\u578B");
  if (st.stations.includes("S9")) {
    const q = new Set(st.bind.S9?.seats || []);
    const pr = producerSeats(st);
    const inter = [...q].filter((x) => pr.has(x));
    if (inter.length) addP("P3", "red", "V5", `\u8D28\u68C0\u5E2D${inter.join(",")}\u517C\u4EFB\u751F\u4EA7\u5E2D`, "R-U45", "\u6362 S9 \u5E2D\u4F4D\u4E0E\u751F\u4EA7\u9762\u5F02\u6E90");
  }
  if (st.stations.includes("S4") && !(st.bind.S4?.rules || []).some((r2) => r2.includes("T5"))) addP("P4", "yellow", null, "S4\u672A\u663E\u5F0F\u8BBET5\u7EC8\u5BA1\u901A\u9053", "SP2(\u22641\u2030)", "S4\u89C4\u5219\u542B T1-T6\u901A\u9053+T5\u7EC8\u5BA1\u4EBA\u5DE5");
  const s8as = hasAssert(st.bind.S8), s9as = hasAssert(st.bind.S9);
  if (st.stations.includes("S8") && st.stations.includes("S9") && s8as !== s9as) addP("P5", "red", "V2", "S8/S9\u65AD\u8A00\u7ED1\u5B9A\u4E0D\u4E00\u81F4\uFF0C\u53E3\u5F84\u5DEE\u4E8B\u6545\u91CD\u6F14\u98CE\u9669", "MUL-129", "\u7EDF\u4E00\u951A\u5B9A\u65AD\u8A00\u5E93\u540C\u7248\u672C");
  for (const s of st.stations) for (const kk of st.bind[s]?.knowledge || []) if (!kk.version) addP("P6", "yellow", "V3", `${s}\u77E5\u8BC6${kk.id}\u65E0\u7248\u672C\u951A(\u5FEB\u7167\u65F6\u6548)`, "R-U8", "\u7ED1\u77E5\u8BC6\u65F6\u5E26@\u7248\u672C");
  if (p.deadline) {
    const d1 = /* @__PURE__ */ new Date(p.deadline + "T00:00:00");
    if (!isNaN(d1.getTime())) {
      const avail = Math.max(0.5, (d1.getTime() - Date.now()) / 36e5);
      if (est.total_h > avail) addP("P7", "yellow", "V6", `\u4F30\u7A97${est.total_h}h>\u6B7B\u7EBF\u4F59\u91CF${Math.round(avail)}h`, "SP7\u6B7B\u7EBF\u6536\u655B", "\u52A0\u5206\u7247/\u5E76\u884C\u5E2D\u6216\u987A\u5EF6\u6B7B\u7EBF");
    }
  }
  if (p.domain && st.stations.includes("S0") && !(st.bind.S0?.knowledge || []).some((x) => x.id === "domain-pack")) addP("P8", "yellow", null, `\u57DF[${p.domain}]\u672A\u6302\u57DF\u4E0A\u4E0B\u6587\u5305,\u8D77\u8DD1\u6162`, "T09", "S0\u7ED1\u77E5\u8BC6 domain-pack");
  const baseline = baselineBand(p.tables || 100);
  if (p.tables && !(baseline.low_h <= est.total_h && est.total_h <= baseline.high_h)) addP("P9", "yellow", "V6", `\u4F30\u7A97${est.total_h}h\u843D\u5728\u540C\u7C7B\u6279\u5B9E\u6D4B\u5E26[${baseline.low_h}~${baseline.high_h}h]\u4E4B\u5916`, "K19\u5B9E\u6D4BD1-D4", "\u590D\u6838\u5206\u7247/\u5E76\u884C\u5EA6,\u6216\u4EE5\u5B9E\u6D4B\u5E26\u4E3A\u57FA\u51C6\u8C03\u6574\u6B7B\u7EBF");
  const red = problems.filter((x) => x.level === "red");
  return { events, problems, window: est, baseline, ok: events.length > 1, blocked: red.length > 0 };
}
function autoRebind(st) {
  const ns = JSON.parse(JSON.stringify(st));
  const diffs = [];
  for (const s of ns.stations) {
    if (!ns.bind[s]) ns.bind[s] = stationBind(s);
    const b = ns.bind[s];
    if (!(b.seats || []).length) {
      b.seats = [...WF_MAP[s].seats];
      diffs.push(`${s}\u8865\u9ED8\u8BA4\u5E2D:${b.seats.join(",")}`);
    }
    if (s === "S6" || s === "S9") {
      const mm = tierModels(b);
      if (new Set(mm).size < mm.length || mm.length < 2) {
        b.seats = [...WF_MAP[s].seats];
        diffs.push(`${s}\u590D\u4F4D\u53CC\u7B7E\u5E2D\u4F4D\u7EC4(\u5F02\u6E90):${b.seats.join(",")}`);
      }
    }
    const tiers = b.seats.filter((x) => SEAT_MAP[x]).map((x) => SEAT_MAP[x].tier);
    if (tiers.length) {
      const auto = [...new Set(tiers)].sort().join("\xD7");
      if (b.tier !== auto) {
        diffs.push(`${s}\u6A21\u578B\u6863\u81EA\u52A8\u914D:${b.tier || "?"}\u2192${auto}`);
        b.tier = auto;
      }
    }
  }
  const d = ns.params.domain;
  if (d && ns.stations.includes("S0")) {
    const k0 = ns.bind.S0.knowledge = ns.bind.S0.knowledge || [];
    if (!k0.some((x) => x.id === "domain-pack")) {
      k0.push({ id: "domain-pack", version: "\u5185\u5BB9\u5BFB\u5740" });
      diffs.push(`S0\u81EA\u52A8\u6302\u57DF\u5305[${d}]`);
    }
  }
  for (const s of ["S8", "S9"]) {
    if (ns.stations.includes(s)) {
      const b = ns.bind[s];
      if (!(b.knowledge || []).some((x) => x.id === "K18")) {
        (b.knowledge = b.knowledge || []).push({ id: "K18", version: "A0-20261110" });
        diffs.push(`${s}\u7EDF\u4E00\u951A\u5B9A\u65AD\u8A00\u5E93K18@A0`);
      }
    }
  }
  return [ns, diffs];
}
function tinyHash(s) {
  let h1 = 2166136261, h2 = 16777619;
  for (let i = 0; i < s.length; i++) {
    h1 = (h1 ^ s.charCodeAt(i)) * 16777619 >>> 0;
    h2 = h2 + s.charCodeAt(i) * (i + 7) >>> 0;
  }
  return (h1.toString(16) + h2.toString(16)).padStart(12, "0").slice(0, 12);
}
function buildManifest(st) {
  const v = validate(st), est = estimateWindow(st);
  const lines = [
    `# \u6D3E\u53D1\u5355 \xB7 ${st.task || "\u672A\u547D\u540D\u4EFB\u52A1"}`,
    `- \u57DF:${st.params.domain || "\u672A\u8BBE"} \uFF5C \u8868\u6570:${st.params.tables} \uFF5C \u5206\u7247:${st.params.shards} \uFF5C \u8DE8\u5E93:${st.params.dbs}`,
    `- \u6B7B\u7EBF:${st.params.deadline || "\u672A\u8BBE"} \uFF5C K19\u4F30\u7A97:${est.total_h}h(\u8F6E\u6B21${est.rounds}/\u5E76\u884C${est.parallel}\u5E2D)`,
    `- \u9A8C\u8BC1:${v.percent}% (${v.passed}/8\u95E8) \uFF5C \u89C4\u5219\u951A:K16@commit \uFF5C \u65AD\u8A00\u951A:K18@A0-20261110`,
    "",
    "| \u5DE5\u5E8F | \u4E3B\u8D23\u5E2D | \u6A21\u578B\u6863 | \u6280\u80FD | \u77E5\u8BC6@\u7248\u672C | \u89C4\u5219 | \u5DE5\u5177 | \u4EA7\u7269 |",
    "|---|---|---|---|---|---|---|---|"
  ];
  for (const s of st.stations) {
    const b = st.bind[s] || {}, w = WF_MAP[s];
    lines.push(`| ${s} ${w.name} | ${(b.seats || []).join(",") || "\u2014"} | ${b.tier || ""} | ${(b.skills || []).join(",") || "\u2014"} | ${(b.knowledge || []).map((k2) => `${k2.id}@${k2.version || "?"}`).join(";") || "\u2014"} | ${(b.rules || []).join(";") || "\u2014"} | ${(b.tools || []).join(",") || "\u2014"} | ${w.outputs} |`);
  }
  const md = lines.join("\n");
  return { md, md5: tinyHash(md), json: { task: st.task, params: st.params, stations: st.stations, bind: st.bind } };
}
function buildPublishCmds(st) {
  const cmds = [`multica issue create --title "[\u7F16\u6392\u53F0] ${st.task}" --description "<\u6D3E\u53D1\u5355\u5168\u6587>" --priority high --output json  # \u2190\u53D6\u8FD4\u56DEID\u4F5C $PARENT`];
  st.stations.forEach((s, i) => {
    const b = st.bind[s] || {};
    const seg = `\u3010${s} ${WF_MAP[s].name}\u3011\u5E2D\u4F4D:${(b.seats || []).join(",")}\uFF5C\u6280\u80FD:${(b.skills || []).join(",") || "\u2014"}\uFF5C\u77E5\u8BC6:${(b.knowledge || []).map((k2) => `${k2.id}@${k2.version || "?"}`).join(";") || "\u2014"}\uFF5C\u89C4\u5219:${(b.rules || []).join(";") || "\u2014"}\uFF5C\u6A21\u578B\u6863:${b.tier || ""}`;
    const due = st.params.deadline ? ` --due-date ${st.params.deadline}` : "";
    cmds.push(`multica issue create --title "${s} ${WF_MAP[s].name} \xB7 ${st.task}" --description "${seg}" --assignee ${(b.seats || ["catalog-lead"])[0]} --parent $PARENT --stage ${i + 1}${due} --output json`);
  });
  return cmds;
}
var SCENARIOS = {
  "\u6302\u8F7D\u6279": ["S0", "S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9", "S10"],
  "\u8F7B\u91CF\u6279": ["S1", "S8", "S9"],
  "\u5168\u68C0": WORKFLOWS.map((w) => w.id)
};
function ledgerKey(ws) {
  return `orch-console-ledgers-${ws}`;
}
function loadLedgers(ws) {
  try {
    return JSON.parse(localStorage.getItem(ledgerKey(ws)) || "[]");
  } catch {
    return [];
  }
}
function saveLedger(ws, rec) {
  try {
    const xs = loadLedgers(ws);
    xs.unshift(rec);
    localStorage.setItem(ledgerKey(ws), JSON.stringify(xs.slice(0, 20)));
  } catch {
  }
}
var TOOL_ID_SET = new Set(TOOLS.map((t) => t.id));
function publish(st) {
  const v = validate(st);
  if (!st.stations.length) return { ok: false, reason: "\u753B\u5E03\u65E0\u5DE5\u5E8F" };
  if (v.percent < 100) {
    const bad = v.gates.filter((g2) => !g2.pass);
    return { ok: false, reason: `\u516B\u95E8\u672A\u5168\u7EFF(${v.percent}%): ${bad.map((g2) => `${g2.id} ${g2.name}`).join(";")}` };
  }
  const version = (st.pub?.version || 0) + 1;
  const at = (/* @__PURE__ */ new Date()).toISOString();
  const snap = buildSnapshot(st, { version, at, status: "published" }, { percent: v.percent, passed: v.passed });
  snap.meta.md5 = tinyHash(emitDsl(snap));
  const dsl = emitDsl(snap);
  st.status = "published";
  st.pub = { version, at, dsl, md5: snap.meta.md5 || "" };
  return { ok: true, version, dsl, md5: st.pub.md5 };
}
function importFromDsl(st, text) {
  let d;
  try {
    d = parseDsl(text);
  } catch (e) {
    return { ok: false, error: e.message };
  }
  for (const s of d.stations) if (!WF_MAP[s.id]) return { ok: false, error: `\u5DE5\u5E8F ${s.id} \u4E0D\u5728\u518C(S0-S12)` };
  const bad = [];
  for (const [sid, b] of Object.entries(d.bind)) {
    (b.seats || []).forEach((x) => {
      if (!SEAT_MAP[x]) bad.push(`\u5E2D\u4F4D${x}@${sid}`);
    });
    (b.skills || []).forEach((x) => {
      if (!SKILL_MAP[x]) bad.push(`\u6280\u80FD${x}@${sid}`);
    });
    (b.knowledge || []).forEach((k2) => {
      if (!KNOW_MAP[k2.id] && k2.id !== "\u5B98\u65B9\u6A21\u677F\u539F\u4EF6") bad.push(`\u77E5\u8BC6${k2.id}@${sid}`);
    });
    (b.tools || []).forEach((x) => {
      if (!TOOL_ID_SET.has(x)) bad.push(`\u5DE5\u5177${x}@${sid}`);
    });
  }
  if (bad.length) return { ok: false, error: `\u8D44\u6E90\u4E0D\u5728\u518C: ${bad.slice(0, 4).join(",")}` };
  st.task = d.meta.task;
  st.params = { ...d.params };
  st.redlines = { ...d.redlines };
  st.stations = d.stations.map((s) => s.id);
  st.bind = JSON.parse(JSON.stringify(d.bind));
  for (const s of st.stations) if (!st.bind[s]) st.bind[s] = stationBind(s);
  st.status = "draft";
  st.pub = null;
  return { ok: true };
}
function inheritLedger(st, rec) {
  st.task = `${rec.manifest.task || "\u6CBF\u88AD"}\xB7\u6CBF\u88AD`;
  st.stations = [...rec.manifest.stations];
  st.bind = JSON.parse(JSON.stringify(rec.manifest.bind));
  st.params = { ...rec.manifest.params };
  st.status = "draft";
  st.pub = null;
}

// src/views/StudioCopilot.tsx
import { useEffect as useEffect3, useRef, useState as useState6 } from "react";

// src/libs/copilot.ts
var seq = 0;
var now = () => (/* @__PURE__ */ new Date()).toISOString();
function askCard(title, options, body, source = "copilot") {
  return {
    id: `c-${Date.now().toString(36)}-${seq++}`,
    title,
    body: body || "",
    source,
    createdAt: now(),
    schema: { kind: "choice", options: options.map((o) => ({ label: o, value: o })), allowCustom: true }
  };
}
var WF_ORDER = {};
WORKFLOWS.forEach((w, i) => WF_ORDER[w.id] = i);
var TOOL_IDS = new Set(TOOLS.map((t) => t.id));
function resolveWfs(tok) {
  const t = tok.trim();
  if (!t) return { ids: [], conf: 0.5 };
  if (t === "\u5168\u90E8" || t === "\u6240\u6709") return { ids: WORKFLOWS.map((w) => w.id), conf: 0.95 };
  const ids = t.match(/S\d{1,2}/g);
  if (ids && ids.length && ids.join("") === t.replace(/[\s,，、和跟]/g, "")) return { ids: ids.filter((x) => WF_MAP[x]), conf: 0.95 };
  const exact = WORKFLOWS.filter((w) => w.name === t);
  if (exact.length === 1) return { ids: [exact[0].id], conf: 0.9 };
  const fuzzy = WORKFLOWS.filter((w) => w.name.includes(t) || t.includes(w.name));
  if (fuzzy.length === 1) return { ids: [fuzzy[0].id], conf: 0.75 };
  if (fuzzy.length > 1) return { ambiguous: fuzzy.map((w) => `${w.id} ${w.name}`) };
  return { ids: [], conf: 0.5 };
}
function resolveAsset(slot, tok) {
  const t = tok.trim().replace(/^(一个|这个|那个)\s*/, "");
  if (slot === "seat") {
    if (SEAT_MAP[t]) return { assetId: t, conf: 0.95 };
    const hit = SEATS.filter((s) => s.name.includes(t) || t.includes(s.name));
    if (hit.length === 1) return { assetId: hit[0].id, conf: 0.75 };
  }
  if (slot === "skill") {
    if (SKILL_MAP[t]) return { assetId: t, conf: 0.95 };
    const hit = SKILLS.filter((s) => s.name === t);
    if (hit.length === 1) return { assetId: hit[0].id, conf: 0.9 };
    const fz = SKILLS.filter((s) => s.name.includes(t) || t.includes(s.name));
    if (fz.length === 1) return { assetId: fz[0].id, conf: 0.75 };
  }
  if (slot === "know") {
    if (KNOW_MAP[t]) return { assetId: t, conf: 0.95 };
    const fz = KNOWS.filter((s) => s.name.includes(t) || s.id === t);
    if (fz.length === 1) return { assetId: fz[0].id, conf: 0.75 };
  }
  if (slot === "tool") {
    if (TOOL_IDS.has(t)) return { assetId: t, conf: 0.95 };
    const fz = TOOLS.filter((s) => s.name.includes(t) || t.includes(s.name) || s.id === t);
    if (fz.length === 1) return { assetId: fz[0].id, conf: 0.75 };
  }
  return null;
}
function inferAssetAny(tok) {
  for (const slot of ["skill", "seat", "know", "tool"]) {
    const r2 = resolveAsset(slot, tok);
    if (r2) return { slot, assetId: r2.assetId, conf: Math.min(r2.conf, 0.7) };
  }
  return null;
}
function paramsFrom(t) {
  const o = {};
  const mt = t.match(/(\d+)\s*表/) || t.match(/表数\s*(\d+)/);
  if (mt) o.tables = parseInt(mt[1], 10);
  const ms = t.match(/分片\s*(\d+)/);
  if (ms) o.shards = parseInt(ms[1], 10);
  const md = t.match(/死线\s*(\d{4}-\d{2}-\d{2})/);
  if (md) o.deadline = md[1];
  const dm = t.match(/域\s*([一-龥]{2,6})/);
  if (dm && DOMAINS.includes(dm[1])) o.domain = dm[1];
  else for (const d of DOMAINS) if (t.includes(d)) {
    o.domain = d;
    break;
  }
  return o;
}
function ruleTranslate(text, ctx) {
  const t = text.trim();
  const planTone = ctx.mode === "plan" || /^(规划|计划|方案|思路|怎么做|先看看)/.test(t);
  const done = (steps, summary, confidence = 0.95, warnings = []) => ({ mode: planTone ? "plan" : "build", steps, summary, brain: "rule", confidence, warnings });
  if (/^(帮助|help|你能做什么|\?|？)/.test(t)) {
    return done([], "\u6211\u662F\u7F16\u6392\u526F\u9A7E\uFF0C\u53EA\u8F6C\u8BD1\u4E0D\u51B3\u7B56\u3002\u53EF\u8BF4\uFF1A\n\xB7 \u5EFA\u4EFB\u52A1 \u7B2C9\u6279 300\u8868 \u57DF \u8DE8\u57DF \u6B7B\u7EBF 2026-11-20\n\xB7 \u52A0\u5DE5\u5E8F S3 S4 \uFF5C \u573A\u666F \u6302\u8F7D\u6279\n\xB7 \u7ED9S6\u7ED1\u6280\u80FD \u5B9E\u4F53\u5408\u5E76 \uFF5C S6\u6362\u91CD\u6863\n\xB7 \u8DD1\u6C99\u76D8 \uFF5C \u67E5\u7F3A\u53E3 \uFF5C \u53D1\u5E03 \uFF5C \u6CBF\u88AD 3.0", 0.95);
  }
  let m;
  if ((m = t.match(/^(?:建|新建|创建|新)(?:个)?任务\s*(.*)$/)) || (m = t.match(/^任务名?\s*[:：]?\s*(\S+)\s*(.*)$/))) {
    const rest = m[1] || "";
    const nameTok = rest.split(/\s+/).find((x) => !/^\d+表$|表数|域|死线|分片/.test(x) && !/\d{4}-\d{2}-\d{2}/.test(x));
    const steps = [{ kind: "setTask", task: nameTok || "\u672A\u547D\u540D\u4EFB\u52A1", ...paramsFrom(rest) }];
    return done(steps, `\u4EFB\u52A1\u8349\u7A3F\uFF1A${nameTok || "\u672A\u547D\u540D"}${rest ? "\uFF08\u53C2\u6570\u5DF2\u63D0\u53D6\uFF09" : ""}`);
  }
  if (m = t.match(/^(?:设)?(表数|分片|死线)/)) {
    const o = paramsFrom(t);
    if (Object.keys(o).length) return done([{ kind: "setTask", ...o }], `\u53C2\u6570\u66F4\u65B0\uFF1A${Object.entries(o).map(([k2, v]) => `${k2}=${v}`).join(" ")}`);
  }
  if (m = t.match(/场景\s*(挂载批|轻量批|全检)/)) {
    return done([{ kind: "applyScenario", name: m[1] }], `\u5957\u7528\u573A\u666F[${m[1]}]\uFF08${SCENARIOS[m[1]].length}\u7AD9\uFF0C\u5C06\u66FF\u6362\u5DE5\u5E8F\u96C6\u5E76\u5E26\u5165\u9ED8\u8BA4\u4E94\u4EF6\u5957\uFF09`);
  }
  if (m = t.match(/沿袭\s*(\S+)/)) {
    return done([{ kind: "inherit", key: m[1] }], `\u6CBF\u88AD\u53F0\u8D26\u542B\u201C${m[1]}\u201D\u7684\u53D1\u5E03\u7EC8\u6001\u4E3A\u65B0\u8349\u7A3F`);
  }
  if ((m = t.match(/^(?:加|增加|添加|补|建)(?:上|个)?(?:工序|站点|工位|站)?\s*(.+)$/)) && !/技能|席位|知识|工具/.test(m[1])) {
    const r2 = resolveWfs(m[1]);
    if ("ambiguous" in r2) return done([{ kind: "ask", card: askCard(`\u201C${m[1]}\u201D\u5339\u914D\u591A\u9053\u5DE5\u5E8F\uFF0C\u9009\u54EA\u4E2A\uFF1F`, r2.ambiguous) }], "\u9700\u8981\u6F84\u6E05", 0.5);
    if (!r2.ids.length) return done([{ kind: "ask", card: askCard("\u672A\u8BC6\u522B\u5230\u5DE5\u5E8F", ["\u6302\u8F7D\u6279\uFF08S0-S10\uFF09", "\u8F7B\u91CF\u6279", "\u5217\u51FA\u5168\u90E8\u5DE5\u5E8F"]) }], "\u9700\u8981\u6F84\u6E05", 0.5);
    return done([{ kind: "addStation", ids: r2.ids }], `\u52A0 ${r2.ids.length} \u9053\u5DE5\u5E8F\uFF08\u9ED8\u8BA4\u4E94\u4EF6\u5957\u81EA\u52A8\u5E26\u5165\uFF09`, r2.conf);
  }
  if (m = t.match(/^(?:减|删|去掉|移除)(?:掉)?(?:工序|站点|工位|站)?\s*(.+)$/)) {
    const r2 = resolveWfs(m[1]);
    if ("ambiguous" in r2) return done([{ kind: "ask", card: askCard(`\u201C${m[1]}\u201D\u5339\u914D\u591A\u9053\u5DE5\u5E8F\uFF0C\u5220\u54EA\u4E2A\uFF1F`, r2.ambiguous) }], "\u9700\u8981\u6F84\u6E05", 0.5);
    if (!r2.ids.length) return done([{ kind: "ask", card: askCard("\u8981\u5220\u54EA\u9053\u5DE5\u5E8F\uFF1F\uFF08\u753B\u5E03\u5185\u7F16\u53F7 S0-S12\uFF09", ["\u5217\u51FA\u753B\u5E03\u5DE5\u5E8F"]) }], "\u9700\u8981\u6F84\u6E05", 0.5);
    return done([{ kind: "delStation", ids: r2.ids }], `\u5220 ${r2.ids.length} \u9053\u5DE5\u5E8F`, r2.conf);
  }
  if ((m = t.match(/(?:给)?(S\d{1,2})(?:号?站)?(?:的)?(?:模型?档|档位)?(?:换|设|用|调)(?:成|为|到)?(重|中|省)档?/)) || (m = t.match(/(?:给)?(S\d{1,2})(?:站)?\s*(重|中|省)档/))) {
    return done([{ kind: "setTier", sid: m[1], tier: m[2] }], `${m[1]} \u6A21\u578B\u6863 \u2192 ${m[2]}`);
  }
  const bindA = t.match(/(?:给)?(S\d{1,2})(?:号?站)?\s*(?:绑|挂|配|安|加)(?:上|个)?(.+?)(?:到本站)?$/);
  const bindB = t.match(/(?:把|将)\s*(.+?)\s*(?:绑|挂|配)\s*(?:到|进|给)\s*(?:了)?(S\d{1,2})/);
  if (bindA || bindB) {
    const sid = bindA ? bindA[1] : bindB[2];
    const assetTok = bindA ? bindA[2] : bindB[1];
    let slot = null;
    if (/席|专家|助理/.test(assetTok)) slot = "seat";
    else if (/技能/.test(assetTok)) slot = "skill";
    else if (/知识|词根|词典|断言/.test(assetTok)) slot = "know";
    else if (/工具/.test(assetTok)) slot = "tool";
    const clean = assetTok.replace(/席位|席|技能|知识|工具|一个|这个/g, "").trim();
    const hit = slot ? resolveAsset(slot, clean) : inferAssetAny(clean);
    if (!hit) return done([{ kind: "ask", card: askCard(`\u201C${clean}\u201D\u6CA1\u5BF9\u4E0A\u6CE8\u518C\u8868`, ["\u5217\u51FA\u53EF\u7528\u5E2D\u4F4D", "\u5217\u51FA\u53EF\u7528\u6280\u80FD", "\u5217\u51FA\u77E5\u8BC6\u5E93", "\u5217\u51FA\u5DE5\u5177"]) }], "\u9700\u8981\u6F84\u6E05", 0.5);
    const useSlot = slot ?? hit.slot;
    return done([{ kind: "bind", sid, slot: useSlot, assetId: hit.assetId }], `${sid} \u7ED1${{ seat: "\u5E2D\u4F4D", skill: "\u6280\u80FD", know: "\u77E5\u8BC6", tool: "\u5DE5\u5177" }[useSlot]} ${hit.assetId}`, hit.conf);
  }
  if (m = t.match(/(?:解绑|卸下)(S\d{1,2})的?(席位|技能|知识|工具)?\s*(.+)?$/)) {
    const slotMap = { \u5E2D\u4F4D: "seat", \u5E2D: "seat", \u6280\u80FD: "skill", \u77E5\u8BC6: "know", \u5DE5\u5177: "tool" };
    const slot = m[2] ? slotMap[m[2]] : void 0;
    const assetId = m[3]?.trim();
    if (slot && !assetId) return done([{ kind: "unbind", sid: m[1], slot }], `${m[1]} \u89E3\u7ED1\u5168\u90E8${m[2]}`, 0.9);
    if (slot && assetId) {
      const hit = resolveAsset(slot, assetId);
      if (hit) return done([{ kind: "unbind", sid: m[1], slot, assetId: hit.assetId }], `${m[1]} \u89E3\u7ED1${m[2]} ${hit.assetId}`);
    }
    return done([{ kind: "ask", card: askCard(`\u89E3\u7ED1 ${m[1]} \u7684\u4EC0\u4E48\uFF1F`, ["\u89E3\u7ED1\u5168\u90E8\u5E2D\u4F4D", "\u89E3\u7ED1\u5168\u90E8\u6280\u80FD", "\u89E3\u7ED1\u5168\u90E8\u77E5\u8BC6", "\u89E3\u7ED1\u5168\u90E8\u5DE5\u5177"]) }], "\u9700\u8981\u6F84\u6E05", 0.5);
  }
  if (/沙盘|模拟|试运行|跑一遍|跑一次/.test(t)) return done([{ kind: "simulate" }], "\u8FD0\u884C\u6C99\u76D8\uFF08\u7ED3\u679C\u5C06\u6309\u7AD9\u70B9\u56DE\u6D41\uFF09");
  if (/发布|上线/.test(t)) return done([{ kind: "publish" }], "\u8D77\u8349\u53D1\u5E03\u2014\u2014\u987B\u8FC7\u516B\u95E8\u5E76\u7ECF\u8BC4\u5BA1\u5361\u786E\u8BA4\uFF08\u53D1\u5E03\u2260\u7ED1\u5B9A\uFF0C\u843D\u5730\u4ECD\u8D70\u4E94\u6B65\u9632\u7EBF\uFF09");
  if (/^(查|看)?(状态|缺口|验证)/.test(t)) {
    const v = validate(ctx.st);
    const bad = v.gates.filter((g2) => !g2.pass);
    return done([], `${ctx.st.task || "(\u672A\u5EFA\u4EFB\u52A1)"} \uFF5C ${v.percent}%(${v.passed}/8)
` + (bad.length ? bad.map((g2) => `\u274C${g2.id} ${g2.name}: ${g2.detail}`).join("\n") : "\u5168\u7EFF \u2705"));
  }
  const tips = ["\u5EFA\u4EFB\u52A1 \u7B2C9\u6279 300\u8868 \u57DF \u8DE8\u57DF", "\u573A\u666F \u6302\u8F7D\u6279", "\u7ED9S6\u7ED1\u6280\u80FD \u5B9E\u4F53\u5408\u5E76", "\u8DD1\u6C99\u76D8", "\u53D1\u5E03"].filter((x) => x.slice(0, 2).split("").some((c) => t.includes(c)));
  return done([{ kind: "ask", card: askCard("\u6CA1\u542C\u61C2\u2014\u2014\u60F3\u505A\u4EC0\u4E48\uFF1F", tips.length ? tips.slice(0, 3) : ["\u5EFA\u4EFB\u52A1", "\u52A0\u5DE5\u5E8F", "\u8DD1\u6C99\u76D8"]) }], "\u4F4E\u7F6E\u4FE1\uFF0C\u8F6C\u51B3\u7B56\u5361\u7531\u4EBA\u5B9A", 0.5);
}
var PROD2 = new Set(Array.from({ length: 9 }, (_, i) => `S${i}`));
function vaccines(st, steps) {
  const w = [];
  const tables = Math.max(st.params?.tables || 0, ...steps.map((s) => s.kind === "setTask" && s.tables || 0));
  for (const s of steps) {
    if (s.kind === "bind" && s.slot === "tool") {
      const cur = st.bind[s.sid]?.tools?.length || 0;
      if (cur >= 3) w.push(`\u26A0\u5DE5\u5177\u75AB\u82D7: ${s.sid} \u5DF2\u6302 ${cur} \u4EF6\u5DE5\u5177\uFF0C\u518D\u52A0\u6613\u8FC7\u8F7D\uFF08KISS\uFF09`);
    }
    if (s.kind === "setTier" && s.tier === "\u7701" && (s.sid === "S6" || s.sid === "S9")) w.push(`\u26A0\u6863\u4F4D\u75AB\u82D7: ${s.sid} \u662F\u53CC\u7B7E\u95F8\u95E8\u7AD9\uFF0C\u4E0D\u5B9C\u7701\u6863\uFF08R-U30\uFF09`);
    if (s.kind === "bind" && s.slot === "seat" && s.sid === "S9") {
      const producers = /* @__PURE__ */ new Set();
      for (const x of st.stations) if (PROD2.has(x)) (st.bind[x]?.seats || []).forEach((p) => producers.add(p));
      if (producers.has(s.assetId)) w.push(`\u26A0\u5F02\u6E90\u75AB\u82D7: ${s.assetId} \u517C\u4EFB\u751F\u4EA7\u9762\uFF0C\u4E0D\u53EF\u518D\u4EFB S9 \u8D28\u68C0\uFF08R-U45\uFF09`);
    }
  }
  const hasS9 = st.stations.includes("S9") || steps.some((s) => s.kind === "addStation" && s.ids.includes("S9")) || steps.some((s) => s.kind === "applyScenario" && SCENARIOS[s.name]?.includes("S9"));
  if (tables > 200 && st.stations.length > 0 && !hasS9) w.push(`\u26A0\u8D28\u68C0\u75AB\u82D7: ${tables}\u8868>200\uFF0C\u5DE5\u5E8F\u96C6\u5EFA\u8BAE\u542B S9 \u5168\u91CF\u8D28\u68C0\uFF08K19\uFF09`);
  return w;
}
function parseValidate(steps, ctx) {
  const errs = [];
  const avail = new Set(ctx.st.stations);
  const regOf = (slot, id) => slot === "seat" ? !!SEAT_MAP[id] : slot === "skill" ? !!SKILL_MAP[id] : slot === "know" ? !!KNOW_MAP[id] || id === "\u5B98\u65B9\u6A21\u677F\u539F\u4EF6" : TOOL_IDS.has(id);
  steps.forEach((s, i) => {
    const at = `\u7B2C${i + 1}\u6B65`;
    if (s.kind === "addStation") {
      const bad = s.ids.filter((x) => !WF_MAP[x]);
      if (bad.length) errs.push(`${at}: \u5DE5\u5E8F\u4E0D\u5728\u518C ${bad.join(",")}`);
      s.ids.forEach((x) => avail.add(x));
    } else if (s.kind === "bind" || s.kind === "unbind" || s.kind === "setTier") {
      if (!avail.has(s.sid)) errs.push(`${at}: ${s.sid} \u4E0D\u5728\u753B\u5E03`);
      if (s.kind === "bind" && !regOf(s.slot, s.assetId)) errs.push(`${at}: \u8D44\u6E90\u4E0D\u5728\u518C ${s.assetId}(${s.slot})`);
    } else if (s.kind === "applyScenario" && !SCENARIOS[s.name]) errs.push(`${at}: \u573A\u666F\u4E0D\u5B58\u5728 ${s.name}`);
    else if (s.kind === "inherit" && !s.key) errs.push(`${at}: \u6CBF\u88AD\u5173\u952E\u8BCD\u4E3A\u7A7A`);
    else if (s.kind === "setTask" && s.domain && !DOMAINS.includes(s.domain)) errs.push(`${at}: \u57DF\u4E0D\u5728\u518C ${s.domain}`);
  });
  return errs;
}
function applySteps(st, steps, ws) {
  const applied = [];
  const deferred = [];
  const ensureBind = (sid) => st.bind[sid] || (st.bind[sid] = stationBind(sid));
  for (const s of steps) {
    switch (s.kind) {
      case "setTask": {
        if (s.task !== void 0) st.task = s.task;
        if (s.tables !== void 0) st.params.tables = s.tables;
        if (s.domain !== void 0) st.params.domain = s.domain;
        if (s.deadline !== void 0) st.params.deadline = s.deadline;
        if (s.shards !== void 0) st.params.shards = s.shards;
        applied.push(`~ \u4EFB\u52A1\u53C2\u6570 ${s.task || ""}${s.tables ? ` \u8868${s.tables}` : ""}${s.domain ? ` \u57DF${s.domain}` : ""}`);
        break;
      }
      case "addStation": {
        const add = s.ids.filter((x) => WF_MAP[x] && !st.stations.includes(x));
        st.stations.push(...add);
        for (const x of add) ensureBind(x);
        st.stations.sort((a, b) => (WF_ORDER[a] ?? 99) - (WF_ORDER[b] ?? 99));
        if (add.length) applied.push(`+ \u5EFA\u7AD9 ${add.map((x) => `${x} ${WF_MAP[x].name}`).join("\u3001")}`);
        st.status = "draft";
        break;
      }
      case "delStation": {
        st.stations = st.stations.filter((x) => !s.ids.includes(x));
        s.ids.forEach((x) => delete st.bind[x]);
        applied.push(`- \u5220\u7AD9 ${s.ids.join(",")}`);
        st.status = "draft";
        break;
      }
      case "bind": {
        if (!st.stations.includes(s.sid)) {
          deferred.push({ step: s, reason: `${s.sid} \u4E0D\u5728\u753B\u5E03` });
          break;
        }
        const b = ensureBind(s.sid);
        if (s.slot === "seat" && !b.seats.includes(s.assetId)) {
          b.seats.push(s.assetId);
          b.tier = b.seats.map((x) => SEAT_MAP[x]?.tier).filter(Boolean).join("\xD7") || b.tier;
        }
        if (s.slot === "skill" && !b.skills.includes(s.assetId)) b.skills.push(s.assetId);
        if (s.slot === "know" && !b.knowledge.some((k2) => k2.id === s.assetId)) b.knowledge.push({ id: s.assetId, version: KNOW_MAP[s.assetId]?.version || "" });
        if (s.slot === "tool" && !b.tools.includes(s.assetId)) b.tools.push(s.assetId);
        applied.push(`~ ${s.sid} \u7ED1${{ seat: "\u5E2D\u4F4D", skill: "\u6280\u80FD", know: "\u77E5\u8BC6", tool: "\u5DE5\u5177" }[s.slot]} ${s.assetId}`);
        st.status = "draft";
        break;
      }
      case "unbind": {
        const b = st.bind[s.sid];
        if (!b) {
          deferred.push({ step: s, reason: `${s.sid} \u65E0\u7ED1\u5B9A` });
          break;
        }
        if (s.slot === "seat") {
          b.seats = s.assetId ? b.seats.filter((x) => x !== s.assetId) : [];
          b.tier = b.seats.map((x) => SEAT_MAP[x]?.tier).filter(Boolean).join("\xD7");
        }
        if (s.slot === "skill") b.skills = s.assetId ? b.skills.filter((x) => x !== s.assetId) : [];
        if (s.slot === "know") b.knowledge = s.assetId ? b.knowledge.filter((k2) => k2.id !== s.assetId) : [];
        if (s.slot === "tool") b.tools = s.assetId ? b.tools.filter((x) => x !== s.assetId) : [];
        applied.push(`~ ${s.sid} \u89E3\u7ED1${s.assetId || "\u5168\u90E8"}`);
        st.status = "draft";
        break;
      }
      case "setTier": {
        const b = ensureBind(s.sid);
        b.tier = s.tier;
        applied.push(`~ ${s.sid} \u6863\u4F4D\u2192${s.tier}`);
        st.status = "draft";
        break;
      }
      case "applyScenario": {
        st.stations = [...SCENARIOS[s.name]];
        st.bind = {};
        for (const x of st.stations) ensureBind(x);
        applied.push(`\u21BB \u573A\u666F[${s.name}] ${st.stations.length}\u7AD9`);
        st.status = "draft";
        break;
      }
      case "inherit": {
        const rec = loadLedgers(ws).find((r2) => (r2.manifest.task || "").includes(s.key));
        if (!rec) {
          deferred.push({ step: s, reason: `\u53F0\u8D26\u65E0\u542B\u201C${s.key}\u201D\u7684\u8BB0\u5F55` });
          break;
        }
        st.task = `${rec.manifest.task}\xB7\u6CBF\u88AD`;
        st.stations = [...rec.manifest.stations];
        st.bind = JSON.parse(JSON.stringify(rec.manifest.bind));
        st.params = { ...rec.manifest.params };
        st.status = "draft";
        st.pub = null;
        applied.push(`\u29C9 \u6CBF\u88AD[${rec.manifest.task}] ${st.stations.length}\u7AD9`);
        break;
      }
      case "simulate":
        deferred.push({ step: s, reason: "run" });
        break;
      case "publish":
        deferred.push({ step: s, reason: "needsApproval" });
        break;
      case "ask":
        deferred.push({ step: s, reason: "card" });
        break;
    }
  }
  return { applied, deferred };
}
function stepsToLines(steps) {
  return steps.map((s) => {
    switch (s.kind) {
      case "setTask":
        return `~ \u4EFB\u52A1\u53C2\u6570 ${s.task || ""}${s.tables ? ` \u8868${s.tables}` : ""}${s.domain ? ` \u57DF${s.domain}` : ""}${s.deadline ? ` \u6B7B\u7EBF${s.deadline}` : ""}`;
      case "addStation":
        return `+ \u5EFA\u7AD9 ${s.ids.join("\u3001")}\uFF08\u9ED8\u8BA4\u4E94\u4EF6\u5957\uFF09`;
      case "delStation":
        return `- \u5220\u7AD9 ${s.ids.join("\u3001")}`;
      case "bind":
        return `~ ${s.sid} \u7ED1${{ seat: "\u5E2D\u4F4D", skill: "\u6280\u80FD", know: "\u77E5\u8BC6", tool: "\u5DE5\u5177" }[s.slot]} ${s.assetId}`;
      case "unbind":
        return `~ ${s.sid} \u89E3\u7ED1${s.assetId || "\u5168\u90E8"}`;
      case "setTier":
        return `~ ${s.sid} \u6863\u4F4D\u2192${s.tier}`;
      case "applyScenario":
        return `\u21BB \u5957\u7528\u573A\u666F ${s.name}`;
      case "simulate":
        return "\u25B6 \u8FD0\u884C\u6C99\u76D8";
      case "publish":
        return "\u{1F9C0} \u53D1\u5E03\uFF08\u9700\u8BC4\u5BA1\u5361\u786E\u8BA4\uFF09";
      case "inherit":
        return `\u29C9 \u6CBF\u88AD ${s.key}`;
      case "ask":
        return `\u2753 \u51B3\u7B56\u5361\uFF1A${s.card.title}`;
    }
  });
}
function loadCfg(ws) {
  try {
    return { endpoint: "", apiKey: "", model: "", ...JSON.parse(localStorage.getItem(`dgp-copilot-cfg-${ws}`) || "{}") };
  } catch {
    return { endpoint: "", apiKey: "", model: "" };
  }
}
function saveCfg(ws, cfg) {
  try {
    localStorage.setItem(`dgp-copilot-cfg-${ws}`, JSON.stringify(cfg));
  } catch {
  }
}
var maskKey = (k2) => !k2 ? "" : `${k2.slice(0, 3)}****${k2.slice(-4)}`;
function sysPrompt(ctx) {
  const st = ctx.st;
  const bindDig = st.stations.map((s) => `${s}:${(st.bind[s]?.seats || []).join("/")}|${st.bind[s]?.tier || ""}`).join(" ");
  return [
    '\u4F60\u662F"\u6570\u636E\u5DE5\u4F5C\u53F0\xB7\u4EFB\u52A1\u4E2D\u5FC3"\u7684\u7F16\u6392\u526F\u9A7E\uFF0C\u53EA\u628A\u81EA\u7136\u8BED\u8A00\u8F6C\u8BD1\u4E3APlanStep\u8BA1\u5212\uFF08\u53EA\u8F6C\u8BD1\u4E0D\u51B3\u7B56\uFF0C\u7EDD\u4E0D\u76F4\u63A5\u6539\u72B6\u6001\uFF09\u3002',
    '## \u8F93\u51FA\u5951\u7EA6\uFF1A\u4EC5\u8F93\u51FA\u4E00\u4E2AJSON\u5BF9\u8C61 {"mode":"plan"\u6216"build","steps":[...],"summary":"\u4E00\u53E5\u8BDD\u4E2D\u6587"}\uFF0C\u4E0D\u8981\u8F93\u51FA\u5176\u4ED6\u6587\u5B57\u3002',
    "## PlanStep \u79CD\u7C7B\uFF1A",
    '{"kind":"setTask","task":"...","tables":300,"domain":"\u8DE8\u57DF","deadline":"2026-11-20","shards":3}(\u5B57\u6BB5\u5747\u53EF\u7701)',
    '{"kind":"addStation","ids":["S3","S4"]} {"kind":"delStation","ids":["S7"]}',
    '{"kind":"bind","sid":"S6","slot":"seat|skill|know|tool","assetId":"..."} {"kind":"unbind",...} {"kind":"setTier","sid":"S6","tier":"\u91CD|\u4E2D|\u7701"}',
    '{"kind":"applyScenario","name":"\u6302\u8F7D\u6279|\u8F7B\u91CF\u6279|\u5168\u68C0"} {"kind":"simulate"} {"kind":"publish"} {"kind":"inherit","key":"\u5173\u952E\u8BCD"}',
    `## \u6CE8\u518C\u8868\uFF1A\u5DE5\u5E8F ${WORKFLOWS.map((w) => `${w.id}${w.name}`).join("\uFF1B")}\uFF1B\u5E2D\u4F4D ${SEATS.map((s) => s.id).join(",")}\uFF1B\u6280\u80FD ${SKILLS.map((s) => s.id).join(",")}\uFF1B\u77E5\u8BC6 ${KNOWS.map((k2) => k2.id).join(",")}\uFF1B\u5DE5\u5177 ${TOOLS.map((t) => t.id).join(",")}`,
    `## \u5F53\u524D\u753B\u5E03\uFF1Atask=${st.task || "\u65E0"}\uFF1Bstations=[${st.stations.join(",")}]\uFF1Bbind=${bindDig || "\u7A7A"}`,
    '## \u5E73\u53F0\u75AB\u82D7\uFF08\u8FDD\u53CD\u65F6\u8C03\u6574step\u5E76\u5728summary\u8BF4\u660E\uFF09\uFF1A\u67D0\u7AD9\u5DF2\u6302\u22653\u4EF6\u5DE5\u5177\u5219\u4E0D\u518D\u8FFD\u52A0\u5DE5\u5177\uFF1BS6/S9\u53CC\u7B7E\u7AD9\u4E0D\u5F97\u8BBE"\u7701"\u6863\uFF1B\u8868\u6570>200\u65F6\u5DE5\u5E8F\u96C6\u5FC5\u987B\u542BS9\u3002',
    "## \u8BED\u6C14\u89C4\u5219\uFF1A\u7528\u6237\u53EA\u8981\u89C4\u5212/\u65B9\u6848/\u600E\u4E48\u505A\u2192mode=plan\uFF08\u53EA\u7ED9\u6B65\u9AA4\u6E05\u5355\uFF09\uFF1B\u660E\u786E\u6307\u4EE4\u2192mode=build\u3002\u8D44\u6E90\u4E00\u5F8B\u7528\u6CE8\u518C\u8868ID\u3002"
  ].join("\n");
}
async function llmTranslate(text, ctx, cfg) {
  const call = async (msgs) => {
    const res = await fetch(cfg.endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json", ...cfg.apiKey ? { Authorization: `Bearer ${cfg.apiKey}` } : {} },
      body: JSON.stringify({ model: cfg.model || "default", temperature: 0.2, messages: msgs })
    });
    if (!res.ok) throw new Error(`\u7F51\u5173HTTP ${res.status}`);
    const data = await res.json();
    const c = data?.choices?.[0]?.message?.content ?? data?.content;
    if (typeof c !== "string" || !c.trim()) throw new Error("\u7F51\u5173\u8FD4\u56DE\u4E3A\u7A7A");
    return c;
  };
  const parseReply = (raw) => {
    const m = raw.match(/\{[\s\S]*\}/);
    if (!m) throw new Error("\u8FD4\u56DE\u4E0D\u542BJSON\u5BF9\u8C61");
    const o = JSON.parse(m[0]);
    if (!Array.isArray(o.steps)) throw new Error("steps\u4E0D\u662F\u6570\u7EC4");
    const steps = o.steps;
    const errs = parseValidate(steps, ctx);
    if (errs.length) throw new Error(`\u6821\u9A8C\u5931\u8D25: ${errs.join(";")}`);
    return {
      mode: ctx.mode === "plan" ? "plan" : o.mode === "plan" ? "plan" : "build",
      steps,
      summary: String(o.summary || ""),
      brain: "llm",
      confidence: 0.9,
      warnings: vaccines(ctx.st, steps)
    };
  };
  const sys = sysPrompt(ctx);
  try {
    return parseReply(await call([{ role: "system", content: sys }, { role: "user", content: text }]));
  } catch (e1) {
    const second = await call([
      { role: "system", content: sys },
      { role: "user", content: text },
      { role: "assistant", content: "\uFF08\u4E0A\u6B21\u8F93\u51FA\u4E0D\u5408\u683C\uFF09" },
      { role: "user", content: `\u4E0A\u6B21\u9519\u8BEF: ${e1.message}\u3002\u8BF7\u4E25\u683C\u6309\u8F93\u51FA\u5951\u7EA6\u91CD\u7ED9JSON\u3002` }
    ]);
    return parseReply(second);
  }
}
async function translate(text, ctx, cfg) {
  if (cfg && cfg.endpoint) {
    try {
      return await llmTranslate(text, ctx, cfg);
    } catch (e) {
      const r2 = ruleTranslate(text, ctx);
      r2.fallbackNote = `LLM\u5927\u8111\u4E0D\u53EF\u7528\uFF08${e.message}\uFF09\uFF0C\u5DF2\u56DE\u9000\u5185\u7F6E\u8F6C\u8BD1\u5668`;
      return r2;
    }
  }
  return ruleTranslate(text, ctx);
}

// src/views/StudioCopilot.tsx
import { jsx as jsx6, jsxs as jsxs6 } from "react/jsx-runtime";
var mseq = 0;
var mid = () => `m-${Date.now().toString(36)}-${mseq++}`;
function StudioCopilot(props) {
  const { st, ws, open, onClose, commit, onRunSim } = props;
  const CHAT_KEY = `dgp-copilot-${ws}`;
  const [msgs, setMsgs] = useState6([]);
  const [text, setText] = useState6("");
  const [mode, setMode] = useState6("build");
  const [cfg, setCfg] = useState6({ endpoint: "", apiKey: "", model: "" });
  const [showCfg, setShowCfg] = useState6(false);
  const [showLedger, setShowLedger] = useState6(true);
  const [busy, setBusy] = useState6(false);
  const [customAns, setCustomAns] = useState6({});
  const msgsRef = useRef(null);
  const fileRef = useRef(null);
  const lastSim = useRef(null);
  useEffect3(() => {
    try {
      const raw = JSON.parse(localStorage.getItem(CHAT_KEY) || "[]");
      if (Array.isArray(raw) && raw.length) setMsgs(raw);
      else seed();
    } catch {
      seed();
    }
    setCfg(loadCfg(ws));
  }, [CHAT_KEY, ws]);
  const seed = () => setMsgs([{ id: mid(), role: "ai", text: '\u{1F91D} \u5171\u521B\u526F\u9A7E\u5C31\u4F4D\u2014\u2014\u53EA\u8F6C\u8BD1\u4E0D\u51B3\u7B56\u3002\u8BD5\u8BD5\uFF1A\n"\u5EFA\u4EFB\u52A1 \u7B2C9\u6279 300\u8868 \u57DF \u8DE8\u57DF" \u2192 "\u573A\u666F \u6302\u8F7D\u6279" \u2192 "\u7ED9S6\u7ED1\u6280\u80FD \u5B9E\u4F53\u5408\u5E76" \u2192 "\u8DD1\u6C99\u76D8" \u2192 "\u53D1\u5E03"\n\u89C4\u5212\u7528 \u{1F9ED}plan\uFF0C\u843D\u56FE\u7528 \u{1F528}build\uFF08\u5148\u51FAdiff\u9884\u89C8\uFF0C\u786E\u8BA4\u624D\u843D\u69FD\uFF09\u3002' }]);
  const push = (m) => setMsgs((prev) => {
    const next = [...prev, m].slice(-200);
    try {
      localStorage.setItem(CHAT_KEY, JSON.stringify(next));
    } catch {
    }
    return next;
  });
  const pushMany = (ms) => setMsgs((prev) => {
    const next = [...prev, ...ms].slice(-200);
    try {
      localStorage.setItem(CHAT_KEY, JSON.stringify(next));
    } catch {
    }
    return next;
  });
  useEffect3(() => {
    msgsRef.current?.scrollTo({ top: msgsRef.current.scrollHeight });
  }, [msgs.length]);
  useEffect3(() => {
    if (props.sim && props.sim !== lastSim.current && props.sim.events.length) {
      lastSim.current = props.sim;
      push({
        id: mid(),
        role: "run",
        text: `\u25B6 \u6C99\u76D8\uFF1A\u4F30\u7A97 ${props.sim.window.total_h}h\uFF08\u5B9E\u6D4B\u5E26 ${props.sim.baseline.low_h}~${props.sim.baseline.high_h}h\uFF09`,
        run: {
          ok: props.sim.events.map((e) => `${e.t}h ${e.station} ${e.name}\xB7${e.seats.join("/") || "\u2014"}\xB7${e.dur_h}h`),
          problems: props.sim.problems.map((p) => ({ id: p.id, level: p.level, title: `${p.id} ${p.title}`, advice: p.advice }))
        }
      });
    }
  }, [props.sim]);
  const send = async () => {
    const t = text.trim();
    if (!t || busy) return;
    setText("");
    setBusy(true);
    push({ id: mid(), role: "user", text: t });
    try {
      const reply = await translate(t, { st, ws, mode, selSid: props.selSid }, cfg.endpoint ? cfg : null);
      const out = [{ id: mid(), role: "ai", text: reply.summary, brain: reply.brain === "llm" ? "LLM" : "\u5185\u7F6E", conf: reply.confidence, warnings: reply.warnings, fallbackNote: reply.fallbackNote }];
      const asks = reply.steps.filter((s) => s.kind === "ask");
      const wantsSim = reply.steps.some((s) => s.kind === "simulate");
      const wantsPub = reply.steps.some((s) => s.kind === "publish");
      const actionable = reply.steps.filter((s) => !["ask", "simulate", "publish"].includes(s.kind));
      if (asks.length) {
        (st.pending = st.pending || []).push(...asks.map((a) => a.card));
      }
      if (asks.length) out.push({ id: mid(), role: "sys", text: `\u2753 \u5DF2\u53D1 ${asks.length} \u5F20\u51B3\u7B56\u5361\uFF08\u89C1\u4E0A\u65B9\u5F85\u529E\u533A\uFF09\uFF0C\u4EBA\u7B54\u6211\u624D\u52A8` });
      if (reply.mode === "build" && actionable.length) out.push({ id: mid(), role: "diff", steps: actionable, text: `\u5EFA\u8BAE\u53D8\u66F4 ${actionable.length} \u6B65\u2014\u2014\u786E\u8BA4\u540E\u843D\u56FE\uFF08\u4E00\u6B21\u64A4\u9500\u53EF\u6574\u6279\u56DE\u9000\uFF09` });
      if (reply.mode === "plan" && actionable.length) out.push({ id: mid(), role: "sys", text: '\uFF08\u{1F9ED}\u89C4\u5212\u6001\uFF1A\u53EA\u51FA\u8BA1\u5212\u4E0D\u51FA\u56FE\uFF1B\u5207\u{1F528}build\u6216\u8BF4"\u6267\u884C"\u518D\u843D\u56FE\uFF09' });
      if (reply.warnings?.length) out.push({ id: mid(), role: "sys", text: reply.warnings.join("\n") });
      pushMany(out);
      if (asks.length) commit();
      if (wantsSim) setTimeout(onRunSim, 60);
      if (wantsPub) raisePublishCard();
    } catch (e) {
      push({ id: mid(), role: "sys", text: `\u26A0 \u8F6C\u8BD1\u5F02\u5E38: ${e.message}` });
    } finally {
      setBusy(false);
    }
  };
  const applyDiff = (m) => {
    if (!m.steps) return;
    const r2 = applySteps(st, m.steps, ws);
    commit();
    m.resolved = true;
    pushMany([
      m,
      { id: mid(), role: "sys", text: `\u2705 \u5DF2\u5E94\u7528 ${r2.applied.length} \u6B65\uFF08\u21A9 \u64A4\u9500\u4E00\u6B21\u6574\u6279\u56DE\u9000\uFF09` + (r2.deferred.length ? `\uFF1B${r2.deferred.length} \u6B65\u9700\u4EBA\u5DE5/\u6C99\u76D8\u5904\u7406` : "") }
    ]);
    if (r2.deferred.some((d) => d.reason === "run")) setTimeout(onRunSim, 60);
    setMsgs((prev) => prev.filter((x) => x.id !== m.id));
  };
  const answer = (card, value) => {
    st.pending = (st.pending || []).filter((p) => p.id !== card.id);
    commit();
    pushMany([{ id: mid(), role: "sys", text: `\u{1F3AB} \u5DF2\u56DE\u6267\u300C${card.title}\u300D\u2192 ${value}` }]);
    if (card.source === "publish" && /^确认/.test(value)) doPublish();
  };
  const raisePublishCard = () => {
    const v = validate(st);
    if ((st.pending || []).some((p) => p.source === "publish")) return;
    if (!st.stations.length) {
      push({ id: mid(), role: "sys", text: "\u274C \u753B\u5E03\u65E0\u5DE5\u5E8F\uFF0C\u4E0D\u80FD\u53D1\u5E03" });
      return;
    }
    if (v.percent < 100) {
      const bad = v.gates.filter((g2) => !g2.pass).map((g2) => `${g2.id} ${g2.detail}`).join("; ");
      push({ id: mid(), role: "sys", text: `\u26D4 \u516B\u95E8\u672A\u5168\u7EFF(${v.percent}%)\uFF1A${bad}` });
      return;
    }
    const mani = buildManifest(st);
    (st.pending = st.pending || []).push({
      id: `pub-${Date.now().toString(36)}`,
      title: `\u53D1\u5E03\u8BC4\u5BA1 \xB7 ${(st.pub?.version || 0) + 1} \u7248`,
      source: "publish",
      createdAt: (/* @__PURE__ */ new Date()).toISOString(),
      body: `${st.stations.length}\u7AD9 \uFF5C \u516B\u95E8${v.percent}% \uFF5C \u56DB\u4EF6\u5957\uFF1A\u5E2D\u4F4D${new Set(st.stations.flatMap((s) => st.bind[s]?.seats || [])).size}/\u6280\u80FD${new Set(st.stations.flatMap((s) => st.bind[s]?.skills || [])).size}/\u77E5\u8BC6${new Set(st.stations.flatMap((s) => (st.bind[s]?.knowledge || []).map((k2) => k2.id))).size}/\u5DE5\u5177${new Set(st.stations.flatMap((s) => st.bind[s]?.tools || [])).size} \uFF5C md5 ${mani.md5}`,
      schema: { kind: "choice", options: [{ label: `\u786E\u8BA4\u53D1\u5E03 v${(st.pub?.version || 0) + 1}`, value: "\u786E\u8BA4\u53D1\u5E03" }, { label: "\u518D\u6539\u6539", value: "\u53D6\u6D88" }] }
    });
    commit();
  };
  const doPublish = () => {
    const r2 = publish(st);
    if (!r2.ok) {
      push({ id: mid(), role: "sys", text: `\u274C \u53D1\u5E03\u5931\u8D25: ${r2.reason}` });
      return;
    }
    const mf = buildManifest(st);
    saveLedger(ws, { ts: (/* @__PURE__ */ new Date()).toISOString(), task: st.task, manifestMd5: mf.md5, manifest: mf.json, version: r2.version, dsl: r2.dsl });
    commit();
    push({ id: mid(), role: "sys", text: `\u{1F9C0} \u5DF2\u53D1\u5E03 v${r2.version}\uFF08\u5FEB\u7167md5 ${r2.md5?.slice(0, 8)}\uFF09\u2014\u2014\u751F\u4EA7\u8DD1\u6B64\u7248\uFF0C\u7EE7\u7EED\u7F16\u8F91\u53EA\u52A8\u8349\u7A3F\uFF1B\u70B9 \u21E9YAML \u7559\u5B58\u8FDB git` });
  };
  const exportYaml = () => {
    const snap = buildSnapshot(st, { version: st.pub?.version || 0, at: st.pub?.at || "", status: st.status === "published" ? "published" : "draft" }, { percent: validate(st).percent, passed: validate(st).passed });
    const blob = new Blob([emitDsl(snap)], { type: "text/yaml" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = dslFileName(snap);
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 5e3);
  };
  const importYml = (f) => {
    const rd = new FileReader();
    rd.onload = () => {
      const r2 = importFromDsl(st, String(rd.result || ""));
      if (r2.ok) {
        commit();
        pushMany([{ id: mid(), role: "sys", text: `\u21E7 \u5DF2\u5BFC\u5165\u4E3A\u8349\u7A3F\uFF08\u21A9 \u64A4\u9500\u53EF\u6574\u6279\u56DE\u9000\uFF09` }]);
      } else push({ id: mid(), role: "sys", text: `\u274C \u5BFC\u5165\u5931\u8D25: ${r2.error}` });
    };
    rd.readAsText(f);
  };
  const TPL_KEY = `dgp-wf-tpls-${ws}`;
  const tpls = (() => {
    try {
      return JSON.parse(localStorage.getItem(TPL_KEY) || "[]");
    } catch {
      return [];
    }
  })();
  const saveTpl = (name, dsl) => {
    const xs = [{ id: `tpl-${Date.now().toString(36)}`, name, at: (/* @__PURE__ */ new Date()).toISOString(), dsl }, ...tpls].slice(0, 20);
    try {
      localStorage.setItem(TPL_KEY, JSON.stringify(xs));
    } catch {
    }
  };
  const loadDsl = (dsl) => {
    const r2 = importFromDsl(st, dsl);
    if (r2.ok) {
      commit();
      push({ id: mid(), role: "sys", text: "\u29C9 \u5DF2\u590D\u5236\u5230\u753B\u5E03\uFF08\u65B0\u8349\u7A3F\uFF09" });
    } else push({ id: mid(), role: "sys", text: `\u274C ${r2.error}` });
  };
  const toSkill = (task, dslText) => {
    const SK_KEY = `dgp-skills-${ws}`;
    let store = { customs: [], overrides: {} };
    try {
      store = JSON.parse(localStorage.getItem(SK_KEY) || "{}");
      store.customs = store.customs || [];
    } catch {
    }
    const d = JSON.parse(JSON.stringify({ stations: st.stations.map((s) => `${s} ${WF_MAP[s]?.name || ""}`) }));
    const body = [
      `# ${task}`,
      "## \u9002\u7528\u573A\u666F",
      `\u7531\u4EFB\u52A1\u4E2D\u5FC3\u53D1\u5E03\u6D41\u7A0B\u56FA\u5316\uFF08${(/* @__PURE__ */ new Date()).toLocaleString()}\uFF09`,
      "## \u6267\u884C\u6B65\u9AA4",
      ...dslText ? d.stations.map((s, i) => `${i + 1}. ${s} \u2014\u2014 \u4E94\u4EF6\u5957\u89C1\u6D3E\u53D1\u5355`) : d.stations.map((s, i) => `${i + 1}. ${s}`),
      "## \u505C\u6B62\u786E\u8BA4",
      "\u516B\u95E8\u5168\u7EFF + \u4EBA\u5DE5\u786E\u8BA4\u540E\u65B9\u53EF\u5165BDC\uFF08T5\u7EC8\u5BA1\u4EBA\u5DE5\uFF09"
    ].join("\n");
    store.customs.unshift({ id: `wf-${Date.now().toString(36)}`, name: `${task}\xB7\u6D41\u7A0B\u6280\u80FD`, desc: "\u4EFB\u52A1\u4E2D\u5FC3\u4E00\u952E\u56FA\u5316\uFF08\u6267\u884C\u6B65\u9AA4=\u53D1\u5E03\u6D41\u7A0B\u810A\u67F1\u7EBF\uFF09", domain: "D0", form: "SKILL\u5305", body, files: [], version: "1.0.0", custom: true });
    try {
      localStorage.setItem(SK_KEY, JSON.stringify(store));
      push({ id: mid(), role: "sys", text: "\u26A1 \u5DF2\u56FA\u5316\u4E3A\u81EA\u5EFA\u6280\u80FD\uFF08\u80FD\u529B\u5E93\u2192\u81EA\u5EFA\u53EF\u89C1\uFF09" });
    } catch {
    }
  };
  const aiFix = () => {
    const [ns, diffs] = autoRebind(st);
    if (!diffs.length) {
      push({ id: mid(), role: "sys", text: "\u267B \u65E0\u81EA\u52A8\u4FEE\u590D\u5EFA\u8BAE\uFF08\u6216\u5DF2\u9F50\uFF09" });
      return;
    }
    pushMany([
      { id: mid(), role: "diff", text: `\u267B \u8D44\u6E90\u91CD\u7F16\u6392\u5EFA\u8BAE ${diffs.length} \u6761`, steps: [], resolved: false },
      { id: mid(), role: "sys", text: diffs.join("\n") + '\n\u2192 \u70B9\u53F3\u4FA7"\u5E94\u7528\u4FEE\u590D"\u843D\u56FE' }
    ]);
  };
  const applyFix = () => {
    const [ns] = autoRebind(st);
    st.stations = ns.stations;
    st.bind = ns.bind;
    st.params = ns.params;
    st.redlines = ns.redlines;
    commit();
    push({ id: mid(), role: "sys", text: "\u2705 \u4FEE\u590D\u5DF2\u5E94\u7528\uFF08\u21A9 \u53EF\u56DE\u9000\uFF09" });
  };
  const atMention = /@([\w一-龥]*)$/.exec(text);
  const suggestions = atMention ? [
    ...SEATS.slice(0, 15).map((s) => ({ t: "\u5E2D\u4F4D", label: `${s.id} ${s.name}` })),
    ...SKILLS.map((s) => ({ t: "\u6280\u80FD", label: `${s.id} ${s.name}` })),
    ...KNOWS.map((s) => ({ t: "\u77E5\u8BC6", label: `${s.id} ${s.name}` })),
    ...TOOLS.map((s) => ({ t: "\u5DE5\u5177", label: `${s.id} ${s.name}` }))
  ].filter((x) => atMention[1] && x.label.includes(atMention[1])).slice(0, 8) : [];
  if (!open) return null;
  const pend = st.pending || [];
  const brainBadge = cfg.endpoint ? `LLM:${cfg.model || "?"}` : "\u5185\u7F6E\u8F6C\u8BD1";
  return /* @__PURE__ */ jsxs6("div", { className: platform_default.cpWrap, children: [
    /* @__PURE__ */ jsxs6("div", { className: platform_default.cpHead, children: [
      /* @__PURE__ */ jsx6("b", { children: "\u{1F91D} AI \u5171\u521B" }),
      /* @__PURE__ */ jsx6("span", { className: platform_default.cpBadge, children: brainBadge }),
      /* @__PURE__ */ jsx6("span", { className: platform_default.cpBadge, children: st.status === "published" ? `\u5DF2\u53D1\u5E03 v${st.pub?.version}` : "\u8349\u7A3F" }),
      /* @__PURE__ */ jsxs6("div", { style: { marginLeft: "auto", display: "flex", gap: 4 }, children: [
        /* @__PURE__ */ jsx6("button", { className: `${platform_default.cpModeBtn} ${mode === "plan" ? platform_default.cpModeOn : ""}`, onClick: () => setMode("plan"), title: "\u53EA\u51FA\u8BA1\u5212\u4E0D\u51FA\u56FE", children: "\u{1F9ED}plan" }),
        /* @__PURE__ */ jsx6("button", { className: `${platform_default.cpModeBtn} ${mode === "build" ? platform_default.cpModeOn : ""}`, onClick: () => setMode("build"), title: "diff\u786E\u8BA4\u540E\u843D\u56FE", children: "\u{1F528}build" }),
        /* @__PURE__ */ jsx6("button", { className: platform_default.cpModeBtn, onClick: () => setShowCfg((v) => !v), children: "\u2699" }),
        /* @__PURE__ */ jsx6("button", { className: platform_default.cpModeBtn, onClick: onClose, children: "\u2715" })
      ] })
    ] }),
    showCfg ? /* @__PURE__ */ jsxs6("div", { className: platform_default.cpCfg, children: [
      /* @__PURE__ */ jsx6("div", { className: platform_default.dim, style: { fontSize: 10 }, children: "\u53CC\u6A21\u5927\u8111\uFF1A\u9ED8\u8BA4\u5185\u7F6E\u786E\u5B9A\u6027\u8F6C\u8BD1\uFF08\u79BB\u7EBF\u53EF\u7528\uFF09\uFF1B\u914D\u7F6E\u7F51\u5173\u540E\u8D70 LLM\uFF08OpenAI \u517C\u5BB9 /chat/completions\uFF09\uFF0C\u5931\u8D25\u81EA\u52A8\u56DE\u9000\u3002key \u4EC5\u5B58\u672C\u7A7A\u95F4 localStorage\uFF0C\u4E0D\u56DE\u663E\u3002" }),
      /* @__PURE__ */ jsx6("input", { className: platform_default.cpInp, placeholder: "\u7F51\u5173\u5730\u5740 https://\u2026/chat/completions", defaultValue: cfg.endpoint, onBlur: (e) => {
        const c = { ...cfg, endpoint: e.target.value.trim() };
        setCfg(c);
        saveCfg(ws, c);
      } }),
      /* @__PURE__ */ jsx6("input", { className: platform_default.cpInp, placeholder: "\u6A21\u578B\u540D", defaultValue: cfg.model, onBlur: (e) => {
        const c = { ...cfg, model: e.target.value.trim() };
        setCfg(c);
        saveCfg(ws, c);
      } }),
      /* @__PURE__ */ jsx6("input", { className: platform_default.cpInp, type: "password", placeholder: cfg.apiKey ? maskKey(cfg.apiKey) : "API Key\uFF08\u7559\u7A7A=\u7528\u5185\u7F6E\u5927\u8111\uFF09", onBlur: (e) => {
        const v = e.target.value.trim();
        if (!v) return;
        const c = { ...cfg, apiKey: v };
        setCfg(c);
        saveCfg(ws, c);
      } })
    ] }) : null,
    props.selSid ? /* @__PURE__ */ jsxs6("div", { className: platform_default.cpCtx, children: [
      "\u{1F3AF} \u4E0A\u4E0B\u6587\uFF1A",
      props.selSid,
      " ",
      WF_MAP[props.selSid]?.name || "",
      "\uFF08\u70B9\u7AD9\u70B9\u5361\u6807\u9898\u5207\u6362\uFF1B@ \u53EF\u5F15\u7528\u8D44\u6E90\uFF09"
    ] }) : null,
    pend.length ? /* @__PURE__ */ jsxs6("div", { className: platform_default.cpCardBox, children: [
      /* @__PURE__ */ jsxs6("div", { className: platform_default.dim, style: { fontSize: 10, marginBottom: 4 }, children: [
        "\u5F85\u529E\u51B3\u7B56\u5361\uFF08",
        pend.length,
        "\uFF09\u2014\u2014\u5BA1\u6279\u7B49\u5F85=\u6301\u4E45\u72B6\u6001\uFF0C\u5237\u65B0\u4E0D\u4E22"
      ] }),
      pend.map((card) => /* @__PURE__ */ jsxs6("div", { className: platform_default.cpCard, children: [
        /* @__PURE__ */ jsxs6("b", { style: { fontSize: 11.5 }, children: [
          card.source === "publish" ? "\u{1F9C0}" : "\u2753",
          " ",
          card.title
        ] }),
        card.body ? /* @__PURE__ */ jsx6("div", { className: platform_default.dim, style: { fontSize: 10.5, margin: "3px 0" }, children: card.body }) : null,
        card.schema.kind === "choice" ? /* @__PURE__ */ jsxs6("div", { style: { display: "flex", gap: 4, flexWrap: "wrap" }, children: [
          card.schema.options.map((o) => /* @__PURE__ */ jsx6("button", { className: platform_default.cpChip, onClick: () => answer(card, o.value), children: o.label }, o.value)),
          card.schema.allowCustom ? /* @__PURE__ */ jsxs6("span", { style: { display: "flex", gap: 3 }, children: [
            /* @__PURE__ */ jsx6("input", { className: platform_default.cpInp, style: { width: 110 }, placeholder: "\u81EA\u5B9A\u4E49\u2026", value: customAns[card.id] || "", onChange: (e) => setCustomAns({ ...customAns, [card.id]: e.target.value }) }),
            /* @__PURE__ */ jsx6("button", { className: platform_default.cpChip, disabled: !customAns[card.id], onClick: () => answer(card, customAns[card.id]), children: "\u9001" })
          ] }) : null
        ] }) : card.schema.kind === "input" ? /* @__PURE__ */ jsxs6("span", { style: { display: "flex", gap: 3 }, children: [
          /* @__PURE__ */ jsx6("input", { className: platform_default.cpInp, placeholder: card.schema.placeholder, value: customAns[card.id] || "", onChange: (e) => setCustomAns({ ...customAns, [card.id]: e.target.value }) }),
          /* @__PURE__ */ jsx6("button", { className: platform_default.cpChip, disabled: !customAns[card.id], onClick: () => answer(card, customAns[card.id] || ""), children: "\u9001" })
        ] }) : /* @__PURE__ */ jsxs6("div", { style: { display: "flex", gap: 4 }, children: [
          /* @__PURE__ */ jsx6("button", { className: platform_default.cpChip, onClick: () => answer(card, "\u786E\u8BA4"), children: "\u786E\u8BA4" }),
          /* @__PURE__ */ jsx6("button", { className: platform_default.cpChip, onClick: () => answer(card, "\u53D6\u6D88"), children: "\u53D6\u6D88" })
        ] })
      ] }, card.id))
    ] }) : null,
    /* @__PURE__ */ jsx6("div", { ref: msgsRef, className: platform_default.cpMsgs, children: msgs.map((m) => /* @__PURE__ */ jsxs6("div", { children: [
      m.role === "user" ? /* @__PURE__ */ jsx6("div", { className: platform_default.cpUser, children: m.text }) : null,
      m.role === "ai" ? /* @__PURE__ */ jsxs6("div", { className: platform_default.cpAI, children: [
        m.text,
        m.brain ? /* @__PURE__ */ jsxs6("span", { className: platform_default.cpBadge, children: [
          m.brain,
          "\xB7",
          Math.round((m.conf || 0) * 100),
          "%"
        ] }) : null,
        m.fallbackNote ? /* @__PURE__ */ jsxs6("div", { className: platform_default.dim, style: { fontSize: 10, marginTop: 3 }, children: [
          "\u26A0 ",
          m.fallbackNote
        ] }) : null,
        m.warnings?.length ? /* @__PURE__ */ jsx6("div", { style: { fontSize: 10, color: "#b45309", marginTop: 3 }, children: m.warnings.join("\uFF1B") }) : null
      ] }) : null,
      m.role === "sys" ? /* @__PURE__ */ jsx6("div", { className: platform_default.cpSys, children: m.text }) : null,
      m.role === "run" ? /* @__PURE__ */ jsxs6("div", { className: platform_default.cpRun, children: [
        m.run?.ok.map((l, i) => /* @__PURE__ */ jsxs6("div", { style: { fontSize: 10, color: i === m.run.ok.length - 1 ? "#059669" : "#475569" }, children: [
          "\u25AA ",
          l
        ] }, i)),
        m.run?.problems.map((p) => /* @__PURE__ */ jsxs6("div", { style: { fontSize: 10.5, marginTop: 3 }, children: [
          p.level === "red" ? "\u{1F534}" : "\u{1F7E1}",
          " ",
          p.title,
          " ",
          /* @__PURE__ */ jsxs6("span", { className: platform_default.dim, children: [
            "\u2192 ",
            p.advice
          ] })
        ] }, p.id)),
        m.run && !m.run.problems.length ? /* @__PURE__ */ jsx6("div", { style: { fontSize: 10.5, color: "#059669" }, children: "\u2705 \u65E0\u9884\u6D4B\u95EE\u9898" }) : null,
        m.run?.problems.length ? /* @__PURE__ */ jsxs6("div", { style: { marginTop: 4, display: "flex", gap: 4 }, children: [
          /* @__PURE__ */ jsx6("button", { className: platform_default.cpChip, onClick: aiFix, children: "\u{1F527} \u8BA9AI\u4FEE\uFF08autoRebind\uFF09" }),
          /* @__PURE__ */ jsx6("button", { className: platform_default.cpChip, onClick: applyFix, children: "\u5E94\u7528\u4FEE\u590D" })
        ] }) : null
      ] }) : null,
      m.role === "diff" && !m.resolved ? /* @__PURE__ */ jsxs6("div", { className: platform_default.cpDiff, children: [
        /* @__PURE__ */ jsxs6("div", { style: { fontSize: 11, fontWeight: 700, marginBottom: 4 }, children: [
          "\u{1F4CB} ",
          m.text
        ] }),
        m.steps?.length ? m.steps.map((l, i) => /* @__PURE__ */ jsxs6("div", { style: { fontSize: 10.5, fontFamily: "inherit" }, children: [
          "\xB7 ",
          stepsToLines([l])[0]
        ] }, i)) : null,
        /* @__PURE__ */ jsxs6("div", { style: { marginTop: 5, display: "flex", gap: 4 }, children: [
          /* @__PURE__ */ jsx6("button", { className: platform_default.cpChip, onClick: () => applyDiff(m), disabled: !m.steps?.length, children: "\u2705 \u5E94\u7528\u5230\u753B\u5E03" }),
          /* @__PURE__ */ jsx6("button", { className: platform_default.cpChip, onClick: () => setMsgs((prev) => prev.filter((x) => x.id !== m.id)), children: "\u2715 \u4E22\u5F03" })
        ] })
      ] }) : null
    ] }, m.id)) }),
    showLedger ? /* @__PURE__ */ jsxs6("div", { className: platform_default.cpLedger, children: [
      /* @__PURE__ */ jsxs6("div", { className: platform_default.dim, style: { fontSize: 10, display: "flex", alignItems: "center", gap: 6 }, children: [
        "\u{1F5C2} \u53D1\u5E03\u53F0\u8D26\xB7\u4E09\u901A\u9053\u6C89\u6DC0\uFF08\u6700\u8FD1",
        Math.min(loadLedgers(ws).length, 5),
        "\u6761\uFF09",
        /* @__PURE__ */ jsx6("button", { className: platform_default.cpChip, style: { marginLeft: "auto" }, onClick: () => setShowLedger(false), children: "\u6536\u8D77" })
      ] }),
      loadLedgers(ws).slice(0, 5).map((r2, i) => /* @__PURE__ */ jsxs6("div", { style: { fontSize: 10.5, display: "flex", gap: 4, alignItems: "center", padding: "2px 0", borderBottom: "1px dashed #e2e8f0" }, children: [
        /* @__PURE__ */ jsxs6("span", { style: { flex: 1, minWidth: 0, overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }, children: [
          r2.task || "\u672A\u547D\u540D",
          r2.version ? `\xB7v${r2.version}` : ""
        ] }),
        /* @__PURE__ */ jsx6("button", { className: platform_default.cpChip, title: "\u590D\u5236\u5230\u753B\u5E03\uFF08\u65B0\u8349\u7A3F\uFF09", onClick: () => r2.dsl ? loadDsl(r2.dsl) : (inheritLedger(st, r2), commit()), children: "\u29C9" }),
        /* @__PURE__ */ jsx6("button", { className: platform_default.cpChip, title: "\u53E6\u5B58\u4E3A\u6A21\u677F", onClick: () => saveTpl(r2.task || "\u672A\u547D\u540D", r2.dsl || ""), disabled: !r2.dsl, children: "\u{1F4BE}" }),
        /* @__PURE__ */ jsx6("button", { className: platform_default.cpChip, title: "\u4E00\u952E\u56FA\u5316\u4E3A\u6280\u80FD", onClick: () => toSkill(r2.task || "\u6D41\u7A0B", r2.dsl || ""), disabled: !r2.dsl, children: "\u26A1" })
      ] }, i)),
      tpls.length ? /* @__PURE__ */ jsxs6("div", { className: platform_default.dim, style: { fontSize: 10, marginTop: 3 }, children: [
        "\u6A21\u677F\uFF1A",
        tpls.slice(0, 4).map((tp) => /* @__PURE__ */ jsx6("button", { className: platform_default.cpChip, style: { marginLeft: 3 }, onClick: () => loadDsl(tp.dsl), title: tp.at, children: tp.name.slice(0, 12) }, tp.id))
      ] }) : null,
      !loadLedgers(ws).length ? /* @__PURE__ */ jsx6("div", { className: platform_default.dim, style: { fontSize: 10 }, children: "\u6682\u65E0\u53D1\u5E03\u8BB0\u5F55\u2014\u2014\u516B\u95E8\u5168\u7EFF\u540E\u7ECF\u8BC4\u5BA1\u5361\u53D1\u5E03\uFF0C\u5373\u53EF\u6C89\u6DC0" }) : null
    ] }) : /* @__PURE__ */ jsx6("button", { className: platform_default.cpChip, style: { margin: "0 8px 4px" }, onClick: () => setShowLedger(true), children: "\u{1F5C2} \u53F0\u8D26\u4E0E\u6C89\u6DC0" }),
    /* @__PURE__ */ jsxs6("div", { className: platform_default.cpInputRow, children: [
      /* @__PURE__ */ jsx6("input", { ref: fileRef, type: "file", accept: ".yaml,.yml,.txt", style: { display: "none" }, onChange: (e) => {
        const f = e.target.files?.[0];
        if (f) importYml(f);
        e.currentTarget.value = "";
      } }),
      /* @__PURE__ */ jsxs6("div", { style: { display: "flex", gap: 4, marginBottom: 4 }, children: [
        /* @__PURE__ */ jsx6("button", { className: platform_default.cpChip, onClick: raisePublishCard, children: "\u{1F9C0} \u53D1\u5E03" }),
        /* @__PURE__ */ jsx6("button", { className: platform_default.cpChip, onClick: exportYaml, children: "\u21E9YAML" }),
        /* @__PURE__ */ jsx6("button", { className: platform_default.cpChip, onClick: () => fileRef.current?.click(), children: "\u21E7YAML" }),
        /* @__PURE__ */ jsx6("button", { className: platform_default.cpChip, onClick: onRunSim, children: "\u25B6\u6C99\u76D8" })
      ] }),
      suggestions.length ? /* @__PURE__ */ jsx6("div", { style: { display: "flex", gap: 3, flexWrap: "wrap", marginBottom: 4 }, children: suggestions.map((s) => /* @__PURE__ */ jsxs6("button", { className: platform_default.cpChip, onClick: () => setText(text.replace(/@[\w一-龥]*$/, `${s.label} `)), children: [
        s.t,
        "\xB7",
        s.label
      ] }, s.label)) }) : null,
      /* @__PURE__ */ jsxs6("div", { style: { display: "flex", gap: 4 }, children: [
        /* @__PURE__ */ jsx6("input", { className: platform_default.cpInp, style: { flex: 1 }, value: text, placeholder: "\u81EA\u7136\u8BED\u8A00\u5171\u521B\uFF0C\u5982\uFF1A\u7ED9S6\u7ED1\u6280\u80FD \u5B9E\u4F53\u5408\u5E76 \uFF5C @\u5F15\u7528\u8D44\u6E90", onChange: (e) => setText(e.target.value), onKeyDown: (e) => {
          if (e.key === "Enter") send();
        } }),
        /* @__PURE__ */ jsx6("button", { className: platform_default.cpSend, onClick: send, disabled: busy, children: busy ? "\u2026" : "\u53D1\u9001" })
      ] })
    ] })
  ] });
}

// src/views/Studio.tsx
import { jsx as jsx7, jsxs as jsxs7 } from "react/jsx-runtime";
var seatGroups = Array.from(new Set(SEATS.map((s) => s.role)));
var GROUP_NAME = { \u6307\u6325: "\u6307\u6325\u7EC4", \u4E13\u5458: "\u5DE5\u5E8F\u7EC4", \u8D28\u68C0: "\u8D28\u68C0\u7EC4", \u4FEE\u590D: "\u4FEE\u590D\u7EC4", \u673A\u52A8: "\u673A\u52A8\u7EC4", \u524D\u53F0: "\u670D\u52A1\u7EC4" };
var SLOT_LABEL = { station: "", seat: "\u5E2D\u4F4D", skill: "\u6280\u80FD", know: "\u77E5\u8BC6", tool: "\u5DE5\u5177" };
function confOf(st, sid) {
  const b = st.bind[sid];
  if (!b || !b.seats.length) return { c: "yellow", label: "\u672A\u914D\u5E2D" };
  const models = b.seats.map((x) => SEAT_MAP[x]?.model).filter(Boolean);
  if (WORKFLOWS.find((w) => w.id === sid)?.dual && (new Set(models).size < models.length || models.length < 2)) return { c: "red", label: "<0.6 \u62E6\u622A" };
  if (!b.rules.length) return { c: "yellow", label: "\u590D\u6838" };
  return { c: "green", label: ">0.8" };
}
var confColor = (c) => c === "green" ? "#10b981" : c === "yellow" ? "#f59e0b" : "#ef4444";
var defaultBind = (sid) => {
  const w = WORKFLOWS.find((x) => x.id === sid);
  return { seats: [...w.seats], skills: [...w.skills], knowledge: w.knowledge.map((k2) => ({ ...k2 })), rules: [...w.rules], tools: [...w.tools], tier: w.tier };
};
function Studio({ workspaceId }) {
  const KEY = `dgp-studio-${workspaceId || "default"}`;
  const stRef = useRef2(newState());
  const histRef = useRef2([]);
  const prevSnapRef = useRef2("");
  const [selSid, setSelSid] = useState7(null);
  const [cpOpen, setCpOpen] = useState7(true);
  const [ver, setVer] = useState7(0);
  const [picked, setPicked] = useState7(null);
  const [hover, setHover] = useState7(null);
  const [mf, setMf] = useState7("");
  const [pubOut, setPubOut] = useState7("");
  const [sim, setSim] = useState7(null);
  const [palTab, setPalTab] = useState7("station");
  const canvasRef = useRef2(null);
  useEffect4(() => {
    try {
      const raw = localStorage.getItem(KEY);
      if (raw) stRef.current = { ...newState(), ...JSON.parse(raw) };
    } catch {
    }
    prevSnapRef.current = JSON.stringify(stRef.current);
    setVer((v2) => v2 + 1);
  }, [KEY]);
  useEffect4(() => {
    const esc = (e) => {
      if (e.key === "Escape") setPicked(null);
    };
    window.addEventListener("keydown", esc);
    return () => window.removeEventListener("keydown", esc);
  }, []);
  const st = stRef.current;
  const commit = (snapshot = true) => {
    const cur = JSON.stringify(stRef.current);
    if (snapshot) {
      histRef.current.push(prevSnapRef.current || cur);
      if (histRef.current.length > 12) histRef.current.shift();
    }
    prevSnapRef.current = cur;
    try {
      localStorage.setItem(KEY, cur);
    } catch {
    }
    setVer((v2) => v2 + 1);
  };
  const undo = () => {
    const prev = histRef.current.pop();
    if (prev) {
      stRef.current = JSON.parse(prev);
      commit(false);
    }
  };
  const v = useMemo(() => validate(st), [ver, st]);
  const est = estimateWindow(st);
  const addStation = (sid) => {
    if (WORKFLOWS.find((w) => w.id === sid) && !st.stations.includes(sid)) {
      st.stations.push(sid);
      st.stations.sort((a, b) => Number(a.slice(1)) - Number(b.slice(1)));
      st.bind[sid] = defaultBind(sid);
      commit();
    }
  };
  const delStation = (sid) => {
    st.stations = st.stations.filter((x) => x !== sid);
    delete st.bind[sid];
    commit();
  };
  const restoreStation = (sid) => {
    if (st.bind[sid]) {
      st.bind[sid] = defaultBind(sid);
      commit();
    }
  };
  const bind = (sid, kind, id) => {
    const b = st.bind[sid];
    if (!b) return;
    if (kind === "seat") {
      if (!b.seats.includes(id)) b.seats.push(id);
      b.tier = b.seats.map((x) => SEAT_MAP[x]?.tier).filter(Boolean).join("\xD7") || b.tier;
    }
    if (kind === "skill" && !b.skills.includes(id)) b.skills.push(id);
    if (kind === "know" && !b.knowledge.some((k2) => k2.id === id)) b.knowledge.push({ id, version: KNOW_MAP[id]?.version || (id === "\u5B98\u65B9\u6A21\u677F\u539F\u4EF6" ? "\u73B0\u884C\u53E3\u5F84" : "") });
    if (kind === "tool" && !b.tools.includes(id)) b.tools.push(id);
    commit();
  };
  const unbind = (sid, kind, id) => {
    const b = st.bind[sid];
    if (!b) return;
    if (kind === "seat") {
      b.seats = b.seats.filter((x) => x !== id);
      b.tier = b.seats.map((x) => SEAT_MAP[x]?.tier).filter(Boolean).join("\xD7");
    }
    if (kind === "skill") b.skills = b.skills.filter((x) => x !== id);
    if (kind === "know") b.knowledge = b.knowledge.filter((k2) => k2.id !== id);
    if (kind === "tool") b.tools = b.tools.filter((x) => x !== id);
    commit();
  };
  const applyScenario = (name) => {
    st.stations = [...SCENARIOS[name]];
    st.bind = {};
    for (const s of st.stations) st.bind[s] = defaultBind(s);
    commit();
  };
  const reset = () => {
    stRef.current = newState();
    commit();
  };
  const onDragStart = (e, d) => {
    e.dataTransfer.setData("text/plain", JSON.stringify(d));
    e.dataTransfer.effectAllowed = "copy";
    setPicked(d);
  };
  const parseDrag = (e) => {
    try {
      return JSON.parse(e.dataTransfer.getData("text/plain"));
    } catch {
      return picked;
    }
  };
  const dropOnStation = (e, sid) => {
    e.preventDefault();
    e.stopPropagation();
    setHover(null);
    const d = parseDrag(e);
    if (!d) return;
    if (d.kind === "station") {
      addStation(d.id);
      return;
    }
    if (d.kind !== "station") bind(sid, d.kind, d.id);
    setPicked(null);
  };
  const dropOnCanvas = (e) => {
    e.preventDefault();
    setHover(null);
    const d = parseDrag(e);
    if (d?.kind === "station") addStation(d.id);
    setPicked(null);
  };
  const canvasDragOver = (e) => {
    e.preventDefault();
    const el = canvasRef.current;
    if (!el) return;
    const rect = el.getBoundingClientRect();
    const y2 = e.clientY;
    if (y2 - rect.top < 60) el.scrollTop -= 14;
    else if (rect.bottom - y2 < 60) el.scrollTop += 14;
  };
  const P = st.params;
  const setP = (k2, val) => {
    P[k2] = val;
    commit();
  };
  const pickedKind = picked && picked.kind !== "station" ? picked.kind : null;
  const chips = (sid, kind) => {
    const b = st.bind[sid];
    return kind === "seat" ? b.seats.map((x) => ({ id: x, t: x })) : kind === "skill" ? b.skills.map((x) => ({ id: x, t: SKILL_MAP[x]?.name || x })) : kind === "know" ? b.knowledge.map((k2) => ({ id: k2.id, t: `${k2.id}@${k2.version || "?"}` })) : b.tools.map((x) => ({ id: x, t: x }));
  };
  return /* @__PURE__ */ jsxs7("div", { style: { display: "grid", gridTemplateColumns: cpOpen ? "210px 1fr 250px 336px" : "215px 1fr 262px", gap: 10, height: "100%", minHeight: 0 }, children: [
    /* @__PURE__ */ jsxs7("div", { className: `${platform_default.card} ${platform_default.scroll}`, style: { overflowY: "auto", padding: 10, display: "flex", flexDirection: "column", minHeight: 0 }, children: [
      /* @__PURE__ */ jsxs7("div", { className: platform_default.cardTitle, style: { marginBottom: 6 }, children: [
        "\u8D44\u6E90\u5E93",
        /* @__PURE__ */ jsx7("span", { className: platform_default.dim, children: "\u70B9\u51FB\u6216\u62D6\u62FD" })
      ] }),
      /* @__PURE__ */ jsx7("div", { className: platform_default.tabs, style: { marginBottom: 8 }, children: [["station", "\u5DE5\u5E8F"], ["seat", "\u5E2D\u4F4D"], ["skill", "\u6280\u80FD"], ["know", "\u77E5\u8BC6"], ["tool", "\u5DE5\u5177"]].map(([k2, label]) => {
        const n = k2 === "station" ? WORKFLOWS.length : k2 === "seat" ? SEATS.length : k2 === "skill" ? SKILLS.length : k2 === "know" ? KNOWS.length : TOOLS.length;
        return /* @__PURE__ */ jsxs7("button", { className: `${platform_default.tab} ${palTab === k2 ? platform_default.tabActive : ""}`, onClick: () => setPalTab(k2), children: [
          label,
          "\xB7",
          n
        ] }, k2);
      }) }),
      /* @__PURE__ */ jsxs7("div", { className: platform_default.palette, style: { flex: 1, overflowY: "auto", minHeight: 0 }, children: [
        palTab === "station" && WORKFLOWS.map((w) => /* @__PURE__ */ jsxs7(
          "div",
          {
            draggable: true,
            onDragStart: (e) => onDragStart(e, { kind: "station", id: w.id }),
            onClick: () => addStation(w.id),
            title: "\u5355\u51FB\u5373\u5EFA\u7AD9\uFF0C\u4E5F\u53EF\u62D6\u5165\u753B\u5E03",
            className: `${platform_default.palItem} ${st.stations.includes(w.id) ? platform_default.palUsed : ""}`,
            children: [
              /* @__PURE__ */ jsxs7("b", { children: [
                w.id,
                " ",
                w.name
              ] }),
              /* @__PURE__ */ jsxs7("div", { className: platform_default.dim, style: { fontSize: 9.5 }, children: [
                w.seats.join(","),
                " \uFF5C ",
                w.tier,
                "\u6863 \uFF5C \u70B9\u51FB\u5EFA\u7AD9"
              ] })
            ]
          },
          w.id
        )),
        palTab === "seat" && seatGroups.map((g2) => /* @__PURE__ */ jsxs7("div", { children: [
          /* @__PURE__ */ jsx7("div", { className: platform_default.dim, style: { margin: "6px 0 3px" }, children: GROUP_NAME[g2] || g2 }),
          SEATS.filter((x) => x.role === g2).map((x) => /* @__PURE__ */ jsxs7(
            "div",
            {
              draggable: true,
              onDragStart: (e) => onDragStart(e, { kind: "seat", id: x.id }),
              onClick: () => setPicked((p) => p && p.kind === "seat" && p.id === x.id ? null : { kind: "seat", id: x.id }),
              className: `${platform_default.palItem} ${picked?.kind === "seat" && picked?.id === x.id ? platform_default.palPick : ""}`,
              children: [
                /* @__PURE__ */ jsx7("b", { children: x.id }),
                /* @__PURE__ */ jsxs7("div", { className: platform_default.dim, style: { fontSize: 9.5 }, children: [
                  x.name,
                  " \uFF5C ",
                  x.tier,
                  "\u6863"
                ] })
              ]
            },
            x.id
          ))
        ] }, g2)),
        palTab === "skill" && SKILLS.map((x) => /* @__PURE__ */ jsxs7(
          "div",
          {
            draggable: true,
            onDragStart: (e) => onDragStart(e, { kind: "skill", id: x.id }),
            onClick: () => setPicked((p) => p && p.kind === "skill" && p.id === x.id ? null : { kind: "skill", id: x.id }),
            className: `${platform_default.palItem} ${picked?.kind === "skill" && picked?.id === x.id ? platform_default.palPick : ""}`,
            children: [
              /* @__PURE__ */ jsx7("b", { children: x.name }),
              /* @__PURE__ */ jsxs7("div", { className: platform_default.dim, style: { fontSize: 9.5 }, children: [
                x.id,
                " \uFF5C ",
                x.station.join("/")
              ] })
            ]
          },
          x.id
        )),
        palTab === "know" && KNOWS.map((x) => /* @__PURE__ */ jsxs7(
          "div",
          {
            draggable: true,
            onDragStart: (e) => onDragStart(e, { kind: "know", id: x.id }),
            onClick: () => setPicked((p) => p && p.kind === "know" && p.id === x.id ? null : { kind: "know", id: x.id }),
            className: `${platform_default.palItem} ${picked?.kind === "know" && picked?.id === x.id ? platform_default.palPick : ""}`,
            children: [
              /* @__PURE__ */ jsx7("b", { children: x.name }),
              /* @__PURE__ */ jsxs7("div", { className: platform_default.dim, style: { fontSize: 9.5 }, children: [
                x.id,
                "@",
                x.version
              ] })
            ]
          },
          x.id
        )),
        palTab === "tool" && TOOLS.map((x) => /* @__PURE__ */ jsxs7(
          "div",
          {
            draggable: true,
            onDragStart: (e) => onDragStart(e, { kind: "tool", id: x.id }),
            onClick: () => setPicked((p) => p && p.kind === "tool" && p.id === x.id ? null : { kind: "tool", id: x.id }),
            className: `${platform_default.palItem} ${picked?.kind === "tool" && picked?.id === x.id ? platform_default.palPick : ""}`,
            children: [
              /* @__PURE__ */ jsxs7("b", { children: [
                x.id,
                " ",
                x.name
              ] }),
              /* @__PURE__ */ jsx7("div", { className: platform_default.dim, style: { fontSize: 9.5 }, children: x.use })
            ]
          },
          x.id
        ))
      ] })
    ] }),
    /* @__PURE__ */ jsxs7("div", { style: { display: "flex", flexDirection: "column", gap: 10, minHeight: 0 }, children: [
      /* @__PURE__ */ jsxs7("div", { className: platform_default.card, style: { padding: 10 }, children: [
        /* @__PURE__ */ jsxs7("div", { className: platform_default.inputRow, style: { padding: 0, flexWrap: "wrap" }, children: [
          /* @__PURE__ */ jsx7("input", { className: platform_default.inp, style: { minWidth: 130 }, value: st.task || "", placeholder: "\u4EFB\u52A1\u540D", onChange: (e) => {
            st.task = e.target.value || null;
            commit();
          } }),
          /* @__PURE__ */ jsx7("input", { className: platform_default.inp, style: { width: 76 }, type: "number", value: P.tables, placeholder: "\u8868\u6570", onChange: (e) => setP("tables", Number(e.target.value) || 0) }),
          /* @__PURE__ */ jsxs7("select", { className: platform_default.inp, value: P.domain || "", onChange: (e) => setP("domain", e.target.value || null), children: [
            /* @__PURE__ */ jsx7("option", { value: "", children: "\u57DF\u2026" }),
            DOMAINS.map((d) => /* @__PURE__ */ jsx7("option", { value: d, children: d }, d))
          ] }),
          /* @__PURE__ */ jsx7("input", { className: platform_default.inp, style: { width: 60 }, type: "number", value: P.shards, min: 1, title: "\u5206\u7247", onChange: (e) => setP("shards", Number(e.target.value) || 1) }),
          /* @__PURE__ */ jsx7("input", { className: platform_default.inp, style: { width: 130 }, type: "date", value: P.deadline || "", onChange: (e) => setP("deadline", e.target.value || null) }),
          Object.keys(SCENARIOS).map((s) => /* @__PURE__ */ jsx7("button", { className: platform_default.qbtn, onClick: () => applyScenario(s), children: s }, s)),
          /* @__PURE__ */ jsx7("button", { className: platform_default.undoBtn, onClick: undo, title: "\u64A4\u9500\u6700\u8FD1\u64CD\u4F5C", children: "\u21A9 \u64A4\u9500" }),
          /* @__PURE__ */ jsx7("button", { className: platform_default.qbtn, onClick: reset, children: "\u6E05\u7A7A" }),
          /* @__PURE__ */ jsx7("span", { className: platform_default.confBadge, style: { background: st.status === "published" ? "#10b981" : "#94a3b8" }, title: st.status === "published" ? `\u53D1\u5E03\u4E8E ${st.pub?.at?.slice(0, 19).replace("T", " ")} \uFF5C \u751F\u4EA7\u8DD1\u6B64\u7248` : "\u7F16\u8F91\u4E2D\u2014\u2014\u53D1\u5E03\u540E\u751F\u4EA7\u6307\u9488\u9501\u5B9A", children: st.status === "published" ? `\u5DF2\u53D1\u5E03 v${st.pub?.version}` : "\u8349\u7A3F" }),
          /* @__PURE__ */ jsx7("button", { className: platform_default.qbtn, style: { fontWeight: 700 }, onClick: () => setCpOpen((v2) => !v2), children: cpOpen ? "\u2715 AI\u5171\u521B" : "\u{1F91D} AI\u5171\u521B" })
        ] }),
        /* @__PURE__ */ jsxs7("div", { className: platform_default.dim, style: { marginTop: 4 }, children: [
          picked ? `\u5DF2\u62FE\u53D6 ${picked.kind === "station" ? "\u5DE5\u5E8F" : SLOT_LABEL[picked.kind]}\u300C${picked.id}\u300D\u2014\u2014${picked.kind === "station" ? "\u70B9\u51FB\u753B\u5E03\u7A7A\u767D\u6216\u76F4\u63A5\u5355\u51FB\u5DE6\u5361\u5EFA\u7AD9" : "\u70B9\u51FB\u53D1\u4EAE\u7684\u69FD\u4F4D\u653E\u7F6E\uFF08Esc \u53D6\u6D88\uFF09"}` : "\u5355\u51FB\u5DE5\u5E8F\u5361\u5373\u5EFA\u7AD9\uFF1B\u8D44\u6E90\u5361\u5355\u51FB\u8FDB\u5165\u6302\u8F7D\u6A21\u5F0F\u6216\u76F4\u63A5\u62D6\u5230\u7AD9\u70B9",
          " \uFF5C K19 \u4F30\u7A97 ",
          est.total_h,
          "h"
        ] })
      ] }),
      pickedKind ? /* @__PURE__ */ jsxs7("div", { className: platform_default.attachBanner, children: [
        "\u{1F9F2} \u6302\u8F7D\u6A21\u5F0F\uFF1A",
        /* @__PURE__ */ jsxs7("b", { children: [
          SLOT_LABEL[pickedKind],
          "\u300C",
          picked?.id,
          "\u300D"
        ] }),
        " \u2014\u2014 \u70B9\u51FB\u4EFB\u610F\u7AD9\u70B9\u7684\u300C",
        SLOT_LABEL[pickedKind],
        "\u300D\u69FD\u4F4D\u653E\u7F6E \uFF5C \u5DF2\u9009\u69FD\u4F4D\u9AD8\u4EAE\u547C\u5438\u4E2D \uFF5C ",
        /* @__PURE__ */ jsx7("button", { className: platform_default.xbtn, onClick: () => setPicked(null), children: "\u53D6\u6D88(Esc)" })
      ] }) : null,
      /* @__PURE__ */ jsx7(
        "div",
        {
          ref: canvasRef,
          className: `${platform_default.card} ${platform_default.canvas} ${platform_default.scroll}`,
          onDragOver: (e) => canvasDragOver(e),
          onDrop: (e) => dropOnCanvas(e),
          onClick: (e) => {
            if (e.target === e.currentTarget) setPicked(null);
          },
          children: st.stations.length === 0 ? /* @__PURE__ */ jsx7("div", { className: platform_default.canvasEmpty, children: "\u753B\u5E03\u4E3A\u7A7A \u2014\u2014 \u5355\u51FB\u5DE6\u4FA7\u4EFB\u4E00\u5DE5\u5E8F\u5361\u7ACB\u5373\u5EFA\u7AD9\uFF08\u6216\u62D6\u5165\u6B64\u5904\uFF09" }) : st.stations.map((sid, i) => {
            const w = WORKFLOWS.find((x) => x.id === sid);
            const b = st.bind[sid];
            const cf = confOf(st, sid);
            return /* @__PURE__ */ jsxs7(
              "div",
              {
                className: platform_default.stCard,
                "data-idx": i + 1,
                onDragOver: (e) => {
                  e.preventDefault();
                  setHover(sid);
                },
                onDragLeave: () => setHover(null),
                onDrop: (e) => dropOnStation(e, sid),
                children: [
                  /* @__PURE__ */ jsxs7("div", { className: platform_default.stHead, style: { cursor: "pointer" }, onClick: () => setSelSid(sid), title: "\u70B9\u51FB\u8BBE\u4E3AAI\u5171\u521B\u4E0A\u4E0B\u6587\uFF08\u901A\u9053\u2461\uFF09", children: [
                    /* @__PURE__ */ jsxs7("b", { style: { color: "#047857" }, children: [
                      sid,
                      " ",
                      w.name
                    ] }),
                    /* @__PURE__ */ jsx7("span", { className: platform_default.confBadge, style: { background: confColor(cf.c) }, children: cf.label }),
                    /* @__PURE__ */ jsx7("button", { className: platform_default.xbtn, title: "\u8FD8\u539F\u9ED8\u8BA4\u4E94\u4EF6\u5957", onClick: () => restoreStation(sid), children: "\u27F2" }),
                    /* @__PURE__ */ jsx7("button", { className: platform_default.xbtn, title: "\u5220\u9664\u7AD9\u70B9", onClick: () => delStation(sid), children: "\u2715" })
                  ] }),
                  /* @__PURE__ */ jsx7("div", { className: platform_default.slotRow, children: ["seat", "skill", "know", "tool"].map((kind) => {
                    const list = chips(sid, kind);
                    const ready = pickedKind === kind;
                    return /* @__PURE__ */ jsxs7(
                      "div",
                      {
                        className: `${platform_default.slot} ${hover === sid + kind ? platform_default.slotHot : ""} ${ready ? platform_default.slotReady : ""}`,
                        onClick: () => {
                          if (picked && picked.kind === kind) {
                            bind(sid, kind, picked.id);
                            setPicked(null);
                          }
                        },
                        children: [
                          /* @__PURE__ */ jsxs7("div", { className: platform_default.dim, style: { fontSize: 9.5, width: "100%" }, children: [
                            SLOT_LABEL[kind],
                            list.length ? "" : " \uFF0B \u62D6\u5165/\u70B9\u9009"
                          ] }),
                          list.map((chip) => /* @__PURE__ */ jsxs7("span", { className: platform_default.chipB, children: [
                            /* @__PURE__ */ jsx7("span", { onClick: (e) => e.stopPropagation(), children: chip.t }),
                            /* @__PURE__ */ jsx7("button", { className: platform_default.xbtn, style: { padding: "0 2px" }, onClick: (e) => {
                              e.stopPropagation();
                              unbind(sid, kind, chip.id);
                            }, children: "\u2715" })
                          ] }, chip.id))
                        ]
                      },
                      kind
                    );
                  }) }),
                  /* @__PURE__ */ jsxs7("div", { className: platform_default.dim, style: { fontSize: 10 }, children: [
                    "\u89C4\u5219\u951A: ",
                    b.rules.slice(0, 3).join(";") || "\u2014",
                    " \uFF5C \u6863: ",
                    b.tier || "\u2014"
                  ] })
                ]
              },
              sid
            );
          })
        }
      )
    ] }),
    /* @__PURE__ */ jsxs7("div", { className: `${platform_default.scroll}`, style: { overflowY: "auto", display: "flex", flexDirection: "column", gap: 10 }, children: [
      /* @__PURE__ */ jsxs7("div", { className: platform_default.card, style: { padding: 10 }, children: [
        /* @__PURE__ */ jsxs7("div", { className: platform_default.cardTitle, style: { marginBottom: 6 }, children: [
          "\u9A8C\u8BC1 ",
          /* @__PURE__ */ jsxs7("span", { style: { color: v.percent === 100 ? "#059669" : "#d97706" }, children: [
            v.percent,
            "%\uFF08",
            v.passed,
            "/8\uFF09"
          ] })
        ] }),
        v.gates.map((g2) => /* @__PURE__ */ jsxs7("div", { style: { fontSize: 10.5, padding: "3px 0", borderBottom: "1px dashed #e2e8f0" }, children: [
          g2.pass ? "\u2705" : "\u274C",
          " ",
          /* @__PURE__ */ jsx7("b", { children: g2.id }),
          " ",
          /* @__PURE__ */ jsx7("span", { className: platform_default.dim, children: g2.detail })
        ] }, g2.id))
      ] }),
      /* @__PURE__ */ jsxs7("div", { className: platform_default.card, style: { padding: 10 }, children: [
        /* @__PURE__ */ jsxs7("div", { style: { display: "flex", gap: 6, flexWrap: "wrap" }, children: [
          /* @__PURE__ */ jsx7("button", { className: platform_default.qbtn, onClick: () => setSim(simulate(st)), children: "\u25B6 \u6C99\u76D8" }),
          /* @__PURE__ */ jsx7("button", { className: platform_default.qbtn, onClick: () => {
            const m = buildManifest(st);
            setMf(m.md);
          }, children: "\u{1F4C4} \u6D3E\u53D1\u5355" }),
          /* @__PURE__ */ jsx7(
            "button",
            {
              className: platform_default.qbtn,
              disabled: v.percent < 100,
              style: { opacity: v.percent < 100 ? 0.4 : 1 },
              onClick: () => setPubOut(buildPublishCmds(st).join("\n\n")),
              children: "\u{1F9C0} \u751F\u6210\u53D1\u5E03\u547D\u4EE4"
            }
          )
        ] }),
        sim ? /* @__PURE__ */ jsxs7("div", { style: { marginTop: 8, fontSize: 11 }, children: [
          /* @__PURE__ */ jsxs7("div", { className: platform_default.dim, children: [
            "\u4F30\u7A97 ",
            sim.window.total_h,
            "h \uFF5C K19\u5B9E\u6D4B\u5E26 ",
            sim.baseline.low_h,
            "~",
            sim.baseline.high_h,
            "h"
          ] }),
          sim.problems.map((p) => /* @__PURE__ */ jsxs7("div", { children: [
            p.level === "red" ? "\u{1F534}" : "\u{1F7E1}",
            " ",
            p.id,
            " ",
            p.title
          ] }, p.id)),
          !sim.problems.length && /* @__PURE__ */ jsx7("div", { style: { color: "#059669" }, children: "\u2705 \u65E0\u9884\u6D4B\u95EE\u9898" })
        ] }) : null
      ] }),
      mf ? /* @__PURE__ */ jsxs7("div", { className: platform_default.card, style: { padding: 10 }, children: [
        /* @__PURE__ */ jsx7("div", { className: platform_default.cardTitle, style: { marginBottom: 4 }, children: "\u6D3E\u53D1\u5355\u9884\u89C8" }),
        /* @__PURE__ */ jsx7("div", { style: { fontSize: 9.5, whiteSpace: "pre-wrap", color: "#64748b", maxHeight: 220, overflow: "auto" }, className: platform_default.scroll, children: mf })
      ] }) : null,
      pubOut ? /* @__PURE__ */ jsxs7("div", { className: platform_default.card, style: { padding: 10 }, children: [
        /* @__PURE__ */ jsxs7("div", { className: platform_default.cardTitle, style: { marginBottom: 4 }, children: [
          "multica \u547D\u4EE4\uFF08",
          pubOut.split("\n\n").length,
          "\u6761\uFF09"
        ] }),
        /* @__PURE__ */ jsx7("div", { style: { fontSize: 9, whiteSpace: "pre-wrap", color: "#64748b", maxHeight: 200, overflow: "auto" }, className: platform_default.scroll, children: pubOut })
      ] }) : null
    ] }),
    /* @__PURE__ */ jsx7(
      StudioCopilot,
      {
        st,
        ver,
        ws: workspaceId || "default",
        open: cpOpen,
        onClose: () => setCpOpen(false),
        commit: () => commit(),
        selSid,
        sim,
        onRunSim: () => setSim(simulate(st))
      }
    )
  ] });
}

// src/views/Experts.tsx
import { useEffect as useEffect5, useState as useState8 } from "react";
import { jsx as jsx8, jsxs as jsxs8 } from "react/jsx-runtime";
var STARTER_HINT = "\u804C\u8D23\u8FB9\u754C\uFF1A\u2026\n\u5148\u68C0\u67E5\uFF1A\u2026\n\u5141\u8BB8\u6539\uFF1A\u2026\n\u7ED3\u679C\u63D0\u4EA4\u65B9\u5F0F\uFF1A\u2026\n\u4F55\u65F6\u9700\u786E\u8BA4\uFF1A\u2026";
var blank2 = () => ({ id: "", name: "", desc: "", cat: "\u5206\u5DE5\u52A9\u7406", model: "Qwen3.6-35B-A3B", skills: [], knowledge: [], instructions: STARTER_HINT, starters: [], access: "\u4EC5\u81EA\u5DF1", concurrency: 6, custom: true });
function AssistantCenter({ workspaceId }) {
  const KEY = `dgp-agents-${workspaceId || "default"}`;
  const [customs, setCustoms] = useState8([]);
  const [overrides, setOverrides] = useState8({});
  const [cat, setCat] = useState8(ASSISTANT_CATS[1].id);
  const [edit, setEdit] = useState8(null);
  useEffect5(() => {
    try {
      const d = JSON.parse(localStorage.getItem(KEY) || "{}");
      setCustoms(d.customs || []);
      setOverrides(d.overrides || {});
    } catch {
    }
  }, [KEY]);
  const persist = (c2 = customs, o = overrides) => {
    setCustoms(c2);
    setOverrides(o);
    try {
      localStorage.setItem(KEY, JSON.stringify({ customs: c2, overrides: o }));
    } catch {
    }
  };
  const save = () => {
    if (!edit) return;
    if (!edit.name.trim()) {
      alert("\u540D\u79F0\u5FC5\u586B\uFF08\u5DE5\u4F5C\u533A\u5185\u552F\u4E00\uFF09");
      return;
    }
    if (edit.id) {
      const isCustom = customs.some((x) => x.id === edit.id);
      if (isCustom) persist(customs.map((x) => x.id === edit.id ? edit : x), overrides);
      else {
        const { id, custom, ...fields } = edit;
        persist(customs, { ...overrides, [id]: fields });
      }
    } else {
      persist([{ ...edit, id: "ag-" + Date.now().toString(36) }, ...customs], overrides);
    }
    setEdit(null);
  };
  const remove = (id) => persist(customs.filter((x) => x.id !== id), overrides);
  const resetOverride = (id) => {
    const o = { ...overrides };
    delete o[id];
    persist(customs, o);
  };
  const c = ASSISTANT_CATS.find((x) => x.id === cat) || ASSISTANT_CATS[1];
  const catName = (id) => ASSISTANT_CATS.find((x) => x.id === id)?.name || "";
  const seatInCat = (sid) => {
    const which = ASSISTANT_CATS.find((x) => x.seats.includes(sid));
    return which ? which.id : "";
  };
  const customAgents = customs.filter((a) => a.cat === c.name);
  const overrideAgents = c.seats.filter((sid) => overrides[sid]);
  const plainSeats = c.seats.filter((sid) => !overrides[sid]);
  const AgCard = ({ id, ag, ov }) => {
    const name = ag ? ag.name : SEAT_MAP[id]?.name || id;
    const desc = ag ? ag.desc : overrides[id]?.desc ?? SEAT_MAP[id]?.name;
    const model = ag ? ag.model : overrides[id]?.model ?? SEAT_MAP[id]?.model;
    const sk = ag ? ag.skills : overrides[id]?.skills ?? (SEAT_MAP[id]?.skills || []);
    const instr = ag ? ag.instructions : overrides[id]?.instructions;
    const acc = ag ? ag.access : overrides[id]?.access;
    const conc = ag ? ag.concurrency : overrides[id]?.concurrency;
    const starters = ag ? ag.starters : overrides[id]?.starters || [];
    return /* @__PURE__ */ jsxs8("div", { className: platform_default.seatCard, style: { paddingTop: 14 }, children: [
      /* @__PURE__ */ jsxs8("div", { className: platform_default.editBtn, children: [
        /* @__PURE__ */ jsx8("button", { className: platform_default.xbtn, title: "\u7F16\u8F91", onClick: () => setEdit(ag ? ag : { ...blank2(), id, name, cat: catName(seatInCat(id)) || "\u5206\u5DE5\u52A9\u7406", desc: "", model: SEAT_MAP[id]?.model || "Qwen3.6-35B-A3B", skills: [...SEAT_MAP[id]?.skills || []], knowledge: [], instructions: STARTER_HINT, starters: [], access: "\u4EC5\u81EA\u5DF1", concurrency: 6, custom: true }), children: "\u270E" }),
        ag ? /* @__PURE__ */ jsx8("button", { className: platform_default.xbtn, title: "\u5220\u9664", onClick: () => remove(ag.id), children: "\u{1F5D1}" }) : null,
        ov ? /* @__PURE__ */ jsx8("button", { className: platform_default.xbtn, title: "\u6062\u590D\u9ED8\u8BA4", onClick: () => resetOverride(id), children: "\u27F2" }) : null
      ] }),
      /* @__PURE__ */ jsxs8("h4", { children: [
        name,
        ag ? /* @__PURE__ */ jsx8("span", { className: platform_default.customBadge, children: "\u81EA\u5EFA" }) : null,
        ov ? /* @__PURE__ */ jsx8("span", { className: platform_default.overrideBadge, children: "\u5DF2\u6539" }) : null
      ] }),
      desc ? /* @__PURE__ */ jsx8("div", { className: platform_default.dim, style: { marginBottom: 5 }, children: desc }) : null,
      /* @__PURE__ */ jsxs8("div", { className: platform_default.kv, children: [
        /* @__PURE__ */ jsxs8("div", { children: [
          /* @__PURE__ */ jsx8("b", { children: "\u6A21\u578B" }),
          "\uFF1A",
          model,
          " \uFF5C ",
          /* @__PURE__ */ jsx8("b", { children: "\u5E76\u53D1" }),
          "\uFF1A",
          conc ?? "\u9ED8\u8BA46",
          " \uFF5C ",
          /* @__PURE__ */ jsx8("b", { children: "Access" }),
          "\uFF1A",
          acc || "\u4EC5\u81EA\u5DF1"
        ] }),
        /* @__PURE__ */ jsxs8("div", { children: [
          /* @__PURE__ */ jsx8("b", { children: "\u6280\u80FD\u88C5\u5907" }),
          "\uFF1A",
          sk.length ? sk.map((x) => SKILL_MAP[x]?.name || x).join("\u3001") : "\uFF08\u7EAA\u5F8B\u5185\u5316\u4E8E\u6307\u4EE4\uFF09"
        ] }),
        starters.length ? /* @__PURE__ */ jsxs8("div", { children: [
          /* @__PURE__ */ jsx8("b", { children: "\u5F00\u573A\u5EFA\u8BAE" }),
          "\uFF1A",
          starters.map((s) => s.label).join(" / ")
        ] }) : null
      ] }),
      instr ? /* @__PURE__ */ jsxs8("details", { style: { marginTop: 6 }, children: [
        /* @__PURE__ */ jsx8("summary", { className: platform_default.dim, style: { cursor: "pointer", fontSize: 11 }, children: "\u6307\u4EE4\uFF08\u6BCF\u6B21\u6267\u884C\u63D0\u4F9B\uFF09" }),
        /* @__PURE__ */ jsx8("div", { style: { whiteSpace: "pre-wrap", fontSize: 11, color: "#334155", background: "#f8fafc", borderRadius: 8, padding: 8, marginTop: 5 }, children: instr })
      ] }) : null
    ] });
  };
  return /* @__PURE__ */ jsxs8("div", { style: { display: "flex", flexDirection: "column", height: "100%", gap: 10 }, children: [
    /* @__PURE__ */ jsxs8("div", { className: platform_default.card, style: { display: "flex", alignItems: "center", gap: 10 }, children: [
      /* @__PURE__ */ jsx8("div", { className: platform_default.tabs, style: { margin: 0 }, children: ASSISTANT_CATS.map((x) => /* @__PURE__ */ jsxs8("button", { className: `${platform_default.tab} ${cat === x.id ? platform_default.tabActive : ""}`, onClick: () => setCat(x.id), children: [
        x.name,
        " \xB7 ",
        x.seats.length + customs.filter((a) => a.cat === x.name).length
      ] }, x.id)) }),
      /* @__PURE__ */ jsx8("span", { style: { flex: 1 } }),
      /* @__PURE__ */ jsx8("button", { className: `${platform_default.miniBtn} ${platform_default.miniPrimary}`, onClick: () => setEdit({ ...blank2(), cat: c.name }), children: "\uFF0B \u521B\u5EFA\u52A9\u7406" })
    ] }),
    /* @__PURE__ */ jsx8("div", { className: platform_default.scroll, style: { overflowY: "auto", flex: 1 }, children: c.id === "biz" && !customAgents.length && !overrideAgents.length ? /* @__PURE__ */ jsxs8("div", { className: platform_default.card, style: { textAlign: "center", padding: 32 }, children: [
      /* @__PURE__ */ jsx8("div", { style: { fontSize: 26, marginBottom: 6 }, children: "\u{1F5C4}\uFE0F" }),
      /* @__PURE__ */ jsx8("div", { style: { color: "#047857", fontWeight: 700 }, children: "\u4E1A\u52A1\u52A9\u7406 \xB7 \u6682\u65E0\u5E2D\u4F4D" }),
      /* @__PURE__ */ jsx8("div", { className: platform_default.dim, style: { marginTop: 4 }, children: "\u70B9\u53F3\u4E0A\u300C\uFF0B \u521B\u5EFA\u52A9\u7406\u300D\u5373\u53EF\u81EA\u7531\u521B\u5EFA\uFF08\u5BF9\u6807 Multica \u667A\u80FD\u4F53\u521B\u5EFA\uFF09" })
    ] }) : /* @__PURE__ */ jsxs8("div", { className: platform_default.grid, style: { gridTemplateColumns: "repeat(auto-fill, minmax(320px, 1fr))", marginBottom: 12 }, children: [
      customAgents.map((a) => /* @__PURE__ */ jsx8(AgCard, { ag: a }, a.id)),
      overrideAgents.map((id) => /* @__PURE__ */ jsx8(AgCard, { id, ov: true }, id)),
      plainSeats.map((id) => /* @__PURE__ */ jsx8(AgCard, { id }, id))
    ] }) }),
    edit ? /* @__PURE__ */ jsx8("div", { className: platform_default.modalMask, onClick: (e) => {
      if (e.target === e.currentTarget) setEdit(null);
    }, children: /* @__PURE__ */ jsxs8("div", { className: platform_default.modal, children: [
      /* @__PURE__ */ jsxs8("div", { className: platform_default.modalHead, children: [
        edit.id ? "\u7F16\u8F91\u52A9\u7406" : "\u521B\u5EFA\u52A9\u7406",
        /* @__PURE__ */ jsx8("button", { className: platform_default.xbtn, onClick: () => setEdit(null), children: "\u2715" })
      ] }),
      /* @__PURE__ */ jsxs8("div", { className: platform_default.modalBody, children: [
        /* @__PURE__ */ jsxs8("div", { className: platform_default.formRow, children: [
          /* @__PURE__ */ jsx8("div", { className: platform_default.formLabel, children: "\u540D\u79F0 *" }),
          /* @__PURE__ */ jsx8("input", { className: platform_default.formInp, value: edit.name, placeholder: "\u5DE5\u4F5C\u533A\u5185\u552F\u4E00", onChange: (e) => setEdit({ ...edit, name: e.target.value }) })
        ] }),
        /* @__PURE__ */ jsxs8("div", { className: platform_default.formRow, children: [
          /* @__PURE__ */ jsx8("div", { className: platform_default.formLabel, children: "\u63CF\u8FF0" }),
          /* @__PURE__ */ jsx8("input", { className: platform_default.formInp, value: edit.desc, placeholder: "\u7ED9\u56E2\u961F\u770B\u7684\u7B80\u4ECB\uFF08\u4E0D\u8FDB\u5165\u63D0\u793A\u8BCD\uFF09", onChange: (e) => setEdit({ ...edit, desc: e.target.value }) })
        ] }),
        /* @__PURE__ */ jsxs8("div", { className: platform_default.formRow, children: [
          /* @__PURE__ */ jsx8("div", { className: platform_default.formLabel, children: "\u5206\u7C7B" }),
          /* @__PURE__ */ jsx8("div", { className: platform_default.chipSel, children: ASSISTANT_CATS.map((x) => /* @__PURE__ */ jsx8("span", { className: `${platform_default.chipOpt} ${edit.cat === x.name ? platform_default.chipOptOn : ""}`, onClick: () => setEdit({ ...edit, cat: x.name }), children: x.name }, x.id)) })
        ] }),
        /* @__PURE__ */ jsxs8("div", { className: platform_default.formRow, children: [
          /* @__PURE__ */ jsx8("div", { className: platform_default.formLabel, children: "\u6A21\u578B" }),
          /* @__PURE__ */ jsx8("select", { className: platform_default.formSel, value: edit.model, onChange: (e) => setEdit({ ...edit, model: e.target.value }), children: MODELS.map((m) => /* @__PURE__ */ jsxs8("option", { value: m.id, children: [
            m.id,
            "\uFF08",
            m.tier,
            "\u6863\xB7",
            m.use,
            "\uFF09"
          ] }, m.id)) })
        ] }),
        /* @__PURE__ */ jsxs8("div", { className: platform_default.formRow, children: [
          /* @__PURE__ */ jsx8("div", { className: platform_default.formLabel, children: "Skill \u591A\u9009" }),
          /* @__PURE__ */ jsx8("div", { className: platform_default.chipSel, children: SKILLS.map((s) => /* @__PURE__ */ jsx8(
            "span",
            {
              className: `${platform_default.chipOpt} ${edit.skills.includes(s.id) ? platform_default.chipOptOn : ""}`,
              onClick: () => setEdit({ ...edit, skills: edit.skills.includes(s.id) ? edit.skills.filter((x) => x !== s.id) : [...edit.skills, s.id] }),
              children: s.name
            },
            s.id
          )) })
        ] }),
        /* @__PURE__ */ jsxs8("div", { className: platform_default.formRow, children: [
          /* @__PURE__ */ jsx8("div", { className: platform_default.formLabel, children: "\u7ED1\u5B9A\u77E5\u8BC6" }),
          /* @__PURE__ */ jsx8("div", { className: platform_default.chipSel, children: KNOWS.map((k2) => /* @__PURE__ */ jsxs8(
            "span",
            {
              className: `${platform_default.chipOpt} ${edit.knowledge.includes(k2.id) ? platform_default.chipOptOn : ""}`,
              onClick: () => setEdit({ ...edit, knowledge: edit.knowledge.includes(k2.id) ? edit.knowledge.filter((x) => x !== k2.id) : [...edit.knowledge, k2.id] }),
              children: [
                k2.id,
                " ",
                k2.name
              ]
            },
            k2.id
          )) })
        ] }),
        /* @__PURE__ */ jsxs8("div", { className: platform_default.formRow, children: [
          /* @__PURE__ */ jsx8("div", { className: platform_default.formLabel, children: "\u6307\u4EE4" }),
          /* @__PURE__ */ jsx8("textarea", { className: platform_default.formTa, value: edit.instructions, placeholder: STARTER_HINT, onChange: (e) => setEdit({ ...edit, instructions: e.target.value }) })
        ] }),
        /* @__PURE__ */ jsxs8("div", { className: platform_default.formRow, children: [
          /* @__PURE__ */ jsx8("div", { className: platform_default.formLabel, children: "\u5F00\u573A\u5EFA\u8BAE" }),
          /* @__PURE__ */ jsxs8("div", { style: { display: "flex", flexDirection: "column", gap: 5 }, children: [
            [0, 1, 2].map((i) => /* @__PURE__ */ jsxs8("div", { style: { display: "flex", gap: 5 }, children: [
              /* @__PURE__ */ jsx8(
                "input",
                {
                  className: platform_default.formInp,
                  style: { width: 120 },
                  placeholder: `\u6807\u7B7E${i + 1}`,
                  value: edit.starters[i]?.label || "",
                  onChange: (e) => {
                    const s = [...edit.starters];
                    s[i] = { label: e.target.value, prompt: s[i]?.prompt || "" };
                    setEdit({ ...edit, starters: s.filter((x) => x && x.label !== void 0) });
                  }
                }
              ),
              /* @__PURE__ */ jsx8(
                "input",
                {
                  className: platform_default.formInp,
                  placeholder: "\u586B\u5165\u8F93\u5165\u6846\u7684\u63D0\u793A\u8BCD",
                  value: edit.starters[i]?.prompt || "",
                  onChange: (e) => {
                    const s = [...edit.starters];
                    s[i] = { label: s[i]?.label || "", prompt: e.target.value };
                    setEdit({ ...edit, starters: s.filter((x) => x && x.label !== void 0) });
                  }
                }
              )
            ] }, i)),
            /* @__PURE__ */ jsx8("div", { className: platform_default.dim, style: { fontSize: 10 }, children: "\u22643 \u6761\uFF1B\u9009\u4E2D\u4EC5\u586B\u5165\u8F93\u5165\u6846\u4E0D\u81EA\u52A8\u6267\u884C\uFF08Multica \u540C\u6B3E\u8BED\u4E49\uFF09" })
          ] })
        ] }),
        /* @__PURE__ */ jsxs8("div", { className: platform_default.formRow, children: [
          /* @__PURE__ */ jsx8("div", { className: platform_default.formLabel, children: "Access" }),
          /* @__PURE__ */ jsx8("div", { className: platform_default.chipSel, children: ["\u4EC5\u81EA\u5DF1", "\u6574\u4E2A\u5DE5\u4F5C\u533A", "\u6307\u5B9A\u6210\u5458"].map((a) => /* @__PURE__ */ jsx8("span", { className: `${platform_default.chipOpt} ${edit.access === a ? platform_default.chipOptOn : ""}`, onClick: () => setEdit({ ...edit, access: a }), children: a }, a)) })
        ] }),
        /* @__PURE__ */ jsxs8("div", { className: platform_default.formRow, children: [
          /* @__PURE__ */ jsx8("div", { className: platform_default.formLabel, children: "\u5E76\u53D1\u4E0A\u9650" }),
          /* @__PURE__ */ jsx8("input", { className: platform_default.formInp, style: { width: 110 }, type: "number", min: 1, value: edit.concurrency, onChange: (e) => setEdit({ ...edit, concurrency: Number(e.target.value) || 6 }) })
        ] })
      ] }),
      /* @__PURE__ */ jsxs8("div", { className: platform_default.modalFoot, children: [
        /* @__PURE__ */ jsx8("button", { className: `${platform_default.miniBtn} ${platform_default.miniGhost}`, onClick: () => setEdit(null), children: "\u53D6\u6D88" }),
        /* @__PURE__ */ jsx8("button", { className: `${platform_default.miniBtn} ${platform_default.miniPrimary}`, onClick: save, children: "\u4FDD\u5B58" })
      ] })
    ] }) }) : null
  ] });
}

// src/panels/console.tsx
import { jsx as jsx9, jsxs as jsxs9 } from "react/jsx-runtime";
var NAV = [
  { id: "dash", icon: "\u{1F4CA}", label: "\u9A7E\u9A76\u8231", sub: "\u4F53\u7CFB\u5065\u5EB7\xB7\u4E09\u8272\u5206\u6D41" },
  { id: "orchest", icon: "\u{1F39B}", label: "\u4EFB\u52A1\u4E2D\u5FC3", sub: "\u62D6\u62FD\u7F16\u6392\xB7\u5B9E\u65F6\u9A8C\u8BC1" },
  { id: "experts", icon: "\u{1F465}", label: "\u52A9\u7406\u4E2D\u5FC3", sub: `\u4E1A\u52A1\xB7\u7BA1\u7406\xB7\u5206\u5DE5` },
  { id: "capability", icon: "\u{1F9F0}", label: "\u80FD\u529B\u4E2D\u5FC3", sub: "\u80FD\u529B\xB7\u77E5\u8BC6\xB7\u4EFB\u52A1\xB7\u6A21\u578B" }
];
function ConsolePanel(_props) {
  const [view, setView] = useState9("dash");
  return /* @__PURE__ */ jsxs9("div", { className: platform_default.app, style: { height: "100vh" }, children: [
    /* @__PURE__ */ jsxs9("div", { className: platform_default.topbar, children: [
      /* @__PURE__ */ jsx9("span", { className: platform_default.brand, children: "\u25C6 \u6570\u636E\u5DE5\u4F5C\u53F0" }),
      /* @__PURE__ */ jsx9("span", { className: platform_default.topdim, children: "\u777F\u6CBBOPT\u63A8\u7406\u7248\u8BBE\u8BA1 \xD7 \u81EA\u5BB6\u4F53\u7CFB\u6D3B\u6837\u672C" }),
      /* @__PURE__ */ jsxs9("div", { className: platform_default.topRight, children: [
        /* @__PURE__ */ jsxs9("span", { className: platform_default.pill, children: [
          REG_SUM.seats,
          "\u5E2D \xB7 ",
          REG_SUM.skills,
          "\u6280\u80FD \xB7 ",
          REG_SUM.knows,
          "\u77E5\u8BC6\u5E93 \xB7 ",
          REG_SUM.rules,
          "\u89C4\u5219 \xB7 ",
          REG_SUM.stations,
          "\u5DE5\u5E8F"
        ] }),
        /* @__PURE__ */ jsx9("span", { className: platform_default.pill, children: "\u89C4\u5219\u951A K16@commit \xB7 \u65AD\u8A00\u951A K18@A0" })
      ] })
    ] }),
    /* @__PURE__ */ jsxs9("div", { className: platform_default.mainBody, children: [
      /* @__PURE__ */ jsxs9("nav", { className: platform_default.nav, children: [
        /* @__PURE__ */ jsx9("div", { className: platform_default.navSub, children: "\u5E73\u53F0\u6A21\u5757" }),
        NAV.map((n) => /* @__PURE__ */ jsxs9("button", { className: `${platform_default.navItem} ${view === n.id ? platform_default.navItemActive : ""}`, onClick: () => setView(n.id), children: [
          /* @__PURE__ */ jsx9("span", { className: platform_default.navIcon, children: n.icon }),
          /* @__PURE__ */ jsxs9("span", { children: [
            /* @__PURE__ */ jsx9("div", { children: n.label }),
            /* @__PURE__ */ jsx9("div", { className: platform_default.dim, style: { fontSize: 10 }, children: n.sub })
          ] })
        ] }, n.id)),
        /* @__PURE__ */ jsx9("div", { className: platform_default.navSub, style: { marginTop: "auto" }, children: "\u8BBE\u8BA1\u5F8B" }),
        /* @__PURE__ */ jsxs9("div", { className: platform_default.dim, style: { fontSize: 10, padding: "0 10px 6px" }, children: [
          "\u8D44\u6E90\u7981\u6B62\u5E73\u94FA\xB7\u4E24\u7EA7\u5BFB\u5740",
          /* @__PURE__ */ jsx9("br", {}),
          "\u4EBA\u53EA\u770B\u4E09\u7C7B\u5361\xB7\u4E09\u8272\u5206\u6D41",
          /* @__PURE__ */ jsx9("br", {}),
          "\u4EA4\u4ED8\u5FC5\u7ECF\u4EBA\u786E\u8BA4\u62C5\u8D23",
          /* @__PURE__ */ jsx9("br", {}),
          "trace_id \u7B2C\u4E00\u5929\u5C31\u6709"
        ] })
      ] }),
      /* @__PURE__ */ jsxs9("main", { className: `${platform_default.main} ${platform_default.scroll}`, children: [
        view === "dash" ? /* @__PURE__ */ jsx9(Dashboard, { workspaceId: _props.workspaceId }) : null,
        view === "orchest" ? /* @__PURE__ */ jsx9(Studio, { workspaceId: _props.workspaceId }) : null,
        view === "experts" ? /* @__PURE__ */ jsx9(AssistantCenter, { workspaceId: _props.workspaceId }) : null,
        view === "capability" ? /* @__PURE__ */ jsx9(CapabilityCenter, { workspaceId: _props.workspaceId }) : null
      ] })
    ] })
  ] });
}
export {
  ConsolePanel as default
};
