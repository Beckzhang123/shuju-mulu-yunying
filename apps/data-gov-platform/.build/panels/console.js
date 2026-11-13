// src/panels/console.tsx
import { useState as useState8 } from "react";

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
  cpCfg: "platform_cpCfg",
  cpCtx: "platform_cpCtx",
  cpInputRow: "platform_cpInputRow",
  cpCardBox: "platform_cpCardBox",
  cpLedger: "platform_cpLedger",
  cpBadge: "platform_cpBadge",
  cpModeBtn: "platform_cpModeBtn",
  cpModeOn: "platform_cpModeOn",
  cpCard: "platform_cpCard",
  cpMsgs: "platform_cpMsgs",
  cpUser: "platform_cpUser",
  cpAI: "platform_cpAI",
  cpSys: "platform_cpSys",
  cpRun: "platform_cpRun",
  cpDiff: "platform_cpDiff",
  cpChip: "platform_cpChip",
  cpInp: "platform_cpInp",
  cpSend: "platform_cpSend",
  feBox: "platform_feBox",
  feRow: "platform_feRow",
  feLabel: "platform_feLabel",
  feInp: "platform_feInp",
  feSel: "platform_feSel",
  fePal: "platform_fePal",
  fcWrap: "platform_fcWrap",
  fcBar: "platform_fcBar",
  fcSvg: "platform_fcSvg",
  fcInp: "platform_fcInp",
  chatCol: "platform_chatCol",
  fdLibItem: "platform_fdLibItem",
  fdMenu: "platform_fdMenu",
  fdMenuItem: "platform_fdMenuItem",
  fdColor: "platform_fdColor"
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
var REDLINES = [
  { id: 1, name: "\u96F6\u5199\u5E93", desc: "\u4E00\u5207\u7ED3\u8BBA\u7559\u8BC1\u636E\u53EF\u590D\u67E5\uFF0C\u4E0D\u76F4\u5199\u5E73\u53F0" },
  { id: 2, name: "\u95F8\u95E8\u5F02\u6E90", desc: "R-U30/R-U45\uFF1A\u5E72\u6D3B\u7684\u4E0D\u81EA\u9A8C\uFF0C\u53CC\u7B7E\u4E24\u5E2D\u4E0D\u540C\u6A21\u578B" },
  { id: 3, name: "T5\u7EC8\u5BA1\u4EBA\u5DE5", desc: "\u65B0\u5EFA\u5BF9\u8C61\u7EC8\u5BA1\u6C38\u8FDC\u4EBA\u5DE5\uFF0C\u4EBA\u5DE5\u7387\u22641\u2030" },
  { id: 4, name: "\u65AD\u8A00\u4E0D\u7A7A\u8F6C", desc: "\u65AD\u8A00\u5728\u5E93\u2260\u88AB\u6267\u884C\uFF0C\u51FA\u4EF6\u5FC5\u9010\u6761\u62A5\u5DF2\u8C03/\u672A\u8C03" },
  { id: 5, name: "\u62CD\u677F\u843D\u89C4\u5219", desc: "R-D2\uFF1A\u62CD\u677F\u4E0D\u843D\u89C4\u5219\u7B49\u4E8E\u767D\u62CD" }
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
var KNOW_CONTENT = {
  K01: { updated: "2026-11-12", source: "04_\u77E5\u8BC6/\u767E\u4E3D\u76EE\u5F55\u951A\u70B9.txt\uFF08614\u6743\u5A01\u6E90\uFF09", points: ["\u5B9E\u6D4B\u53E3\u5F84 L1\xD79 \uFF5C L2\xD751 \uFF5C L2-1\xD750 \uFF5C L3\xD7453", "README \u5DF2\u6CE8\u8BB0\u4E0E\u65E7\u6587\u6863 59/614 \u53E3\u5F84\u5DEE\u5F02\uFF0C\u5F85\u4E0A\u6E38\u88C1\u5B9A", "\u4F5C\u7528\uFF1A\u5168\u5224\u5B9A\u9762\u5BF9\u9F50\u57FA\u51C6\uFF08S3/S4 \u951A\u70B9\uFF09"] },
  K02: { updated: "2026-11-12", source: "\u534E\u4E3A\u5C01\u88C5\u7248 p32-p47 + 3A p8-p55", points: ["BI=\u4E1A\u52A1\u8981\u7D20/\u4E1A\u52A1\u9879\u7684\u6743\u5A01\u53E3\u5F84\u51FA\u5904\uFF08\u7269\u7406\u8868\u2192BI\u5F52\u7EB3\u8DEF\u5F84\uFF09", "p45\uFF1ABI \u662F L3 \u627F\u8F7D\u7684\u4E1A\u52A1\u4FE1\u606F\u5355\u5143", "p97\uFF1A\u89C1\u8868\u753B\u50CF\u89C4\u5219\u603B\u7ED3\u5F15\u7528"] },
  K03: { updated: "2026-11-03", source: "\u8868\u753B\u50CFv2\u7EC8\u7248_20261103.xlsx\uFF08591\u8868\uFF09", points: ["591 \u8868 \xD7 10 \u5217\u5DF2\u8D28\u68C0 PASS", "\u4E1A\u52A1\u8868 412 \uFF5C \u975E\u4E1A\u52A1\u8868 179", "\u96F6\u552E\u8BD5\u70B9 7 \u8868\u9010\u884C\u5BF9\u8D26\u7528\u57FA\u51C6"] },
  K04: { updated: "2026-11-03", source: "\u4E1A\u52A1\u6570\u636E\u76EE\u5F55_\u6DF7\u540820261103.xlsx", points: ["46,443 \u5B58\u6863\u884C + 932 \u589E\u5F3A\u884C = 47,375 \u884C \xD7 27 \u5217", "L1-L5 \u5C42\u7EA7 + \u6302\u8F7D\u5173\u7CFB\u5168\u91CF", "\u73AF\u82828 L0 \u663E\u5F0F\u767B\u8BB0\u76F4\u67E5\u6E90\uFF08\u6302\u8F7D\u4E94\u7EA7\u7EA7\u8054 99 \u5206\u6863\uFF09"] },
  K05: { updated: "2026-11-12", source: "04_\u77E5\u8BC6/\u8BCD\u6839\u8BCD\u5178/\uFF088\u57DFCSV\uFF09", points: ["8 \u4E2A L1 \u57DF 776 \u6761\u8BCD\u6839\uFF1A\u8D22\u52A1169/\u96F6\u552E154/\u751F\u4EA7143/\u4EBA\u8D4495/\u9884\u7B9792/\u4FE1\u79D162/\u5546\u91C752/\u54C1\u724C9", "\u6E90=\u5728\u6302\u5FEB\u7167 59,630 \u884C\uFF1B\u9891\u7387\u22653 \u4E14 60% \u4E2D\u6587\u540D\u4E00\u81F4", "\u6E90\u5FEB\u7167\u66F4\u65B0\u5373\u5E42\u7B49\u91CD\u5EFA\uFF08SOP\uFF1Ametadata-completion \xA75.5\uFF09"] },
  K06: { updated: "2026-11-03", source: "\u9700\u8981\u6302\u8F7D\u8868_\u5143\u6570\u636E\u8865\u5168_20261103.xlsx", points: ["56,654 \u884C \xD7 10 \u5217\uFF08\u8865\u5168\u540E\u5168\u91CF\uFF09", "\u8865\u5168\u660E\u7EC6 1,883\xD77 \uFF5C \u6570\u636E\u5E93 L1L2 \u5EFA\u8BAE 64\xD77", "\u65B0\u57DF\u8865\u5168\u7684\u5BF9\u8D26\u57FA\u51C6 + business_system_name \u4FE1\u53F7"] },
  K14: { updated: "2026-11-07", source: "05_\u6280\u80FD\u5E95\u7A3F/qc \u89C4\u5219\u5305/\uFF08\u89C4\u5219\u7248\u672C K16@acf8399\uFF09", points: ["\u4E09\u5C42\u7ED3\u6784\uFF1AA \u673A\u68B0\u9762\u81EA\u8BC1 / B \u8BED\u4E49\u62BD\u68C0 / C \u5168\u5C40\u4E00\u81F4", "\u81EA\u8BC1\u4EF6\u4E94\u5217\u5951\u7EA6\uFF1A\u7F16\u53F7/\u65AD\u8A00/\u671F\u671B/\u7ED3\u8BBA/\u5B9E\u6D4B", "\u62BD\u68C0\u7387\u4E0B\u9650 25% \u4EFB\u4F55\u6863\u4E0D\u964D\u7A7F \uFF5C \u4E09\u5305\u5206\u754C qc-meta S0-S2 / qc-model S3-S6 / qc-template S7-S9", "R-N1/N2/N3 = \u56FA\u5B9A FAIL \u9879\uFF08\u5404\u9644\u9996\u4F8B fixture\uFF09"] },
  K16: { updated: "2026-11-11", source: "05_\u6280\u80FD\u5E95\u7A3F/\u547D\u540D\u6CBB\u7406\u89C4\u5219.md\uFF081,247\u884C/178KB\uFF09", points: ["\u516D\u65CF 158 \u6761\u5B9A\u4E49\u6BB5\uFF1AR-N36 \uFF5C R-A63 \uFF5C SP7 \uFF5C R-D2 \uFF5C R-O4 \uFF5C R-U46", "\u7248\u672C\u951A=K16@commit\uFF08\u6D3E\u53D1\u5355\u5FC5\u5F15\uFF09", "\u56DB\u5C42\u843D\u76D8\uFF1A\u6B63\u672C+\u53F0\u8D26+\u6280\u80FD\u5FC5\u8BFB\u8282+\u4E91\u7AEF\uFF08hash \u9010\u5B57\u8282\u76F8\u7B49\uFF09", "R-U22 \u5DF2\u4E09\u5C42\u5206\u79BB\u7626\u8EAB\uFF08\u539F\u5219/\u5224\u5B9A\u51FD\u6570/\u5224\u4F8B\uFF09"] },
  K18: { updated: "2026-11-10", source: "05_\u6280\u80FD\u5E95\u7A3F/\u65AD\u8A00\u5E93/README.md\uFF08\u7248\u672CA0\uFF09", points: ["AS-01~AS-23 \u5168\u4F53\u7CFB\u552F\u4E00\u673A\u68B0\u9762\u65AD\u8A00\u6B63\u672C", "S8 \u81EA\u8BC1\u4EF6\u4E0E S9 \u7EC8\u68C0\u540C\u5E93\u540C\u7248\u672C\uFF08\u706D MUL-129 \u53E3\u5F84\u5DEE\uFF09", "\u9632\u76D7\u95E8\u4E24\u6761\uFF1A\u65E0\u53CD\u4F8B\u4E0D\u5165\u5E93\uFF08\u53CC\u8F6C\u9A8C\u8BC1\uFF09\uFF5C \u65AD\u8A00\u5728\u5E93\u2260\u88AB\u6267\u884C\uFF08\u987B\u9010\u6761\u62A5\u5DF2\u8C03/\u672A\u8C03\uFF09"] },
  K19: { updated: "2026-11-10", source: "04_\u77E5\u8BC6/\u541E\u5410\u57FA\u7EBF\u8868_V1.md", points: ["\u516C\u5F0F\uFF1A\u5FAA\u73AF\u8F6E\u6B21\u22482+\u8DE8\u5E93\u6570/6\uFF08\u540C\u57DF\u805A\u7C07\xD70.6\uFF09", "\u6700\u5C0F\u7A97\u53E3\u2248\u8868\u6570\xD74min\xD7\u8F6E\u6B21^0.5/\u5E76\u884C\u5E2D+2h \u8D28\u68C0\u5C3E", "\u786C\u7EA6\u675F\uFF1A>200\u8868\u5206\u7247\u22653 \uFF5C >2\u6279\u5E76\u884C qc\u6C60\u22652", "\u56DB\u5B9E\u6D4B\u70B9 D1-D4\uFF0876\u886813h\u2192224\u886811h\uFF09"] },
  "domain-pack": { updated: "2026-11-12", source: "04_\u77E5\u8BC6/\u57DF\u4E0A\u4E0B\u6587\u5305/\uFF085\u57DFJSON+\u7D22\u5F15\uFF09", points: ["5 \u57DF JSON\uFF08\u96F6\u552E/\u8D22\u52A1/\u4FE1\u79D1/\u751F\u4EA7/\u5546\u91C7\uFF09\uFF0C11 \u952E\uFF1A\u951A\u70B9/\u5728\u6302\u7D22\u5F15/\u8BED\u5883\u8BCD\u8868/\u57DF\u7EA7\u6863/\u7F3A\u53E3", "L4 \u7D22\u5F15 5 CSV \u5171 2,654 \u884C", "\u7248\u672C\u53F7=\u5185\u5BB9\u786E\u5B9A\u6027\u8BA1\u7B97\uFF08\u91CD\u5EFA\u5E42\u7B49\uFF09\uFF5C S0 \u6D3E\u53D1/\u540C\u57DF\u5171\u4EAB"] },
  "evals-golden": { updated: "2026-11-11", source: "04_\u77E5\u8BC6/evals/\u9EC4\u91D1\u96C6/", points: ["35 \u6761\u7528\u4F8B\uFF08\u5EFA\u96C630+\u6EDA\u52A8\u6269\u5145\uFF1A\u5FEB12/\u4E2D12/\u61626\uFF09", "FAIL \u53CD\u4F8B 9 \u6761 \uFF5C 2 \u4EFD\u6A21\u578B\u5207\u6362\u56DE\u5F52\u62A5\u544A\uFF08deepseek/qwen\uFF09", "\u89E6\u53D1\u5668=git \u76D1\u542C\u6280\u80FD/\u6307\u4EE4\u53D8\u66F4\u81EA\u52A8\u56DE\u5F52\uFF1B\u901A\u8FC7\u7387<100% \u4E0D\u5F97\u4E0A\u7EBF"] }
};

// src/views/Dashboard.tsx
import { jsx, jsxs } from "react/jsx-runtime";
var stateCount = (s) => TASKS.filter((t) => t.state === s).length;
var STATES = ["\u5F85\u786E\u8BA4", "\u88C5\u914D\u4E2D", "\u6392\u961F", "\u6267\u884C\u4E2D", "\u7B49\u5F85\u6F84\u6E05", "\u91CD\u8BD5\u4E2D", "\u5931\u8D25\u5F85\u63A5\u7BA1", "\u5DF2\u5B8C\u6210\u5F85\u5BA1\u5B9A", "\u5DF2\u4EA4\u4ED8"];
var g = TASKS.reduce((a, t) => a + t.green, 0);
var y = TASKS.reduce((a, t) => a + t.yellow, 0);
var r = TASKS.reduce((a, t) => a + t.red, 0);
var tot = Math.max(1, g + y + r);
function Dashboard({ workspaceId }) {
  const KEY2 = `dgp-dash-${workspaceId || "default"}`;
  const [todos, setTodos] = useState(SEED_TODOS);
  const [todoFilter, setTodoFilter] = useState("\u5168\u90E8");
  const [subs, setSubs] = useState(["\u8D22\u52A1", "\u8DE8\u57DF"]);
  const [board, setBoard] = useState("\u9879\u76EE");
  const [cards, setCards] = useState(SEED_IMCARDS);
  const [decided, setDecided] = useState([]);
  const [customIn, setCustomIn] = useState({});
  useEffect(() => {
    try {
      const raw = localStorage.getItem(KEY2);
      if (raw) {
        const d = JSON.parse(raw);
        setTodos(d.todos || SEED_TODOS);
        setSubs(d.subs || ["\u8D22\u52A1", "\u8DE8\u57DF"]);
        setDecided(d.decided || []);
      }
    } catch {
    }
  }, [KEY2]);
  const persist = (t = todos, s = subs, dc = decided) => {
    setTodos(t);
    setSubs(s);
    setDecided(dc);
    try {
      localStorage.setItem(KEY2, JSON.stringify({ todos: t, subs: s, decided: dc }));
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
  const KEY2 = `dgp-skills-${workspaceId || "default"}`;
  const [customs, setCustoms] = useState2([]);
  const [overrides, setOverrides] = useState2({});
  const [d, setD] = useState2("D0");
  const [edit, setEdit] = useState2(null);
  useEffect2(() => {
    try {
      const s = JSON.parse(localStorage.getItem(KEY2) || "{}");
      setCustoms(s.customs || []);
      setOverrides(s.overrides || {});
    } catch {
    }
  }, [KEY2]);
  const persist = (c = customs, o = overrides) => {
    setCustoms(c);
    setOverrides(o);
    try {
      localStorage.setItem(KEY2, JSON.stringify({ customs: c, overrides: o }));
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

// src/libs/catalogL4.ts
var ANCHORS_L4 = [
  { l2: "1.1 \u5E74\u5EA6\u9884\u7B97\u7F16\u5236", a3: "\u5F00\u5173\u5E97\u4EF7\u503C\u8BC4\u4F30", train: "\u8BAD\u7EC3\uFF1A\u5F00\u5173\u5E97\u6848\u4F8BSFT+\u56DE\u62A5\u6D4B\u7B97COT", fact: "\u4E8B\u5B9E\uFF1A\u95E8\u5E97\u4E3B\u6570\u636E+POS\u4EA4\u6613+\u79DF\u91D1\u8D39\u7528\u8868+\u5546\u5708\u5BA2\u6D41\uFF08N:M\u5F15\u7528\u4F5C\u4E1A/\u5206\u6790\u4FA7\uFF09", model: "\u4E8B\u7406\uFF1A\u5F00\u5173\u5E97\u8BC4\u4F30\u6307\u6807\u672C\u4F53L2\uFF08\u89C4\u5219+\u6295\u8D44\u989D\u5EA6\u5206\u7EA7\u6743\u9650\u5B50\u672C\u4F53\uFF09", infer: "\u63A8\u7406\uFF1A\u8BC4\u5206+\u5224\u5B9A+\u8BC4\u4F30\u62A5\u544A\uFF0C\u9010\u9879\u786E\u8BA4\uFF08H2\u5206\u7EA7\u5BA1\u6279\u7559\u4EBA\uFF09", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "1.1 \u5E74\u5EA6\u9884\u7B97\u7F16\u5236", a3: "\u5F00\u5E97\u9009\u5740\u63A8\u8350", train: "\u8BAD\u7EC3\uFF1A\u7C7B\u6BD4\u5E97\u7279\u5F81\u2192\u4E1A\u7EE9COT", fact: "\u4E8B\u5B9E\uFF1A\u95E8\u5E97\u4E3B\u6570\u636E+\u5546\u5708POI\u5BA2\u6D41+\u7ADE\u54C1\u5206\u5E03\uFF08GraphRAG\u5546\u5708\u56FE\u8C31\uFF09+\u7C7B\u6BD4\u5E97POS\uFF08N:M\uFF09", model: "\u4E8B\u7406\uFF1A\u9009\u5740\u56E0\u5B50\u5E93L1\u2192\u5546\u5708\u753B\u50CF\u672C\u4F53L2\uFF08\u89C4\u5219\uFF09", infer: "\u63A8\u7406\uFF1A\u63A8\u8350\uFF08\u5019\u9009\u70B9\u4F4D\u6392\u5E8F\uFF09\uFF0C\u9010\u9879\u786E\u8BA4\uFF08H1\u7B7E\u7EA6\u62CD\u677F\u7559\u4EBA\uFF09", l5: "\u5B57\u6BB5+Triple+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "1.1 \u5E74\u5EA6\u9884\u7B97\u7F16\u5236", a3: "\u6536\u5165\u9884\u7B97\u9884\u6D4B", train: "\u8BAD\u7EC3\uFF1A\u5E97/\u54C1\u7C7B\u65F6\u5E8F\u9884\u6D4BSFT", fact: "\u4E8B\u5B9E\uFF1APOS\u4EA4\u6613+\u95E8\u5E97/\u5546\u54C1\u4E3B\u6570\u636E+\u9884\u7B97\u5B9E\u9645\u5BF9\u6BD4\u8868\uFF08N:M\u5F15\u7528\u5206\u6790\u4FA7\uFF09", model: "\u4E8B\u7406\uFF1A\u6536\u5165\u9884\u6D4B\u56E0\u5B50\u672C\u4F53L2\uFF08\u89C4\u5219+\u76EE\u6807\u4E0B\u8FBE/\u53D8\u66F4\u6743\u9650\u5B50\u672C\u4F53\uFF09", infer: "\u63A8\u7406\uFF1A\u9884\u6D4B+\u76EE\u6807\u5206\u89E3\u5EFA\u8BAE\u62A5\u544A\uFF0C\u9010\u9879\u786E\u8BA4\uFF08H2\u76EE\u6807\u751F\u6548\u53D7\u63A7\uFF09", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "1.1 \u5E74\u5EA6\u9884\u7B97\u7F16\u5236", a3: "\u5546\u54C1\u9884\u7B97\uFF08OTB \u603B\u91CF\uFF09\u6D4B\u7B97", train: "\u8BAD\u7EC3\uFF1A\u9500\u5B58\u9884\u6D4BSFT+OTB\u6D4B\u7B97COT", fact: "\u4E8B\u5B9E\uFF1APOS\u4EA4\u6613+\u5546\u54C1\u4E3B\u6570\u636E+\u5E93\u5B58\u8868+OTB\u6267\u884C\u5BF9\u6BD4\uFF08N:M\u5F15\u7528\uFF09", model: "\u4E8B\u7406\uFF1A\u9884\u7B97-OTB\u989D\u5EA6\u672C\u4F53L2\uFF08\u89C4\u5219+\u79D1\u76EE\u8C03\u5242/\u8D85\u9884\u7B97\u62E6\u622A\u6743\u9650\uFF09", infer: "\u63A8\u7406\uFF1A\u9884\u6D4B+\u989D\u5EA6\u65B9\u6848\u5224\u5B9A\uFF0C\u9010\u9879\u786E\u8BA4\uFF08H1+H2\u59D4\u5458\u4F1A\u5BA1\u6279\u751F\u6548\uFF09", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "1.1 \u5E74\u5EA6\u9884\u7B97\u7F16\u5236", a3: "\u8D39\u7528\u9884\u7B97\u9884\u6D4B\u4E0E\u8D39\u7528\u6807\u51C6\u63A8\u8350", train: "\u8BAD\u7EC3\uFF1A\u79D1\u76EE\xD7\u5E97\u578B\u8D39\u7528\u6807\u51C6COT", fact: "\u4E8B\u5B9E\uFF1A\u8D39\u7528\u660E\u7EC6\u8D26+\u8D39\u7528\u9884\u7B97\u5B9E\u9645\u5BF9\u6BD4\u8868+\u95E8\u5E97\u4E3B\u6570\u636E\uFF08\u5F15\u7528\u4F5C\u4E1A/\u5206\u6790\u4FA7\uFF09", model: "\u4E8B\u7406\uFF1A\u8D39\u7528\u6807\u51C6\u5E93L1\u2192L2\uFF08\u89C4\u5219+\u5F00\u652F\u6743\u9650/\u8D85\u652F\u62E6\u622A\u5B50\u672C\u4F53\u5148\u884C\uFF09", infer: "\u63A8\u7406\uFF1A\u9884\u6D4B+\u8D39\u7528\u5B9A\u989D\u63A8\u8350\uFF0C\u9010\u9879\u786E\u8BA4\uFF08H2\u5F00\u652F\u6743\u9650\u53D7\u63A7\uFF09", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "1.2 \u6EDA\u52A8\u8BA1\u5212\u4E0E\u63A7\u5236", a3: "OTB \u6708\u5EA6\u6EDA\u52A8\u9884\u6D4B\u4E0E\u8C03\u6574\u5EFA\u8BAE", train: "\u8BAD\u7EC3\uFF1A\u6708\u5EA6\u6EDA\u52A8\u65F6\u5E8FSFT+\u8C03\u6574COT", fact: "\u4E8B\u5B9E\uFF1APOS\u4EA4\u6613+\u76EE\u6807\u8FBE\u6210\u5BF9\u6BD4+\u5E93\u5B58\u552E\u7F44\u7387\u8868\uFF08N:M\u4E0E1.1-A04\u5171\u4EAB\u5206\u6790\u4FA7\uFF09", model: "\u4E8B\u7406\uFF1A\u6EDA\u52A8\u9884\u6D4B-\u504F\u5DEE-\u8C03\u6574\u95ED\u73AF\u672C\u4F53L2\uFF08\u89C4\u5219+\u6D41\u7A0B\uFF09", infer: "\u63A8\u7406\uFF1A\u9884\u6D4B+\u504F\u5DEE\u9884\u8B66+\u8C03\u6574\u63A8\u8350\uFF0C\u9010\u9879\u786E\u8BA4\uFF08H1\u6307\u4EE4\u4E0B\u8FBE\u7559\u4EBA\uFF09", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "2.2 \u8D8B\u52BF\u6D1E\u5BDF", a3: "\u5B8F\u89C2\u8D8B\u52BF\u7814\u7A76\u4E0E\u60C5\u62A5\u805A\u5408", train: "", fact: "\u4E8B\u5B9E\uFF1ARAG\u60C5\u62A5\u5E93\uFF08\u5B8F\u89C2/\u6D88\u8D39/\u6C14\u5019\u62A5\u544A+\u793E\u5A92\u4FE1\u53F7\uFF0C\u975E\u7ED3\u6784\u5316\uFF09", model: "\u4E8B\u7406\uFF1A\u60C5\u62A5\u5206\u7C7B\u672F\u8BED\u4E0E\u68C0\u7D22-\u805A\u7C7B-\u7B80\u62A5\u5DE5\u4F5C\u6D41L1\uFF08\u6D41\u7A0B\uFF09", infer: "\u63A8\u7406\uFF1A\u5206\u7C7B+\u60C5\u62A5\u7B80\u62A5\u62A5\u544A\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0\uFF08RAG\u7C7B\u4E0D\u5217\u8BAD\u7EC3\uFF09", l5: "Chunk+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "2.2 \u8D8B\u52BF\u6D1E\u5BDF", a3: "\u6D41\u884C\u8D8B\u52BF\u9884\u6D4B\uFF08\u5BA1\u7F8E\u8F85\u52A9\u578B\uFF09", train: "\u8BAD\u7EC3\uFF1A\u591A\u6A21\u6001\u8D8B\u52BF\u6253\u6807SFT+\u70ED\u5EA6\u9884\u6D4BCOT", fact: "\u4E8B\u5B9E\uFF1ARAG\u8D8B\u52BF\u5E93\uFF08\u79C0\u573A/\u793E\u5A92/\u7535\u5546\u56FE\u6587\uFF09+POS\u9500\u552E\u9A8C\u8BC1\uFF08N:M\uFF09", model: "\u4E8B\u7406\uFF1A\u8D8B\u52BF\u8981\u7D20\u672C\u4F53L1\u2192L2\uFF08\u672F\u8BED\uFF1A\u8272\u5F69/\u6750\u8D28/\u6966\u578B/\u6B3E\u5F0F\u70ED\u5EA6\uFF09", infer: "\u63A8\u7406\uFF1A\u9884\u6D4B+\u8D8B\u52BF\u62A5\u544A\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0\uFF08\u5BA1\u7F8E\u8F85\u52A9\uFF09", l5: "Chunk+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "2.2 \u8D8B\u52BF\u6D1E\u5BDF", a3: "\u7ADE\u54C1\u4E0E\u5E02\u573A\u6D1E\u5BDF", train: "\u8BAD\u7EC3\uFF1A\u7ADE\u54C1\u56FE\u50CF/\u4EF7\u683C\u8BC6\u522BSFT", fact: "\u4E8B\u5B9E\uFF1ARAG\u7ADE\u54C1\u5E93\uFF08\u4E0A\u65B0/\u5B9A\u4EF7/\u89C6\u89C9\uFF0C\u4E0E5.2-A02\u540C\u6E90N:M\uFF09+\u793E\u5A92\u8206\u60C5", model: "\u4E8B\u7406\uFF1A\u7ADE\u54C1\u76D1\u6D4B\u6307\u6807\u672F\u8BEDL1", infer: "\u63A8\u7406\uFF1A\u5BF9\u6807\u5206\u6790\u62A5\u544A+\u5F02\u52A8\u9884\u8B66\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0", l5: "Chunk+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "2.2 \u8D8B\u52BF\u6D1E\u5BDF", a3: "\u6570\u636E\u6D1E\u5BDF\u4E0E\u5206\u6790", train: "\u8BAD\u7EC3\uFF1A\u5F02\u52A8\u5F52\u56E0COT\uFF08\u6307\u6807\u2192\u539F\u56E0\u94FE\uFF09", fact: "\u4E8B\u5B9E\uFF1APOS\u4EA4\u6613+\u5546\u54C1\u4E3B\u6570\u636E+\u4F1A\u5458\u6807\u7B7E\uFF08N:M\u5171\u4EAB\u5206\u6790\u4FA7\u6307\u6807\u5E93\uFF09", model: "\u4E8B\u7406\uFF1A\u9500\u5B58-\u5BA2\u7FA4-\u4EF7\u683C\u5E26\u6307\u6807\u4E0E\u5F52\u56E0\u672C\u4F53L2\uFF08\u672F\u8BED+\u89C4\u5219\uFF09", infer: "\u63A8\u7406\uFF1A\u6D1E\u5BDF\u62A5\u544A+\u673A\u4F1A\u9884\u8B66\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "2.2 \u8D8B\u52BF\u6D1E\u5BDF", a3: "\u8D8B\u52BF\u62A5\u544A\u751F\u6210", train: "", fact: "\u4E8B\u5B9E\uFF1ARAG\u8D8B\u52BF\u5E93\uFF08\u6D88\u8D392.2-A01/A02\u4EA7\u51FAChunk\uFF09", model: "\u4E8B\u7406\uFF1A\u62A5\u544A\u6A21\u677FL1\uFF08\u6D41\u7A0B\uFF0C29\u53E5\u8BDD\uFF09", infer: "\u63A8\u7406\uFF1A\u751F\u6210\uFF08\u4F01\u5212\u8F93\u5165\u578B\u8D8B\u52BF\u62A5\u544A\uFF09\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0\uFF08\u7EAFRAG\u4E0D\u5217\u8BAD\u7EC3\uFF09", l5: "Chunk+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "2.3 \u5546\u54C1\u6218\u7565\u89C4\u5212", a3: "\u5B63\u5EA6\u5546\u54C1\u7ED3\u6784\u4F01\u5212", train: "\u8BAD\u7EC3\uFF1A\u7ED3\u6784\u4F01\u5212COT\uFF08\u5386\u53F2\u7ED3\u6784\xD7\u552E\u7F44\uFF09", fact: "\u4E8B\u5B9E\uFF1APOS\u4EA4\u6613+\u5546\u54C1\u4E3B\u6570\u636E+\u5386\u53F2\u7ED3\u6784\u8FBE\u6210\u8868\uFF08N:M\u5F15\u7528\u5206\u6790\u4FA7\uFF09", model: "\u4E8B\u7406\uFF1A\u54C1\u7C7B\u7ED3\u6784\u672C\u4F53L2\uFF08\u89C4\u5219+\u7ED3\u6784\u989D\u5EA6\u53D8\u66F4\u5BA1\u6279\u6743\u9650\uFF09", infer: "\u63A8\u7406\uFF1A\u7ED3\u6784\u65B9\u6848\u63A8\u8350+\u914D\u6BD4\u5224\u5B9A\uFF0C\u9010\u9879\u786E\u8BA4\uFF08H2\u7ED3\u6784\u989D\u5EA6\u751F\u6548\u53D7\u63A7\uFF09", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "2.3 \u5546\u54C1\u6218\u7565\u89C4\u5212", a3: "\u6CE2\u6BB5\u4F01\u5212", train: "\u8BAD\u7EC3\uFF1A\u6CE2\u6BB5\u5212\u5206COT\uFF08\u6C14\u5019/\u8282\u5047/\u552E\u7F44\u8282\u594F\uFF09", fact: "\u4E8B\u5B9E\uFF1APOS\u6CE2\u6BB5\u552E\u7F44\u66F2\u7EBF+\u4E0A\u5E02\u65E5\u5386\u8868+\u4F9B\u5E94\u94FE\u6392\u4EA7\u7EA6\u675F\uFF08\u5F15\u7528\u4F5C\u4E1A\u4FA7\uFF09", model: "\u4E8B\u7406\uFF1A\u4E0A\u5E02\u8282\u594F\u65E5\u5386\u672C\u4F53L1\u2192L2\uFF08\u6D41\u7A0B+\u8BA1\u5212\u53D8\u66F4\u6743\u9650\u5B50\u672C\u4F53\u5148\u884C\uFF09", infer: "\u63A8\u7406\uFF1A\u6CE2\u6BB5\u6392\u7A0B\u63A8\u8350\uFF0C\u9010\u9879\u786E\u8BA4\uFF08H2\u8282\u594F\u53D8\u66F4\u53D7\u63A7\uFF09", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "2.4 \u5546\u54C1\u4F01\u5212\u6267\u884C\u4E0E\u590D\u76D8", a3: "\u5546\u54C1\u4F01\u5212\u8FBE\u6210\u590D\u76D8\u4E0E\u5F52\u56E0", train: "\u8BAD\u7EC3\uFF1A\u590D\u76D8\u5F52\u56E0COT\uFF08\u504F\u5DEE\u2192\u539F\u56E0\u2192\u4FEE\u6B63\uFF09", fact: "\u4E8B\u5B9E\uFF1APOS\u4EA4\u6613+\u4F01\u5212\u65B9\u6848vs\u8FBE\u6210\u5BF9\u6BD4\u8868\uFF08N:M\u5F15\u7528\u5206\u6790\u4FA7\uFF09", model: "\u4E8B\u7406\uFF1A\u4F01\u5212-\u6267\u884C-\u8FBE\u6210\u504F\u5DEE\u5F52\u56E0\u672C\u4F53L2\uFF08\u89C4\u5219\uFF1A\u5F52\u56E0\u6811\u4E0E\u4FEE\u6B63\uFF09", infer: "\u63A8\u7406\uFF1A\u590D\u76D8\u62A5\u544A+\u4E0B\u5B63\u4FEE\u6B63\u5EFA\u8BAE\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "3.1 \u8BBE\u8BA1\u8D8B\u52BF\u7814\u7A76", a3: "\u8BBE\u8BA1\u8D8B\u52BF\u591A\u6A21\u6001\u91C7\u96C6\u4E0E\u8BC6\u522B\uFF08\u5BA1\u7F8E\u8F85\u52A9\u578B\uFF09", train: "\u8BAD\u7EC3\uFF1A\u591A\u6A21\u6001\u5143\u7D20\u8BC6\u522B\u6253\u6807SFT", fact: "\u4E8B\u5B9E\uFF1ARAG\u8BBE\u8BA1\u8D8B\u52BF\u56FE\u5E93\uFF08\u79C0\u573A/\u8857\u62CD/\u793E\u5A92/\u4F9B\u5E94\u5546\u9762\u6599\u5361\uFF09", model: "\u4E8B\u7406\uFF1A\u8BBE\u8BA1\u5143\u7D20\u6253\u6807\u672F\u8BEDL1", infer: "\u63A8\u7406\uFF1A\u5206\u7C7B\uFF08\u8D8B\u52BF\u4FE1\u53F7\u6253\u6807\uFF09+\u53BB\u91CD\u5224\u5B9A\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0", l5: "Chunk+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "3.1 \u8BBE\u8BA1\u8D8B\u52BF\u7814\u7A76", a3: "\u8BBE\u8BA1\u8D8B\u52BF\u5206\u6790\uFF08\u5BA1\u7F8E\u8F85\u52A9\u578B\uFF09", train: "\u8BAD\u7EC3\uFF1A\u5143\u7D20\u70ED\u5EA6\u9884\u6D4BCOT", fact: "\u4E8B\u5B9E\uFF1A3.1-A01\u8D8B\u52BF\u5E93Chunk+POS\u9500\u552E\u9A8C\u8BC1\uFF08N:M\uFF09", model: "\u4E8B\u7406\uFF1A\u8BBE\u8BA1\u5143\u7D20\u6F14\u8FDB\u56FE\u8C31\u672C\u4F53L1\u2192L2\uFF08\u672F\u8BED+\u5173\u7CFB\uFF0CGraphRAG\uFF09", infer: "\u63A8\u7406\uFF1A\u8BBE\u8BA1\u65B9\u5411\u5206\u6790\u62A5\u544A+\u9884\u6D4B\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0", l5: "Chunk+Triple+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "3.1 \u8BBE\u8BA1\u8D8B\u52BF\u7814\u7A76", a3: "\u8BBE\u8BA1\u8D8B\u52BF\u62A5\u544A\u751F\u6210\uFF08\u5BA1\u7F8E\u8F85\u52A9\u578B\uFF09", train: "", fact: "\u4E8B\u5B9E\uFF1ARAG\u6D88\u8D393.1-A01/A02\u4EA7\u51FA+\u8BBE\u8BA1\u8BED\u8A00\u5E93", model: "\u4E8B\u7406\uFF1A\u8BBE\u8BA1\u53D9\u4E8B\u6A21\u677FL1\uFF08\u6D41\u7A0B\uFF09", infer: "\u63A8\u7406\uFF1A\u751F\u6210\uFF08\u8D8B\u52BF\u62A5\u544A/\u6545\u4E8B\u677F\uFF09\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0\uFF08\u7EAFRAG\u4E0D\u5217\u8BAD\u7EC3\uFF09", l5: "Chunk+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "3.2 \u8BBE\u8BA1\u4F01\u5212", a3: "\u5B63\u5EA6\u8BBE\u8BA1\u4E3B\u9898\u4F01\u5212\uFF08\u521B\u610F\u8F85\u52A9\u578B\uFF09", train: "\u8BAD\u7EC3\uFF1A\u4E3B\u9898\u521B\u610FSFT\uFF08\u5386\u53F2\u4E3B\u9898\u6587\u6848\uFF09", fact: "\u4E8B\u5B9E\uFF1ARAG\u8D8B\u52BF\u62A5\u544A+\u54C1\u724C\u57FA\u56E0\u5E93+\u5386\u53F2\u4E3B\u9898\u4F01\u5212\uFF08\u975E\u7ED3\u6784\u5316\uFF09", model: "\u4E8B\u7406\uFF1A29\u53E5\u8BDD\u521B\u610F\u6846\u67B6L1+\u53D1\u5E03/\u6539\u7248\u6743\u9650\u5B50\u672C\u4F53L2\u5148\u884C\uFF08\u6743\u9650\uFF09", infer: "\u63A8\u7406\uFF1A\u751F\u6210\uFF08\u4E3B\u9898/\u8272\u677F/\u6750\u8D28\u8349\u6848\uFF09\uFF0C\u9010\u9879\u786E\u8BA4\uFF08H2\u53D1\u5E03\u62CD\u677F\u7559\u4EBA\uFF09", l5: "Chunk+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "3.2 \u8BBE\u8BA1\u4F01\u5212", a3: "\u7CFB\u5217\u8BBE\u8BA1\u89C4\u5212\u4E0E\u6B3E\u91CF\u914D\u989D\u5206\u914D", train: "\u8BAD\u7EC3\uFF1A\u6B3E\u91CF\u5206\u914DCOT", fact: "\u4E8B\u5B9E\uFF1A\u5546\u54C1\u4E3B\u6570\u636E\uFF08\u5386\u53F2\u7CFB\u5217\u6B3E\u5F0F\uFF09+POS\u7CFB\u5217\u552E\u7F44+2.3-A01\u7ED3\u6784\u8868\uFF08N:M\u5F15\u7528\uFF09", model: "\u4E8B\u7406\uFF1A\u7CFB\u5217-\u6B3E\u91CF-\u4EF7\u683C\u5E26-\u6966\u578B\u914D\u989D\u77E9\u9635\u672C\u4F53L2\uFF08\u89C4\u5219+\u914D\u989D\u5206\u914D/\u8FFD\u52A0\u6743\u9650\uFF09", infer: "\u63A8\u7406\uFF1A\u914D\u989D\u65B9\u6848\u63A8\u8350\uFF0C\u9010\u9879\u786E\u8BA4\uFF08H2\u5F00\u53D1\u8D44\u6E90\u989D\u5EA6\u53D7\u63A7\uFF09", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "3.3 \u4EA7\u54C1\u8BBE\u8BA1\u5F00\u53D1", a3: "\u978B\u7C7B/\u670D\u9970/\u914D\u4EF6 AI \u8F85\u52A9\u8BBE\u8BA1\u751F\u6210\uFF08\u5BA1\u7F8E\u8F85\u52A9\u578B\uFF09", train: "\u8BAD\u7EC3\uFF1A\u8BBE\u8BA1\u751F\u6210LoRA+\u7F8E\u5B66\u504F\u597DSFT", fact: "\u4E8B\u5B9E\uFF1ARAG\u8BBE\u8BA1\u8981\u7D20\u5E93\uFF08\u6966\u578B/\u90E8\u4EF6/\u6750\u8D28\u7D20\u6750\uFF09+\u54C1\u724C\u89C4\u8303+\u8D8B\u52BF\u5E93", model: "\u4E8B\u7406\uFF1A\u8BBE\u8BA1\u8981\u7D20\u672C\u4F53L1\u2192L2\uFF08\u672F\u8BED\uFF1A\u53EF\u7EC4\u5408\u7A7A\u95F4\uFF09+\u5408\u89C4\u95E8\u7981\u5B50\u672C\u4F53L2", infer: "\u63A8\u7406\uFF1A\u751F\u6210\u8BBE\u8BA1\u7A3F/\u914D\u8272/\u53D8\u4F53\uFF0C\u9010\u9879\u8FC7\u95E8\u7981\uFF08H2\u8BC4\u5BA1\u7559\u4EBA\uFF09", l5: "Chunk+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "3.4 \u6280\u672F\u5DE5\u827A\u5F00\u53D1", a3: "\u6750\u6599\u8BC4\u4F30\u4E0E\u9009\u6750\u63A8\u8350", train: "\u8BAD\u7EC3\uFF1A\u9009\u6750\u6743\u8861COT", fact: "\u4E8B\u5B9E\uFF1A\u6750\u6599\u7269\u6027\u68C0\u6D4B\u8868+\u6210\u672C\u62A5\u4EF7\uFF08\u4F5C\u4E1A\u4FA7\uFF09+RAG\u6CD5\u89C4\u5E93\uFF08RSL/REACH\uFF09", model: "\u4E8B\u7406\uFF1A\u6750\u6599\u7269\u6027-\u6210\u672C-\u73AF\u4FDD\u6CD5\u89C4\u672C\u4F53L2\uFF08\u89C4\u5219+\u51C6\u5165\u653E\u884C\u6743\u9650\uFF09", infer: "\u63A8\u7406\uFF1A\u9009\u6750\u63A8\u8350+\u5408\u89C4\u5224\u5B9A\uFF0C\u9010\u9879\u786E\u8BA4\uFF08H2\u65B0\u6750\u6599\u51C6\u5165\u7559\u4EBA\uFF09", l5: "\u5B57\u6BB5+Chunk+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "3.4 \u6280\u672F\u5DE5\u827A\u5F00\u53D1", a3: "\u5DE5\u827A\u65B9\u6848\u8BC4\u4F30\u4E0E\u5B9A\u578B\u5EFA\u8BAE", train: "\u8BAD\u7EC3\uFF1A\u826F\u7387\u9884\u6D4BCOT\uFF08\u53C2\u6570\u2192\u826F\u7387/\u6210\u672C\uFF09", fact: "\u4E8B\u5B9E\uFF1A\u5DE5\u827A\u8DEF\u7EBF\u8868+BOM\u5DE5\u65F6\u8868+\u826F\u7387\u6210\u672C\u5B9E\u9645\u6570\u636E\uFF08\u5F15\u7528\u4F5C\u4E1A\u4FA7\uFF09", model: "\u4E8B\u7406\uFF1A\u5DE5\u5E8F-\u53C2\u6570-\u826F\u7387-\u6210\u672C\u672C\u4F53L2\uFF08\u89C4\u5219+\u5B9A\u578B/\u91CF\u4EA7\u653E\u884C\u6743\u9650\uFF09", infer: "\u63A8\u7406\uFF1A\u5B9A\u578B\u5EFA\u8BAE\u5224\u5B9A\uFF0C\u9010\u9879\u786E\u8BA4\uFF08H2\u5B9A\u578B\u53D8\u66F4\u53D7\u63A7\uFF09", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "3.5 \u7248\u578B\u4E0E\u89C4\u683C\u7BA1\u7406", a3: "\u978B\u6966/\u7248\u578B\u9009\u578B\u4E0E\u590D\u7528\u63A8\u8350", train: "\u8BAD\u7EC3\uFF1A\u51E0\u4F55\u76F8\u4F3C\u5EA6embedding+\u590D\u7528\u63A8\u8350COT", fact: "\u4E8B\u5B9E\uFF1A\u6966\u578B/\u7248\u578B\u5E93\uFF08PLM\u51E0\u4F55+\u8BD5\u7A7F\u811A\u578B\u6570\u636E\uFF09+\u5546\u54C1\u4E3B\u6570\u636E\uFF08N:M\uFF09", model: "\u4E8B\u7406\uFF1A\u51E0\u4F55\u76F8\u4F3C\u5EA6\u4E0E\u8212\u9002\u5EA6\u8BC4\u4EF7\u672C\u4F53L2\uFF08\u89C4\u5219\uFF09", infer: "\u63A8\u7406\uFF1A\u590D\u7528\u5019\u9009\u6392\u5E8F\u63A8\u8350\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0", l5: "\u5B57\u6BB5+Triple+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "3.6 \u8BBE\u8BA1\u6837\u54C1\u8BC4\u5BA1\u4E0E\u786E\u8BA4", a3: "\u8BBE\u8BA1\u6837\u54C1\u8BC4\u5BA1\u8F85\u52A9\u8BC4\u4F30\uFF08\u8F85\u52A9\u578B\uFF09", train: "\u8BAD\u7EC3\uFF1A\u6837\u54C1\u56FE\u50CF\u5408\u89C4\u68C0\u6D4BSFT", fact: "\u4E8B\u5B9E\uFF1ARAG\u8BC4\u5BA1\u6807\u51C6\u5E93+\u6837\u54C1\u56FE\u50CF\u4E0E\u5B9E\u7269\u68C0\u6D4B\u6570\u636E+BOM\u6210\u672C", model: "\u4E8B\u7406\uFF1A\u8BC4\u5BA1\u7EF4\u5EA6\u672C\u4F53L1\u2192L2\uFF08\u89C4\u5219\uFF1A\u5DE5\u827A/\u6210\u672C/\u89C4\u8303\u53EF\u68C0\uFF09", infer: "\u63A8\u7406\uFF1A\u524D\u7F6E\u8BC4\u5206+\u8BC4\u5BA1\u610F\u89C1\u805A\u5408\u62A5\u544A\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0\uFF08\u5BA1\u7F8E\u4E0E\u62CD\u677F\u7559\u4EBA\uFF09", l5: "Chunk+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "3.7 \u77E5\u8BC6\u4EA7\u6743\u7BA1\u7406", a3: "\u8BBE\u8BA1\u77E5\u8BC6\u4EA7\u6743\u98CE\u9669\u68C0\u7D22\u4E0E\u5E03\u5C40", train: "\u8BAD\u7EC3\uFF1A\u5916\u89C2\u56FE\u50CF\u76F8\u4F3C\u6BD4\u5BF9SFT", fact: "\u4E8B\u5B9E\uFF1ARAG\u77E5\u8BC6\u4EA7\u6743\u5E93\uFF08\u4E13\u5229/\u5546\u6807/\u5916\u89C2\u516C\u62A5\uFF09+\u8BBE\u8BA1\u7A3F\u56FE\u5E93", model: "\u4E8B\u7406\uFF1A\u4FB5\u6743\u98CE\u9669\u6982\u7387\u672C\u4F53L2\uFF08\u89C4\u5219+\u4FDD\u5BC6\u5206\u7EA7/\u516C\u5F00\u524D\u5BA1\u67E5\u6743\u9650\uFF09", infer: "\u63A8\u7406\uFF1A\u4FB5\u6743\u98CE\u9669\u8BC4\u5206+\u5E03\u5C40\u63A8\u8350\uFF0C\u9010\u9879\u786E\u8BA4\uFF08H2\u516C\u5F00\u5BA1\u67E5\u7559\u4EBA\uFF09", l5: "Chunk+Triple+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "3.7 \u77E5\u8BC6\u4EA7\u6743\u7BA1\u7406", a3: "\u4FB5\u6743\u76D1\u63A7\u4E0E\u7EF4\u6743\u8BC1\u636E\u6784\u5EFA", train: "\u8BAD\u7EC3\uFF1A\u4EFF\u5192\u56FE\u50CF\u5224\u5B9ASFT", fact: "\u4E8B\u5B9E\uFF1ARAG\u5168\u6E20\u9053\u5546\u54C1\u56FE\u50CF\uFF08\u7535\u5546/\u793E\u5A92\u722C\u53D6\uFF09+\u81EA\u6709IP\u5E93\uFF08\u4E0E3.7-A01 N:M\u5171\u4EAB\uFF09", model: "\u4E8B\u7406\uFF1A\u4FB5\u6743\u76F8\u4F3C\u5EA6\u5224\u5B9A\u4E0E\u8BC1\u636E\u94FE\u672C\u4F53L2\uFF08\u89C4\u5219\uFF09", infer: "\u63A8\u7406\uFF1A\u4FB5\u6743\u9884\u8B66+\u5224\u5B9A+\u8BC1\u636E\u5305\u751F\u6210\uFF0C\u9010\u9879\u786E\u8BA4\uFF08H1\u7EF4\u6743\u884C\u52A8\u53D1\u8D77\u7559\u4EBA\uFF09", l5: "Chunk+Triple+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "4.1 \u8BA1\u5212", a3: "\u9700\u6C42\u9884\u6D4B", train: "\u8BAD-\u5E97-SKU \u9500\u91CF\u65F6\u5E8F\u8BAD\u7EC3\u96C6\uFF08\u4FC3\u9500/\u5929\u6C14/\u5B63\u8282\u7279\u5F81\uFF09", fact: "\u4E8B-\u8BA2\u5355/\u5E93\u5B58/\u552E\u7F44\u7387\u8868[\u5F15\u7528\u5206\u6790\u4FA7\xB7\u6E904.1.1.1]+\u4E3D\u5F71\u5355\u54C1\u5168\u751F\u547D\u5468\u671F\u6570\u636E", model: "\u7406-\u9884\u6D4B\u53E3\u5F84\u4E0E\u65B0\u54C1\u7C7B\u6BD4\u89C4\u5219\uFF08\u8981\u7D20\u2463\u2467\uFF09L1", infer: "\u63A8-\u6EDA\u52A8\u9700\u6C42\u9884\u6D4B\u503C[AI \u5EFA\u8BAE\u533A\xB7\u4EBA\u5DE5\u91C7\u7EB3]", l5: "\u5B57\u6BB5(\u5E97-SKU \u5468\u9500\u5E8F\u5217)+\u5355\u6761\u8BED\u4E49(\u9884\u6D4B\u53E3\u5F84\u53E5)+\u63A8\u7406\u5B9E\u4F8B(\u9884\u6D4B\u8BB0\u5F55\xB7\u542B\u7F6E\u4FE1\u5EA6/\u786E\u8BA4\u6001)" },
  { l2: "4.1 \u8BA1\u5212", a3: "\u5E02\u573A\u8D8B\u52BF\u9884\u6D4B", train: "", fact: "\u4E8B-\u884C\u4E1A\u60C5\u62A5\u4E0E\u6F6E\u6D41\u62A5\u544A RAG+\u7ADE\u54C1\u4E0A\u5E02\u4EF7\u683C\u76D1\u6D4B\u8868[\u6E904.1.1.4]", model: "\u7406-\u8D8B\u52BF\u7814\u5224\u63D0\u793A\u8BCD\uFF08\u8981\u7D20\u2460\u2462\uFF09L0", infer: "\u63A8-\u8D8B\u52BF\u7814\u5224\u7B80\u62A5[AI \u5EFA\u8BAE\xB7\u4EBA\u5DE5\u515C\u5E95\u91C7\u7EB3]", l5: "Chunk(\u60C5\u62A5/\u62A5\u544A\u5757)+\u63A8\u7406\u5B9E\u4F8B(\u7814\u5224\u7B80\u62A5)" },
  { l2: "4.1 \u8BA1\u5212", a3: "S&OP \u4F9B\u9700\u5E73\u8861\u51B3\u7B56", train: "", fact: "\u4E8B-\u4F9B\u9700\u5E73\u8861\u4E0E\u8D22\u52A1\u7EE9\u6548\u8BA1\u5212\u8868[\u6E904.1.1.2/4.1.1.3]+OTB/\u5E93\u5B58/\u4EA7\u80FD\u8868", model: "\u7406-\u4F9B\u9700\u7F3A\u53E3\u6743\u8861\u5224\u5B9A\u63D0\u793A\u8BCD\uFF08\u8981\u7D20\u2463\u2467\uFF09L0", infer: "\u63A8-\u4F9B\u9700\u5E73\u8861\u65B9\u6848[\u4F1A\u8BAE\u51B3\u7B56\xB7AI \u8F85\u52A9]", l5: "\u5B57\u6BB5(\u4F9B\u9700\u7F3A\u53E3\u6307\u6807)+\u63A8\u7406\u5B9E\u4F8B(\u65B9\u6848\u8BB0\u5F55)" },
  { l2: "4.1 \u8BA1\u5212", a3: "\u518D\u8BA2\u8D2D\u4E0E\u8865\u8D27\u51B3\u7B56", train: "\u8BAD-\u8865\u8D27\u91CF\u9884\u6D4B\u8BAD\u7EC3\u96C6\uFF08\u9500\u91CF+\u9F50\u7801\u7387\u7279\u5F81\uFF09", fact: "\u4E8B-\u5B58\u9500\u6BD4/\u552E\u7F44\u7387\u8868[\u5F15\u7528\u5206\u6790\u4FA7\xB7\u6E904.1.1.5/4.4.3.6]+\u5355\u54C1\u751F\u547D\u5468\u671F\u6570\u636E", model: "\u7406-\u8865\u8D27\u89C4\u5219\uFF08\u8981\u7D20\u2463\u2465\uFF09L2 \u672C\u4F53[H1\xB7\u81EA\u52A8\u4E0B\u5355\u7559\u4EBA]", infer: "\u63A8-\u8865\u8D27\u5EFA\u8BAE[\u786E\u8BA4\u533A\u9010\u9879\u653E\u884C]", l5: "\u5B57\u6BB5(\u5B58\u9500\u6BD4/\u552E\u7F44\u7387)+Triple(\u8865\u8D27\u63A7\u5236\u89C4\u5219)+\u63A8\u7406\u5B9E\u4F8B(\u8865\u8D27\u5355\u9010\u6761\xB7\u542B\u786E\u8BA4\u6001)" },
  { l2: "4.1 \u8BA1\u5212", a3: "\u91C7\u8D2D\u8BA1\u5212", train: "", fact: "\u4E8B-\u91C7\u8D2D\u9700\u6C42/\u8BA2\u5355/\u5E93\u5B58\u8868[\u6E904.1.1.6]+\u9700\u6C42\u9884\u6D4B\u7ED3\u679C\uFF084-01 \u63A8\u7406\u56DE\u6D41\u5F15\u7528\uFF09", model: "\u7406-\u8BA1\u5212\u7F16\u5236\u53E3\u5F84\u4E0E\u6279\u91CF\u89C4\u5219\uFF08\u8981\u7D20\u2461\u2463\uFF09L1", infer: "\u63A8-\u91C7\u8D2D\u8BA1\u5212\u8349\u6848[\u4EBA\u5DE5\u786E\u8BA4]", l5: "\u5B57\u6BB5(\u8BA1\u5212\u884C\u9879\u76EE)+\u5355\u6761\u8BED\u4E49(\u7F16\u5236\u53E3\u5F84\u53E5)+\u63A8\u7406\u5B9E\u4F8B(\u8BA1\u5212\u7248\u672C)" },
  { l2: "4.1 \u8BA1\u5212", a3: "\u751F\u4EA7\u8BA1\u5212\u4E0E\u6392\u7A0B", train: "", fact: "\u4E8B-\u4E3B\u751F\u4EA7\u8BA1\u5212/\u5DE5\u5355/\u4EA7\u80FD\u8D1F\u8377\u8868[\u6E904.1.1.7/4.4.1.2/4.4.1.4]", model: "\u7406-\u6392\u7A0B\u7EA6\u675F\u4E0E\u6D3E\u5DE5\u89C4\u5219\uFF08\u8981\u7D20\u2461\u2463\u2464\uFF09L2 \u672C\u4F53[H1\xB7\u6D3E\u5DE5\u5355\u7559\u4EBA]", infer: "\u63A8-\u6392\u7A0B\u4E0E\u6D3E\u5DE5\u65B9\u6848[\u4EBA\u5DE5\u653E\u884C\u540E\u6267\u884C]", l5: "Triple(\u6392\u7A0B\u7EA6\u675F)+\u5B57\u6BB5(\u5DE5\u5355/\u5DE5\u5E8F)+\u63A8\u7406\u5B9E\u4F8B(\u6D3E\u5DE5\u5355)" },
  { l2: "4.1 \u8BA1\u5212", a3: "\u7269\u6D41\u8FD0\u8F93\u8BA1\u5212\u4E0E\u627F\u8FD0\u65B9\u5F0F\u9009\u62E9", train: "", fact: "\u4E8B-\u8FD0\u8F93\u8BA1\u5212/\u627F\u8FD0\u5546\u8D39\u7387\u65F6\u6548\u8868[\u6E904.1.1.8/4.5.2.3/4.5.2.4]", model: "\u7406-\u627F\u8FD0\u65B9\u5F0F\u9009\u62E9\u89C4\u5219\uFF08\u8981\u7D20\u2463\u2467\uFF09L1", infer: "\u63A8-\u8FD0\u8F93\u8BA1\u5212\u4E0E\u627F\u8FD0\u65B9\u6848[\u4EBA\u5DE5\u786E\u8BA4]", l5: "\u5B57\u6BB5(\u8FD0\u5355/\u7EBF\u8DEF)+\u5355\u6761\u8BED\u4E49(\u9009\u7EBF\u89C4\u5219\u53E5)+\u63A8\u7406\u5B9E\u4F8B(\u8FD0\u8F93\u8BA1\u5212\u7248\u672C)" },
  { l2: "4.2 \u91C7\u8D2D", a3: "\u4F9B\u5E94\u5546\u5BFB\u6E90\u7B5B\u9009", train: "", fact: "\u4E8B-\u4F9B\u5E94\u5546\u6C60\u6863\u6848 GraphRAG+\u4EA7\u80FD\u5730\u57DF\u5206\u5E03\u8868[\u6E904.2.1.1]", model: "\u7406-\u5BFB\u6E90\u7B5B\u9009\u753B\u50CF\u63D0\u793A\u8BCD\uFF08\u8981\u7D20\u2460\u2461\uFF09L0", infer: "\u63A8-\u5019\u9009\u4F9B\u5E94\u5546\u77ED\u540D\u5355[AI \u5EFA\u8BAE\xB7\u4EBA\u5DE5\u515C\u5E95\u590D\u6838]", l5: "Triple(\u4F9B\u5E94\u5546-\u4EA7\u80FD-\u5730\u57DF)+Chunk(\u8D44\u8D28\u6750\u6599\u5757)+\u63A8\u7406\u5B9E\u4F8B(\u77ED\u540D\u5355\u8BB0\u5F55)" },
  { l2: "4.2 \u91C7\u8D2D", a3: "\u4F9B\u5E94\u5546\u4E0E\u54C1\u724C\u8D44\u8D28\u6838\u9A8C", train: "", fact: "\u4E8B-\u8D44\u8BC1\u6587\u4EF6 RAG+\u54C1\u724C\u6388\u6743\u94FE GraphRAG[\u6E904.2.1.2/4.2.3.3]", model: "\u7406-\u8D44\u8D28\u6709\u6548\u6027\u5224\u5B9A\u89C4\u5219\uFF08\u8981\u7D20\u2461\u2463\u2465\uFF09L2 \u672C\u4F53[H3\xB7\u5408\u89C4\u5BA1\u8BA1\u7559\u75D5]", infer: "\u63A8-\u6838\u9A8C\u7ED3\u8BBA\u4E0E\u8FC7\u671F\u9884\u8B66[\u81EA\u52A8\u6267\u884C+\u62BD\u68C0]", l5: "Chunk(\u8BC1\u7167\u56FE\u50CF\u5757)+Triple(\u6388\u6743\u94FE\u5173\u7CFB)+\u63A8\u7406\u5B9E\u4F8B(\u6838\u9A8C\u5355)" },
  { l2: "4.2 \u91C7\u8D2D", a3: "\u4F9B\u5E94\u5546\u9A8C\u5382\u8BC4\u4F30", train: "", fact: "\u4E8B-\u9A8C\u5382\u68C0\u67E5\u8868+\u73B0\u573A\u5F71\u50CF\u8BB0\u5F55[\u6E904.2.1.3]", model: "\u7406-\u9A8C\u5382\u8BC4\u5206\u6807\u51C6\uFF08\u8981\u7D20\u2461\u2467\uFF09L1", infer: "\u63A8-\u9A8C\u5382\u8BC4\u5206\u62A5\u544A[\u4EBA\u5DE5\u786E\u8BA4]", l5: "\u5B57\u6BB5(\u68C0\u67E5\u9879\u5F97\u5206)+Chunk(\u73B0\u573A\u5F71\u50CF\u5E27)+\u63A8\u7406\u5B9E\u4F8B(\u9A8C\u5382\u62A5\u544A)" },
  { l2: "4.2 \u91C7\u8D2D", a3: "\u4F9B\u5E94\u5546\u7EE9\u6548\u8BC4\u4EF7\u4E0E\u5B9A\u7EA7", train: "", fact: "\u4E8B-\u4EA4\u4ED8/\u8D28\u91CF/\u4EF7\u683C\u7EE9\u6548\u8868[\u6E904.2.1.4/4.2.1.5]", model: "\u7406-\u7EE9\u6548\u8BC4\u5206\u4E0E\u5B9A\u7EA7\u89C4\u5219\uFF08\u8981\u7D20\u2461\u2463\uFF09L1", infer: "\u63A8-\u7EE9\u6548\u7B49\u7EA7\u4E0E\u6574\u6539\u5EFA\u8BAE[\u4EBA\u5DE5\u786E\u8BA4]", l5: "\u5B57\u6BB5(\u7EE9\u6548\u6307\u6807\u503C)+\u5355\u6761\u8BED\u4E49(\u8BC4\u5206\u6743\u91CD\u53E5)+\u63A8\u7406\u5B9E\u4F8B(\u5B9A\u7EA7\u5355)" },
  { l2: "4.2 \u91C7\u8D2D", a3: "\u4F9B\u5E94\u5546\u8FDD\u7EA6\u7F5A\u6B3E\u5224\u5B9A", train: "", fact: "\u4E8B-\u8FDD\u7EA6/\u4EA4\u671F\u5EF6\u8BEF/\u8D28\u91CF\u4E8B\u6545\u8BB0\u5F55\u8868[\u6E904.2.1.8/4.3.4.11]", model: "\u7406-\u8FDD\u7EA6-\u7F5A\u6B3E\u88C1\u91CF\u89C4\u5219\uFF08\u8981\u7D20\u2463\u2465\uFF09L2 \u672C\u4F53[H1 \u6263\u6B3E\u7559\u4EBA+H3 \u7559\u75D5]", infer: "\u63A8-\u7F5A\u6B3E\u5224\u5B9A\u4E66[\u4EBA\u5DE5\u5BA1\u6279\u540E\u6267\u884C]", l5: "Triple(\u8FDD\u7EA6-\u7F5A\u6B3E\u6761\u6B3E)+\u5B57\u6BB5(\u8FDD\u7EA6\u4E8B\u4EF6)+\u63A8\u7406\u5B9E\u4F8B(\u7F5A\u6B3E\u5224\u5B9A\u4E66)" },
  { l2: "4.2 \u91C7\u8D2D", a3: "\u8BE2\u62A5\u8BAE\u4EF7\u4E0E\u6838\u4EF7", train: "", fact: "\u4E8B-\u62A5\u4EF7\u5355/\u6BD4\u4EF7\u8868+\u5386\u53F2\u6210\u4EA4\u4EF7 RAG[\u6E904.2.2.4/4.2.3.1]", model: "\u7406-\u8BAE\u4EF7\u7B56\u7565\u4E0E\u6838\u4EF7\u57FA\u51C6\u89C4\u5219\uFF08\u8981\u7D20\u2463\u2465\uFF09L2 \u672C\u4F53[H2\xB7\u4EF7\u683C\u5BA1\u6279\u6743\u9650\u5206\u7EA7]", infer: "\u63A8-\u76EE\u6807\u4EF7\u4E0E\u8BAE\u4EF7\u65B9\u6848[\u4EBA\u5DE5\u590D\u6838\u540E\u6267\u884C]", l5: "\u5B57\u6BB5(\u4EF7\u683C\u9879)+Chunk(\u62A5\u4EF7\u51FD\u5757)+\u63A8\u7406\u5B9E\u4F8B(\u6838\u4EF7\u5355)" },
  { l2: "4.2 \u91C7\u8D2D", a3: "\u91C7\u8D2D\u5408\u540C\u5BA1\u67E5", train: "", fact: "\u4E8B-\u5408\u540C\u6587\u672C RAG+\u8303\u672C\u5E93+\u4F9B\u5E94\u5546\u8D44\u4FE1 GraphRAG[\u6E904.2.1.7/4.2.2.6/4.2.3.2]", model: "\u7406-\u6761\u6B3E\u98CE\u9669\u5BA1\u67E5\u89C4\u5219\uFF08\u8981\u7D20\u2461\u2463\u2465\uFF09L2 \u672C\u4F53[H3\xB7\u5408\u540C\u5BA1\u8BA1]", infer: "\u63A8-\u5BA1\u67E5\u610F\u89C1\u4E0E\u98CE\u9669\u6E05\u5355[\u4EBA\u5DE5\u786E\u8BA4\u7559\u75D5]", l5: "Chunk(\u6761\u6B3E\u5757)+Triple(\u6761\u6B3E-\u98CE\u9669\u5173\u8054)+\u63A8\u7406\u5B9E\u4F8B(\u5BA1\u67E5\u5355)" },
  { l2: "4.2 \u91C7\u8D2D", a3: "BOM \u7F16\u5236\u4E0E\u5206\u89E3\u6821\u9A8C", train: "", fact: "\u4E8B-BOM \u8868+\u7269\u6599\u4E3B\u6570\u636E GraphRAG[\u6E904.2.2.2]", model: "\u7406-BOM \u5206\u89E3\u6821\u9A8C\u89C4\u5219\uFF08\u8981\u7D20\u2461\u2463\uFF09L1", infer: "\u63A8-BOM \u5DEE\u5F02\u4E0E\u7EA0\u9519\u5EFA\u8BAE[\u4EBA\u5DE5\u786E\u8BA4]", l5: "\u5B57\u6BB5(BOM \u884C\u9879\u76EE)+Triple(\u7269\u6599\u6784\u6210\u5173\u7CFB)+\u63A8\u7406\u5B9E\u4F8B(\u6821\u9A8C\u8BB0\u5F55)" },
  { l2: "4.2 \u91C7\u8D2D", a3: "MRP \u7269\u6599\u9700\u6C42\u6D4B\u7B97", train: "", fact: "\u4E8B-BOM/\u5E93\u5B58/\u5728\u9014/\u751F\u4EA7\u8BA1\u5212\u8868[\u6E904.2.2.1/4.4.1.3]", model: "\u7406-MRP \u6BDB\u51C0\u9700\u6C42\u8BA1\u7B97\u89C4\u5219\uFF08\u8981\u7D20\u2463\u2466\uFF09L1", infer: "\u63A8-\u7269\u6599\u9700\u6C42\u8BA1\u5212[\u4EBA\u5DE5\u786E\u8BA4]", l5: "\u5B57\u6BB5(\u7269\u6599\u9700\u6C42\u884C)+\u5355\u6761\u8BED\u4E49(\u8BA1\u7B97\u516C\u5F0F\u53E5)+\u63A8\u7406\u5B9E\u4F8B(MRP \u8BA1\u5212\u5355)" },
  { l2: "4.2 \u91C7\u8D2D", a3: "\u96C6\u4E2D\u91C7\u8D2D\u9700\u6C42\u8BC4\u5BA1", train: "", fact: "\u4E8B-\u5404\u54C1\u724C\u9700\u6C42\u5F52\u96C6\u8868+\u9700\u6C42\u8BF4\u660E\u6750\u6599 RAG[\u6E904.2.4.3/4.2.4.4]", model: "\u7406-\u9700\u6C42\u5408\u5E76\u8BC4\u5BA1\u63D0\u793A\u8BCD\uFF08\u8981\u7D20\u2460\u2467\uFF09L0", infer: "\u63A8-\u8BC4\u5BA1\u610F\u89C1[\u4F1A\u8BAE\u51B3\u7B56\xB7AI \u8F85\u52A9]", l5: "\u5B57\u6BB5(\u9700\u6C42\u9879)+Chunk(\u9700\u6C42\u8BF4\u660E\u4E66\u5757)+\u63A8\u7406\u5B9E\u4F8B(\u8BC4\u5BA1\u8BB0\u5F55)" },
  { l2: "4.2 \u91C7\u8D2D", a3: "\u62DB\u6295\u6807\u8BC4\u5BA1", train: "", fact: "\u4E8B-\u6295\u6807\u6807\u4E66 RAG+\u8BC4\u6807\u4EF7\u76EE\u8868[\u6E904.2.4.5]", model: "\u7406-\u8BC4\u6807\u89C4\u5219\uFF08\u8981\u7D20\u2461\u2463\u2465\uFF09L2 \u672C\u4F53[H3\xB7\u62DB\u91C7\u5408\u89C4\u7559\u75D5]", infer: "\u63A8-\u8BC4\u6807\u5F97\u5206\u4E0E\u6388\u6807\u63A8\u8350[\u8BC4\u59D4\u4F1A\u786E\u8BA4]", l5: "Chunk(\u6807\u4E66\u5757)+\u63A8\u7406\u5B9E\u4F8B(\u8BC4\u6807\u8BB0\u5F55)" },
  { l2: "4.3 \u91C7\u8D2D\u6267\u884C", a3: "\u5305\u88C5\u4E0E\u6807\u7B7E\u5408\u89C4\u8BBE\u8BA1", train: "", fact: "\u4E8B-\u56FD\u6807/\u4F01\u6807\u5168\u6587 RAG+\u5305\u88C5\u89C4\u683C\u8868[\u6E904.3.1.1/4.3.1.2]", model: "\u7406-\u5305\u88C5\u6807\u8BC6\u5408\u89C4\u89C4\u5219\uFF08\u8981\u7D20\u2461\u2463\uFF09L2 \u672C\u4F53[H3\xB7\u56FD\u6807\u5F3A\u5236]", infer: "\u63A8-\u5408\u89C4\u68C0\u6D4B\u610F\u89C1\u4E0E\u6539\u7248\u5EFA\u8BAE[\u4EBA\u5DE5\u786E\u8BA4]", l5: "Chunk(\u6807\u51C6\u6761\u6B3E\u5757)+\u63A8\u7406\u5B9E\u4F8B(\u5408\u89C4\u68C0\u6D4B\u5355)" },
  { l2: "4.3 \u91C7\u8D2D\u6267\u884C", a3: "\u91C7\u8D2D\u5206\u7BB1\u914D\u6BD4", train: "", fact: "\u4E8B-\u8BA2\u5355/\u7BB1\u89C4/\u914D\u7801\u5386\u53F2\u8868[\u6E904.3.1.3]", model: "\u7406-\u5206\u7BB1\u914D\u6BD4\u89C4\u5219\uFF08\u8981\u7D20\u2463\u2467\uFF09L1", infer: "\u63A8-\u5206\u7BB1\u914D\u6BD4\u65B9\u6848[\u4EBA\u5DE5\u786E\u8BA4]", l5: "\u5B57\u6BB5(\u7BB1\u89C4\u914D\u6BD4\u884C)+\u5355\u6761\u8BED\u4E49(\u914D\u6BD4\u89C4\u5219\u53E5)+\u63A8\u7406\u5B9E\u4F8B(\u5206\u7BB1\u5355)" },
  { l2: "4.3 \u91C7\u8D2D\u6267\u884C", a3: "\u8D27\u671F\u7BA1\u7406\u4E0E\u4EA4\u671F\u9884\u8B66", train: "", fact: "\u4E8B-\u8981\u8D27\u65E5\u671F/\u786E\u8BA4\u4EA4\u671F/\u8D27\u671F\u8C03\u6574\u8868[\u6E904.3.2.1-4.3.2.5/4.3.3.5]", model: "\u7406-\u8D27\u671F\u5206\u7EA7\u4E0E\u5BA1\u6279\u89C4\u5219\uFF08\u8981\u7D20\u2463\u2465\uFF09L2 \u672C\u4F53[H2\xB7\u8D27\u671F\u5BA1\u6279\u6743\u9650]", infer: "\u63A8-\u4EA4\u671F\u9884\u8B66\u4E0E\u8C03\u6574\u5EFA\u8BAE[\u4EBA\u5DE5\u590D\u6838\u540E\u6267\u884C]", l5: "\u5B57\u6BB5(\u4EA4\u671F\u91CC\u7A0B\u7891)+Triple(\u8D27\u671F-\u5BA1\u6279\u94FE)+\u63A8\u7406\u5B9E\u4F8B(\u9884\u8B66\u5355)" },
  { l2: "4.3 \u91C7\u8D2D\u6267\u884C", a3: "\u68C0\u6D4B\u6807\u51C6\u7BA1\u7406", train: "", fact: "\u4E8B-\u56FD\u6807/\u4F01\u6807\u68C0\u6D4B\u6807\u51C6\u5168\u6587 RAG[\u6E904.3.4.1]", model: "\u7406-\u68C0\u6D4B\u6807\u51C6\u672C\u4F53\uFF08\u8981\u7D20\u2460\u2461\u2462\uFF09L2 \u672C\u4F53[\u6807\u51C6\u4E92\u5F15\u6E90\xB7\u88AB 4-23/24/25 \u590D\u7528]", infer: "\u63A8-\u6807\u51C6\u9002\u7528\u6620\u5C04\u4E0E\u66F4\u65B0\u6BD4\u5BF9[\u7248\u672C\u53D7\u63A7]", l5: "Chunk(\u6807\u51C6\u5168\u6587\u5757)+Triple(\u6307\u6807-\u9650\u91CF\u503C)+\u5355\u6761\u8BED\u4E49(\u672F\u8BED\u5B9A\u4E49\u53E5)" },
  { l2: "4.3 \u91C7\u8D2D\u6267\u884C", a3: "\u8D28\u91CF\u68C0\u9A8C\u5224\u5B9A", train: "\u8BAD-\u75B5\u70B9\u56FE\u50CF\u5206\u7C7B\u8BAD\u7EC3\u96C6", fact: "\u4E8B-\u68C0\u9A8C\u8BB0\u5F55+\u75B5\u70B9\u56FE\u50CF+\u68C0\u6D4B\u6807\u51C6[\u6807\u51C6\u4E92\u5F15\u21924-22][\u6E904.3.4.3-.10/4.4.2.1/.8]", model: "\u7406-\u68C0\u9A8C\u5224\u5B9A\u89C4\u5219\uFF08\u8981\u7D20\u2463\u2465\uFF09L2 \u672C\u4F53[H1 \u653E\u884C\u7559\u4EBA+H3 \u5BA1\u8BA1]", infer: "\u63A8-\u5408\u683C\u5224\u5B9A/AQL \u62D2\u6536\u5EFA\u8BAE[\u4EBA\u5DE5\u653E\u884C]", l5: "\u5B57\u6BB5(\u68C0\u9A8C\u9879\u5B9E\u6D4B\u503C)+Triple(\u5224\u5B9A\u89C4\u5219)+\u63A8\u7406\u5B9E\u4F8B(\u68C0\u9A8C\u5355)" },
  { l2: "4.3 \u91C7\u8D2D\u6267\u884C", a3: "\u8D28\u91CF\u7A3D\u67E5", train: "", fact: "\u4E8B-\u5927\u8D27/\u9053\u5177\u7A3D\u67E5\u8BB0\u5F55+\u6574\u6539\u5386\u53F2\u8868+\u68C0\u6D4B\u6807\u51C6[\u6807\u51C6\u4E92\u5F15\u21924-22][\u6E904.3.4.8/4.3.4.13]", model: "\u7406-\u7A3D\u67E5\u8BC4\u7EA7\u89C4\u5219\uFF08\u8981\u7D20\u2463\u2465\uFF09L2 \u672C\u4F53[H3\xB7\u7A3D\u67E5\u7559\u75D5]", infer: "\u63A8-\u7A3D\u67E5\u7ED3\u8BBA\u4E0E\u6574\u6539\u5355[\u81EA\u52A8\u751F\u6210+\u62BD\u68C0]", l5: "\u5B57\u6BB5(\u7A3D\u67E5\u9879\u5F97\u5206)+\u63A8\u7406\u5B9E\u4F8B(\u7A3D\u67E5\u62A5\u544A)" },
  { l2: "4.3 \u91C7\u8D2D\u6267\u884C", a3: "\u4E0D\u5408\u683C\u539F\u56E0\u5206\u6790", train: "", fact: "\u4E8B-\u4E0D\u5408\u683C\u8BB0\u5F55+\u75B5\u70B9\u56FE\u50CF RAG+\u68C0\u6D4B\u6807\u51C6[\u6807\u51C6\u4E92\u5F15\u21924-22][\u6E904.3.4.2/4.3.4.12/4.4.3.7]", model: "\u7406-\u6839\u56E0\u5F52\u7EB3\u63D0\u793A\u8BCD\uFF08\u8981\u7D20\u2460\u2467\uFF09L0", infer: "\u63A8-\u6839\u56E0\u5206\u6790\u62A5\u544A[AI \u5EFA\u8BAE\xB7\u4EBA\u5DE5\u515C\u5E95]", l5: "Chunk(\u75B5\u70B9\u6848\u4F8B\u5757)+\u63A8\u7406\u5B9E\u4F8B(\u6839\u56E0\u62A5\u544A)" },
  { l2: "4.3 \u91C7\u8D2D\u6267\u884C", a3: "\u4E09\u5355\u5339\u914D\u4E0E\u7ED3\u7B97\u5BF9\u8D26", train: "", fact: "\u4E8B-\u8BA2\u5355/\u6536\u8D27/\u53D1\u7968\u4E09\u5355\u8868[\u6E904.3.3.8/4.5.1.2/4.5.2.6]", model: "\u7406-\u4E09\u5355\u5339\u914D\u4E0E\u5DEE\u5F02\u5904\u7406\u89C4\u5219\uFF08\u8981\u7D20\u2463\u2465\uFF09L2 \u672C\u4F53[H3\xB7\u8D22\u52A1\u5BA1\u8BA1]", infer: "\u63A8-\u5339\u914D\u7ED3\u679C\u4E0E\u5DEE\u5F02\u5F52\u56E0[\u5F02\u5E38\u9879\u4EBA\u5DE5\u5904\u7406]", l5: "\u5B57\u6BB5(\u4E09\u5355\u884C\u9879\u76EE)+Triple(\u5355\u636E\u52FE\u7A3D\u5173\u7CFB)+\u63A8\u7406\u5B9E\u4F8B(\u5BF9\u8D26\u5DEE\u5F02\u5355)" },
  { l2: "4.4 \u5236\u9020", a3: "\u8BA2\u5355\u5206\u5355", train: "", fact: "\u4E8B-\u8BA2\u5355/\u4EA7\u80FD/\u5DE5\u5382\u8D1F\u8377\u8868[\u6E904.4.1.5]", model: "\u7406-\u5206\u5355\u5206\u914D\u89C4\u5219\uFF08\u8981\u7D20\u2463\u2464\uFF09L2 \u672C\u4F53[H1\xB7\u5206\u5355\u6307\u4EE4\u7559\u4EBA]", infer: "\u63A8-\u5206\u5355\u65B9\u6848[\u4EBA\u5DE5\u653E\u884C\u540E\u4E0B\u8FBE]", l5: "\u5B57\u6BB5(\u5206\u5355\u884C\u9879\u76EE)+Triple(\u5DE5\u5382-\u8BA2\u5355\u5339\u914D)+\u63A8\u7406\u5B9E\u4F8B(\u5206\u5355\u6307\u4EE4)" },
  { l2: "4.4 \u5236\u9020", a3: "\u751F\u4EA7\u53D8\u66F4\u4E0E\u8865\u6599\u6838\u5B9A", train: "", fact: "\u4E8B-\u53D8\u66F4\u5355/\u8865\u6599\u5355/\u635F\u8017\u8BB0\u5F55\u8868[\u6E904.4.2.9/4.4.2.10]", model: "\u7406-\u53D8\u66F4\u5F71\u54CD\u4E0E\u8865\u6599\u6838\u5B9A\u89C4\u5219\uFF08\u8981\u7D20\u2463\u2465\uFF09L2 \u672C\u4F53[H2 \u5BA1\u6279\u6743\u9650+H3 \u7559\u75D5]", infer: "\u63A8-\u53D8\u66F4\u5F71\u54CD\u8BC4\u4F30\u4E0E\u8865\u6599\u91CF[\u4EBA\u5DE5\u5BA1\u6279]", l5: "\u5B57\u6BB5(\u53D8\u66F4/\u8865\u6599\u9879)+\u63A8\u7406\u5B9E\u4F8B(\u6838\u5B9A\u5355)" },
  { l2: "4.4 \u5236\u9020", a3: "\u8BBE\u5907\u9884\u6D4B\u6027\u7EF4\u62A4", train: "\u8BAD-\u8BBE\u5907\u4F20\u611F\u65F6\u5E8F\u4E0E\u6545\u969C\u6807\u7B7E\u8BAD\u7EC3\u96C6", fact: "\u4E8B-\u8BBE\u5907\u53F0\u8D26/\u7EF4\u4FDD\u8BB0\u5F55/\u4F20\u611F\u5668\u6D41[\u6E904.4.5.6/4.4.5.7]", model: "\u7406-\u7EF4\u62A4\u65F6\u673A\u5224\u5B9A\u89C4\u5219\uFF08\u8981\u7D20\u2463\u2467\uFF09L1", infer: "\u63A8-\u6545\u969C\u9884\u8B66\u4E0E\u7EF4\u4FDD\u5DE5\u5355\u5EFA\u8BAE[\u4EBA\u5DE5\u786E\u8BA4]", l5: "\u5B57\u6BB5(\u4F20\u611F\u65F6\u5E8F)+\u5355\u6761\u8BED\u4E49(\u5224\u5B9A\u9608\u503C\u53E5)+\u63A8\u7406\u5B9E\u4F8B(\u9884\u8B66\u5DE5\u5355)" },
  { l2: "4.5 \u4EA4\u4ED8", a3: "\u4ED3\u50A8\u50A8\u4F4D\u4E0E\u88C5\u8F7D\u4F18\u5316", train: "", fact: "\u4E8B-\u5E93\u4F4D/\u5E93\u5B58/\u8BA2\u5355\u6CE2\u6B21\u8868[\u6E904.5.1.4/4.5.1.7/4.5.1.9]", model: "\u7406-\u50A8\u4F4D\u5206\u914D\u4E0E\u88C5\u8F7D\u89C4\u5219\uFF08\u8981\u7D20\u2463\u2464\uFF09L1", infer: "\u63A8-\u50A8\u4F4D\u4E0E\u914D\u8F7D\u65B9\u6848[\u4EBA\u5DE5\u786E\u8BA4]", l5: "\u5B57\u6BB5(\u5E93\u4F4D/\u7BB1\u578B)+\u63A8\u7406\u5B9E\u4F8B(\u88C5\u8F7D\u5355)" },
  { l2: "4.5 \u4EA4\u4ED8", a3: "\u5E93\u5B58\u76D8\u70B9\u5DEE\u5F02\u5206\u6790", train: "", fact: "\u4E8B-\u76D8\u70B9\u5DEE\u5F02\u8868+\u5E93\u5B58\u6D41\u6C34[\u6E904.5.1.10]", model: "\u7406-\u5DEE\u5F02\u5F52\u56E0\u89C4\u5219\uFF08\u8981\u7D20\u2463\u2467\uFF09L1", infer: "\u63A8-\u5DEE\u5F02\u5F52\u56E0\u62A5\u544A[\u4EBA\u5DE5\u786E\u8BA4]", l5: "\u5B57\u6BB5(\u5DEE\u5F02\u884C)+\u5355\u6761\u8BED\u4E49(\u5F52\u56E0\u89C4\u5219\u53E5)+\u63A8\u7406\u5B9E\u4F8B(\u5DEE\u5F02\u62A5\u544A)" },
  { l2: "4.5 \u4EA4\u4ED8", a3: "\u7269\u6D41\u5728\u9014\u5F02\u5E38\u4E0E\u4EA4\u4ED8\u9A8C\u6536", train: "", fact: "\u4E8B-\u5728\u9014\u8F68\u8FF9/\u7B7E\u6536\u51ED\u8BC1\u5F71\u50CF RAG[\u6E904.5.2.1/4.5.2.2/4.5.2.5/4.5.2.7]", model: "\u7406-\u5F02\u5E38\u5206\u7EA7\u4E0E\u9A8C\u6536\u89C4\u5219\uFF08\u8981\u7D20\u2463\u2464\uFF09L1", infer: "\u63A8-\u5728\u9014\u5F02\u5E38\u9884\u8B66\u4E0E\u9A8C\u6536\u7ED3\u8BBA[\u4EBA\u5DE5\u62BD\u6838]", l5: "\u5B57\u6BB5(\u8F68\u8FF9\u70B9)+Chunk(\u7B7E\u6536\u51ED\u8BC1\u5757)+\u63A8\u7406\u5B9E\u4F8B(\u5F02\u5E38/\u9A8C\u6536\u5355)" },
  { l2: "5.1 \u54C1\u724C\u7BA1\u7406", a3: "\u54C1\u724C\u5065\u5EB7\u5EA6\u8BCA\u65AD\u4E0E\u54C1\u724C\u7B56\u7565\u751F\u6210\uFF08\u8F85\u52A9\uFF09", train: "\u8BAD\u7EC3\uFF1A\u54C1\u724C\u8BED\u6599SFT", fact: "\u4E8B\u5B9E\uFF1ARAG\u54C1\u724C\u8D44\u4EA7\u5E93\uFF08\u54C1\u724C\u624B\u518C/\u5386\u53F2campaign\uFF09+\u793E\u5A92\u58F0\u91CF\u6307\u6807\uFF08\u5F15\u7528\u5206\u6790\u4FA7\uFF09", model: "\u4E8B\u7406\uFF1A\u54C1\u724C\u8BCA\u65AD\u6846\u67B6L0\uFF08\u81EA\u7531Prompt\u8D77\u6B65\uFF09", infer: "\u63A8\u7406\uFF1A\u8BCA\u65AD\u62A5\u544A+\u7B56\u7565\u8349\u6848\u751F\u6210\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0\uFF08\u6218\u7565\u62CD\u677F\u7559\u4EBA\uFF09", l5: "Chunk+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.1 \u54C1\u724C\u7BA1\u7406", a3: "\u54C1\u724C\u5B9A\u4F4D\u611F\u77E5\u5206\u6790\uFF08\u6D88\u8D39\u8005\u5FC3\u667A\u8BED\u4E49\u56FE\u8C31\uFF09", train: "\u8BAD\u7EC3\uFF1A\u611F\u77E5\u8BED\u4E49\u62BD\u53D6SFT\uFF08\u8BC4\u8BBA\u2192\u5FC3\u667A\u6807\u7B7E\uFF09", fact: "\u4E8B\u5B9E\uFF1A\u793E\u5A92\u8206\u60C5+\u7535\u5546\u8BC4\u8BBA+\u6D88\u8D39\u8005\u8C03\u7814\u6587\u672C\uFF08RAG\uFF0C\u4E0E5.2-A01 N:M\uFF09", model: "\u4E8B\u7406\uFF1A\u5FC3\u667A\u611F\u77E5\u7EF4\u5EA6\u8BCD\u5178L1\uFF08\u672F\u8BED\uFF09", infer: "\u63A8\u7406\uFF1A\u5FC3\u667A\u56FE\u8C31\u62A5\u544A+\u5B9A\u4F4D\u8BC4\u5206\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0", l5: "Chunk+Triple+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.1 \u54C1\u724C\u7BA1\u7406", a3: "\u54C1\u724C\u89C6\u89C9\u5408\u89C4\u68C0\u6D4B\uFF08VI \u89C4\u8303\u7B26\u5408\u6027\uFF09", train: "\u8BAD\u7EC3\uFF1A\u56FE\u50CF\u8FDD\u89C4\u68C0\u6D4BSFT", fact: "\u4E8B\u5B9E\uFF1ARAG\u54C1\u724CVI\u89C4\u8303\u5E93+\u95E8\u5E97\u7269\u6599/\u5DE1\u5E97\u56FE\u50CF\u5E93", model: "\u4E8B\u7406\uFF1AVI\u89C4\u8303\u89C4\u5219L1\uFF08\u8272\u5DEE/\u5B57\u4F53/Logo\u4F7F\u7528\u9608\u503C\uFF09", infer: "\u63A8\u7406\uFF1A\u5408\u89C4\u5224\u5B9A+\u8FDD\u89C4\u9884\u8B66\uFF0C\u8FDD\u89C4\u9879\u9010\u9879\u786E\u8BA4", l5: "Chunk+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.1 \u54C1\u724C\u7BA1\u7406", a3: "\u54C1\u724C\u4F20\u64AD\u5185\u5BB9\u751F\u6210\u4E0E\u58F0\u91CF\u6548\u679C\u8BC4\u4F30", train: "\u8BAD\u7EC3\uFF1A\u54C1\u724C\u8BED\u8C03\u6587\u6848SFT", fact: "\u4E8B\u5B9E\uFF1ARAG\u54C1\u724C\u5185\u5BB9\u5E93\uFF08\u5386\u53F2\u4F20\u64AD\u7D20\u6750\uFF09+\u793E\u5A92\u58F0\u91CF\u6307\u6807\uFF08\u5206\u6790\u4FA7\uFF09", model: "\u4E8B\u7406\uFF1A\u4F20\u64AD\u53D9\u4E8B\u6846\u67B6L1\uFF08\u6D41\u7A0B\uFF09", infer: "\u63A8\u7406\uFF1A\u4F20\u64AD\u5185\u5BB9\u751F\u6210+\u58F0\u91CF\u8BC4\u4F30\u62A5\u544A\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0", l5: "Chunk+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.2 \u5E02\u573A\u4E0E\u7528\u6237\u6D1E\u5BDF", a3: "\u8206\u60C5\u76D1\u6D4B\u4E0E\u5371\u673A\u9884\u8B66 \u2605", train: "\u8BAD\u7EC3\uFF1A\u60C5\u611F/\u5371\u673A\u5206\u7C7BSFT", fact: "\u4E8B\u5B9E\uFF1A\u793E\u5A92\u8206\u60C5\u6D41+\u5BA2\u670D\u6295\u8BC9\u6587\u672C\uFF08RAG+\u60C5\u611F\u6307\u6807\uFF0CN:M\u5171\u4EAB\uFF09", model: "\u4E8B\u7406\uFF1A\u8206\u60C5\u5206\u7EA7\u4E0E\u9884\u8B66\u9608\u503C\u89C4\u5219L1", infer: "\u63A8\u7406\uFF1A\u5371\u673A\u5206\u7EA7\u9884\u8B66+\u8206\u60C5\u62A5\u544A\uFF0C\u9884\u8B66\u7C7B\u9010\u9879\u786E\u8BA4\uFF08\u5371\u673A\u5904\u7F6E\u4EBA\u5DE5\uFF09", l5: "Chunk+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.2 \u5E02\u573A\u4E0E\u7528\u6237\u6D1E\u5BDF", a3: "\u7ADE\u54C1\u52A8\u6001\u60C5\u62A5\u5206\u6790\uFF08\u8425\u9500\u5411\uFF09", train: "\u8BAD\u7EC3\uFF1A\u8425\u9500\u52A8\u6001\u5206\u7C7BSFT", fact: "\u4E8B\u5B9E\uFF1ARAG\u7ADE\u54C1\u8425\u9500\u52A8\u6001\u5E93\uFF08campaign/\u4EF7\u683C/\u58F0\u91CF\uFF0C\u4E0E2.2-A03\u540C\u6E90N:M\uFF09", model: "\u4E8B\u7406\uFF1A\u7ADE\u54C1\u76D1\u6D4B\u6E05\u5355\u672F\u8BEDL1", infer: "\u63A8\u7406\uFF1A\u60C5\u62A5\u7B80\u62A5+\u5F02\u52A8\u9884\u8B66\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0", l5: "Chunk+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.2 \u5E02\u573A\u4E0E\u7528\u6237\u6D1E\u5BDF", a3: "\u5E02\u573A\u89C4\u6A21\u4E0E\u884C\u4E1A\u8D8B\u52BF\u9884\u6D4B", train: "", fact: "\u4E8B\u5B9E\uFF1ARAG\u884C\u4E1A\u62A5\u544A\u5E93\uFF08\u5916\u90E8\u7814\u7A76\uFF09+\u96F6\u552E\u884C\u4E1A\u6570\u636E\uFF08\u5F15\u7528\u5206\u6790\u4FA7\uFF09", model: "\u4E8B\u7406\uFF1A\u5E02\u573A\u6D4B\u7B97\u6846\u67B6L0\uFF08Prompt\u6A21\u677F\uFF09", infer: "\u63A8\u7406\uFF1A\u89C4\u6A21\u9884\u6D4B+\u8D8B\u52BF\u62A5\u544A\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0\uFF08L0\u8F85\u52A9\u4E0D\u5217\u8BAD\u7EC3\uFF09", l5: "Chunk+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.2 \u5E02\u573A\u4E0E\u7528\u6237\u6D1E\u5BDF", a3: "\u7528\u6237\u5206\u7FA4\u4E0E\u6807\u7B7E\u4F53\u7CFB\u7BA1\u7406 \u2605", train: "\u8BAD\u7EC3\uFF1A\u5206\u7FA4embedding+\u6807\u7B7E\u63A8\u65ADSFT", fact: "\u4E8B\u5B9E\uFF1A\u4F1A\u5458\u4E3B\u6570\u636E+\u4EA4\u6613\u884C\u4E3A\u8868+\u6807\u7B7E\u8868\uFF08N:M\u5171\u4EAB\u4F5C\u4E1A/\u5206\u6790\u4FA7\uFF09", model: "\u4E8B\u7406\uFF1A\u6807\u7B7E\u4F53\u7CFB\u672C\u4F53L2\uFF08\u672F\u8BED+PIPL\u540C\u610F/\u62D2\u7EDD\u6743\u6743\u9650\u8BED\u4E49\uFF09", infer: "\u63A8\u7406\uFF1A\u5206\u7FA4\u5206\u7C7B+\u753B\u50CF\u8BC4\u5206\uFF0C\u9010\u9879\u786E\u8BA4\uFF08H2\u5F31\u4E2A\u4F53\u7EA7\u753B\u50CF\u53EF\u62D2\u7559\u75D5\uFF09", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.2 \u5E02\u573A\u4E0E\u7528\u6237\u6D1E\u5BDF", a3: "\u7528\u6237\u753B\u50CF\u4E0E\u9700\u6C42\u6D1E\u5BDF\u751F\u6210", train: "\u8BAD\u7EC3\uFF1A\u6807\u7B7E\u2192\u9700\u6C42\u6D1E\u5BDFCOT", fact: "\u4E8B\u5B9E\uFF1A\u4F1A\u5458\u4E3B\u6570\u636E+\u6807\u7B7E\uFF08\u6D88\u8D395.2-A04\u4EA7\u51FA\uFF09+\u793E\u5A92/\u8BC4\u8BBARAG\uFF08N:M\uFF09", model: "\u4E8B\u7406\uFF1A\u753B\u50CF\u7EF4\u5EA6\u6A21\u677FL1\uFF08\u6D41\u7A0B\uFF09", infer: "\u63A8\u7406\uFF1A\u753B\u50CF\u62A5\u544A\u751F\u6210\uFF08\u805A\u5408\u7EA7\uFF09\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0", l5: "\u5B57\u6BB5+Chunk+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.2 \u5E02\u573A\u4E0E\u7528\u6237\u6D1E\u5BDF", a3: "\u7528\u6237\u6EE1\u610F\u5EA6\u4E0E NPS \u5F52\u56E0\u5206\u6790", train: "\u8BAD\u7EC3\uFF1ANPS\u9A71\u52A8\u56E0\u7D20\u5F52\u56E0COT", fact: "\u4E8B\u5B9E\uFF1ANPS\u8C03\u7814\u6570\u636E+\u5BA2\u670D\u5DE5\u5355\u6587\u672C+\u7535\u5546\u8BC4\u8BBA\uFF08RAG\uFF09", model: "\u4E8B\u7406\uFF1ANPS\u5F52\u56E0\u7EF4\u5EA6\u6846\u67B6L1\uFF08\u89C4\u5219\uFF09", infer: "\u63A8\u7406\uFF1A\u5F52\u56E0\u62A5\u544A+\u6EE1\u610F\u5EA6\u8BC4\u5206\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0", l5: "Chunk+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.3 \u8425\u9500\u4F01\u5212", a3: "\u5E74\u5EA6\u8425\u9500\u89C4\u5212\u8F85\u52A9\u751F\u6210\uFF08\u76EE\u6807\u5206\u89E3\u4E0E\u9884\u7B97\u603B\u76D8\uFF0C\u8F85\u52A9\uFF09", train: "", fact: "\u4E8B\u5B9E\uFF1A\u8425\u9500\u6295\u653E\u5386\u53F2\u8868+\u9500\u552E\u76EE\u6807\uFF08\u5F151.1-A03\u4EA7\u51FA\uFF09+RAG\u5F80\u5E74\u89C4\u5212", model: "\u4E8B\u7406\uFF1A\u89C4\u5212\u6846\u67B6L0\uFF08Prompt\u6A21\u677F\uFF09", infer: "\u63A8\u7406\uFF1A\u89C4\u5212\u8349\u6848\u751F\u6210\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0\uFF08\u89C4\u5212\u5B9A\u7A3F\u7559\u4EBA\uFF0C\u4E0D\u5217\u8BAD\u7EC3\uFF09", l5: "\u5B57\u6BB5+Chunk+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.3 \u8425\u9500\u4F01\u5212", a3: "\u8425\u9500\u65E5\u5386\u4E0E\u8282\u70B9\u8282\u594F\u63A8\u8350", train: "", fact: "\u4E8B\u5B9E\uFF1A\u5386\u53F2\u6D3B\u52A8\u6295\u653E\u8868+\u5E73\u53F0\u5927\u4FC3\u65E5\u5386+\u9500\u552E\u5B63\u8282\u66F2\u7EBF\uFF08N:M\u5F15\u7528\u5206\u6790\u4FA7\uFF09", model: "\u4E8B\u7406\uFF1A\u65E5\u5386\u7F16\u6392\u6D41\u7A0BL1", infer: "\u63A8\u7406\uFF1A\u65E5\u5386\u6392\u671F\u63A8\u8350\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0\uFF08\u89C4\u5219\u63A8\u8350\u4E0D\u5217\u8BAD\u7EC3\uFF09", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.3 \u8425\u9500\u4F01\u5212", a3: "\u8425\u9500\u7EC4\u5408\u7B56\u7565\u4EFF\u771F\u4E0E\u4F18\u5316\uFF08\u6E20\u9053\xD7\u6D3B\u52A8\xD7\u4EF7\u683C\u5E26\uFF09", train: "\u8BAD\u7EC3\uFF1A\u7EC4\u5408\u2192ROI\u4F18\u5316COT", fact: "\u4E8B\u5B9E\uFF1A\u8425\u9500\u6295\u653E\u8868+POS\u6D3B\u52A8\u671F\u5BF9\u7167+\u6E20\u9053\u6210\u672C\u8868\uFF08N:M\uFF09", model: "\u4E8B\u7406\uFF1A\u7EC4\u5408\u4EFF\u771F\u7EA6\u675F\u89C4\u5219L1", infer: "\u63A8\u7406\uFF1A\u7EC4\u5408\u65B9\u6848\u63A8\u8350+\u4EFF\u771F\u62A5\u544A\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.4 \u6574\u5408\u8425\u9500", a3: "\u8425\u9500\u5168\u6848\u667A\u80FD\u7B56\u5212\uFF08\u65B9\u6848\u751F\u6210\uFF0C\u8F85\u52A9\uFF09", train: "\u8BAD\u7EC3\uFF1A\u4F18\u79C0\u6848\u4F8B\u7B56\u5212SFT", fact: "\u4E8B\u5B9E\uFF1ARAG\u6848\u4F8B\u5E93\uFF08\u5386\u53F2\u5168\u6848+\u884C\u4E1A\u6848\u4F8B\uFF09+\u4EA7\u54C1\u7D20\u6750\u5E93", model: "\u4E8B\u7406\uFF1A\u5168\u6848\u7B56\u5212\u6846\u67B6L1\uFF08\u6D41\u7A0B29\u53E5\u8BDD\uFF09", infer: "\u63A8\u7406\uFF1A\u5168\u6848\u65B9\u6848\u751F\u6210\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0\uFF08\u65B9\u6848\u91C7\u7EB3\u7559\u4EBA\uFF09", l5: "Chunk+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.4 \u6574\u5408\u8425\u9500", a3: "\u8425\u9500\u9879\u76EE\u6267\u884C\u98CE\u9669\u9884\u8B66\uFF08\u8FDB\u5EA6/\u8D39\u7528\u504F\u5DEE\uFF09", train: "", fact: "\u4E8B\u5B9E\uFF1A\u9879\u76EE\u8FDB\u5EA6/\u8D39\u7528\u53F0\u8D26\uFF08\u4F5C\u4E1A\u4FA7PMO\uFF09+\u9884\u7B97\u5B9E\u9645\u5BF9\u6BD4\u8868", model: "\u4E8B\u7406\uFF1A\u504F\u5DEE\u9608\u503C\u9884\u8B66\u89C4\u5219L1", infer: "\u63A8\u7406\uFF1A\u8FDB\u5EA6/\u8D39\u7528\u504F\u5DEE\u9884\u8B66\uFF0C\u9884\u8B66\u7C7B\u9010\u9879\u786E\u8BA4\uFF08\u4E0D\u5217\u8BAD\u7EC3\uFF09", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.4 \u6574\u5408\u8425\u9500", a3: "\u8DE8\u6E20\u9053\u6D3B\u52A8\u6392\u671F\u4E0E\u8D44\u6E90\u51B2\u7A81\u68C0\u6D4B", train: "", fact: "\u4E8B\u5B9E\uFF1A\u8425\u9500\u65E5\u5386\u8868+\u6E20\u9053\u8D44\u6E90\u6392\u671F\u8868+\u95E8\u5E97\u6863\u671F\uFF08\u5F152.3-A02\uFF0CN:M\uFF09", model: "\u4E8B\u7406\uFF1A\u8D44\u6E90\u4E92\u65A5\u6392\u671F\u89C4\u5219L1", infer: "\u63A8\u7406\uFF1A\u51B2\u7A81\u5224\u5B9A+\u9519\u5CF0\u63A8\u8350\uFF0C\u51B2\u7A81\u9879\u9010\u9879\u786E\u8BA4\uFF08\u4E0D\u5217\u8BAD\u7EC3\uFF09", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.4 \u6574\u5408\u8425\u9500", a3: "\u8425\u9500\u590D\u76D8\u5F52\u56E0\u62A5\u544A\u751F\u6210", train: "\u8BAD\u7EC3\uFF1A\u6D3B\u52A8\u6548\u679C\u5F52\u56E0COT", fact: "\u4E8B\u5B9E\uFF1A\u8425\u9500\u6295\u653E\u8868+POS\u6D3B\u52A8\u524D\u540E\u5BF9\u7167+GMV\u6307\u6807\uFF08N:M\u5F15\u7528\u5206\u6790\u4FA7\uFF09", model: "\u4E8B\u7406\uFF1A\u590D\u76D8\u6846\u67B6\u6A21\u677FL1\uFF08\u6D41\u7A0B\uFF09", infer: "\u63A8\u7406\uFF1A\u590D\u76D8\u5F52\u56E0\u62A5\u544A\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0", l5: "\u5B57\u6BB5+Chunk+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.5 \u5185\u5BB9\u8425\u9500", a3: "AIGC \u7D20\u6750\u5DE5\u5382\uFF08\u56FE\u6587/\u77ED\u89C6\u9891\u811A\u672C/\u8BE6\u60C5\u9875\u6279\u91CF\u751F\u6210\uFF09\u2605", train: "\u8BAD\u7EC3\uFF1A\u54C1\u724C\u98CE\u683CLoRA+\u7D20\u6750\u8D5B\u9A6CRL", fact: "\u4E8B\u5B9E\uFF1ARAG\u54C1\u724C\u7D20\u6750\u5E93\uFF08VI/\u4EA7\u54C1\u56FE/FAB\u5356\u70B9\uFF09+\u5546\u54C1\u4E3B\u6570\u636E\uFF08N:M\uFF09", model: "\u4E8B\u7406\uFF1A\u7D20\u6750\u751F\u4EA7SOP L1\uFF08\u6D41\u7A0B\uFF1B\u53D1\u5E03\u95F8\u95E8\u5916\u63025.5-A02\uFF09", infer: "\u63A8\u7406\uFF1A\u7D20\u6750\u6279\u91CF\u751F\u6210\uFF0C\u9010\u9879\u786E\u8BA4\uFF08H2\u53D1\u5E03\u524D\u4EBA\u5BA1\u7559\u75D5\uFF09", l5: "Chunk+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.5 \u5185\u5BB9\u8425\u9500", a3: "\u8425\u9500\u5185\u5BB9\u5408\u89C4\u68C0\u6D4B\uFF08\u5E7F\u544A\u6CD5/\u6781\u9650\u8BCD/\u77E5\u8BC6\u4EA7\u6743\uFF09", train: "\u8BAD\u7EC3\uFF1A\u8FDD\u89C4\u6837\u672C\u68C0\u6D4BSFT", fact: "\u4E8B\u5B9E\uFF1ARAG\u6CD5\u89C4\u5E93\uFF08\u5E7F\u544A\u6CD5/\u6781\u9650\u8BCD/\u77E5\u8BC6\u4EA7\u6743\u5224\u4F8B\uFF09", model: "\u4E8B\u7406\uFF1A\u5408\u89C4\u5224\u5B9A\u672C\u4F53L2\uFF08\u89C4\u5219+\u53D1\u5E03\u95E8\u7981\u4EBA\u5BA1\u7559\u75D5\u6743\u9650\uFF09", infer: "\u63A8\u7406\uFF1A\u5408\u89C4/\u8FDD\u89C4\u5224\u5B9A+\u9884\u8B66\uFF0C\u9010\u9879\u786E\u8BA4\uFF08H2\u53D1\u5E03\u524D\u5F3A\u5236\u4EBA\u5BA1\uFF09", l5: "Chunk+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.5 \u5185\u5BB9\u8425\u9500", a3: "\u8FBE\u4EBA\u667A\u80FD\u7B5B\u9009\u4E0E\u6295\u653E\u5339\u914D", train: "\u8BAD\u7EC3\uFF1A\u54C1\u724C\xD7\u8FBE\u4EBA\u5339\u914DCOT", fact: "\u4E8B\u5B9E\uFF1ARAG\u8FBE\u4EBA\u5E93\uFF08\u7C89\u4E1D\u753B\u50CF/\u62A5\u4EF7/\u5386\u53F2\u6548\u679C\uFF09+\u54C1\u724C\u4EBA\u7FA4\u5305\uFF08\u5F155.2-A04\uFF09", model: "\u4E8B\u7406\uFF1A\u8C03\u6027/\u4EBA\u7FA4\u5339\u914D\u89C4\u5219L1", infer: "\u63A8\u7406\uFF1A\u8FBE\u4EBA\u6392\u5E8F\u63A8\u8350\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0", l5: "Chunk+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.5 \u5185\u5BB9\u8425\u9500", a3: "\u8FBE\u4EBA\u6295\u653E\u6548\u679C\u5F52\u56E0\u4E0E\u865A\u5047\u6570\u636E\u8BC6\u522B\uFF08\u5237\u91CF/\u6C34\u519B\u68C0\u6D4B\uFF09", train: "\u8BAD\u7EC3\uFF1A\u865A\u5047\u4E92\u52A8\u53CD\u4F5C\u5F0ASFT", fact: "\u4E8B\u5B9E\uFF1A\u8FBE\u4EBA\u6295\u653E\u6D88\u8017/\u4E92\u52A8/\u8F6C\u5316\u6570\u636E+\u793E\u5A92\u4E92\u52A8\u6D41\uFF08N:M\uFF09", model: "\u4E8B\u7406\uFF1A\u5237\u91CF\u5F02\u5E38\u6A21\u5F0F\u9608\u503C\u89C4\u5219L1", infer: "\u63A8\u7406\uFF1A\u5237\u91CF\u5224\u5B9A+\u6548\u679C\u5F52\u56E0\u62A5\u544A\uFF0C\u5224\u5B9A\u7C7B\u9010\u9879\u786E\u8BA4", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.6 \u6570\u5B57\u8425\u9500\u4E0E\u5A92\u4ECB\u6295\u653E", a3: "\u5A92\u4ECB\u7EC4\u5408\u7B56\u7565\u4E0E\u9884\u7B97\u5206\u914D\u4F18\u5316\uFF08MMM\uFF09", train: "\u8BAD\u7EC3\uFF1AMMM\u8BA1\u91CF\u56DE\u5F52/COT\u6570\u636E\u96C6", fact: "\u4E8B\u5B9E\uFF1A\u5206\u6E20\u9053\u6295\u653E\u6D88\u8017+POS\u9500\u552E+\u5B8F\u89C2\u53D8\u91CF\uFF08N:M\u5F15\u7528\u5206\u6790\u4FA7\uFF09", model: "\u4E8B\u7406\uFF1AMMM\u8D21\u732E\u5206\u89E3\u53E3\u5F84\u89C4\u5219L1", infer: "\u63A8\u7406\uFF1A\u9884\u7B97\u5206\u914D\u63A8\u8350+\u5F52\u56E0\u62A5\u544A\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0\uFF08\u9884\u7B97\u751F\u6548\u8D701.1\uFF09", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.6 \u6570\u5B57\u8425\u9500\u4E0E\u5A92\u4ECB\u6295\u653E", a3: "\u6295\u653E\u53D7\u4F17\u7B56\u7565\u4E0E\u4EBA\u7FA4\u5305\u63A8\u8350", train: "\u8BAD\u7EC3\uFF1Alookalike\u4EBA\u7FA4\u6269\u5C55embedding", fact: "\u4E8B\u5B9E\uFF1A\u4F1A\u5458\u6807\u7B7E+\u6295\u653E\u5E73\u53F0\u4EBA\u7FA4\u6570\u636E\uFF08N:M\u4E0E5.2-A04\u5171\u4EAB\uFF09", model: "\u4E8B\u7406\uFF1A\u4EBA\u7FA4\u5305\u7EC4\u5408\u7B56\u7565\u89C4\u5219L1", infer: "\u63A8\u7406\uFF1A\u4EBA\u7FA4\u5305\u63A8\u8350\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0\uFF08\u4E2A\u4F53\u7EA7\u7EA2\u7EBF\u5F525.2-A04\uFF09", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.6 \u6570\u5B57\u8425\u9500\u4E0E\u5A92\u4ECB\u6295\u653E", a3: "\u5E7F\u544A\u521B\u610F\u751F\u6210\uFF08AIGC \u7D20\u6750\u8D5B\u9A6C\uFF09", train: "\u8BAD\u7EC3\uFF1A\u521B\u610F\u751F\u6210LoRA+CTR\u504F\u597DRL", fact: "\u4E8B\u5B9E\uFF1ARAG\u9AD8\u8F6C\u5316\u521B\u610F\u7D20\u6750\u5E93+\u4EA7\u54C1FAB\uFF08N:M\u5171\u4EAB\u7D20\u6750\u5E93\uFF09", model: "\u4E8B\u7406\uFF1A\u751F\u6210-\u8D5B\u9A6C-\u4F18\u9009\u6D41\u7A0BL1", infer: "\u63A8\u7406\uFF1A\u521B\u610F\u53D8\u4F53\u751F\u6210\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0\uFF08\u53D1\u5E03\u5408\u89C4\u7ECF5.5-A02\uFF09", l5: "Chunk+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.6 \u6570\u5B57\u8425\u9500\u4E0E\u5A92\u4ECB\u6295\u653E", a3: "\u521B\u610F\u6548\u679C\u9884\u6D4B\u4E0E\u7D20\u6750\u4F18\u9009\uFF08CTR/CVR \u9884\u4F30\uFF09", train: "\u8BAD\u7EC3\uFF1ACTR/CVR\u9884\u4F30SFT", fact: "\u4E8B\u5B9E\uFF1A\u7D20\u6750\u7279\u5F81+\u6295\u653ECTR/CVR\u56DE\u6D41\u6570\u636E\uFF08\u4F5C\u4E1A\u4FA7\u56DE\u6D41\uFF09", model: "\u4E8B\u7406\uFF1A\u8D5B\u9A6C\u664B\u7EA7\u9608\u503C\u89C4\u5219L1", infer: "\u63A8\u7406\uFF1A\u7D20\u6750\u8BC4\u5206+\u4F18\u9009\u63A8\u8350\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.6 \u6570\u5B57\u8425\u9500\u4E0E\u5A92\u4ECB\u6295\u653E", a3: "\u6295\u653E\u667A\u80FD\u51FA\u4EF7\u4E0E\u81EA\u52A8\u8C03\u4EF7 \u2605", train: "\u8BAD\u7EC3\uFF1A\u51FA\u4EF7RL\u6570\u636E\u96C6\uFF08\u7ADE\u4EF7\u73AF\u5883\u53CD\u9988\uFF09", fact: "\u4E8B\u5B9E\uFF1A\u6295\u653E\u7ADE\u4EF7/\u6D88\u8017/\u6548\u679C\u5B9E\u65F6\u6D41\u6C34+\u7B56\u7565\u5305\u7EDC\u914D\u7F6E\u8868", model: "\u4E8B\u7406\uFF1A\u51FA\u4EF7\u7B56\u7565\u672C\u4F53L2\uFF08\u89C4\u5219+\u5305\u7EDC\u8FB9\u754C/\u8D85\u754C\u7194\u65AD\u6743\u9650\uFF09", infer: "\u63A8\u7406\uFF1A\u8C03\u4EF7\u6307\u4EE4+\u8D85\u754C\u9884\u8B66\uFF0C\u5305\u7EDC\u5185\u81EA\u52A8\u3001\u8D85\u754C\u9010\u9879\u4EBA\u5BA1\uFF08H1\u5F3A\u6267\u884C\u7559\u4EBA\uFF09", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.6 \u6570\u5B57\u8425\u9500\u4E0E\u5A92\u4ECB\u6295\u653E", a3: "\u6295\u653E\u5F02\u5E38\u68C0\u6D4B\u4E0E\u6D41\u91CF\u53CD\u4F5C\u5F0A\uFF08\u6D88\u8017\u5F02\u5E38/\u6548\u679C\u52A3\u5316\uFF09", train: "\u8BAD\u7EC3\uFF1A\u4F5C\u5F0A\u6D41\u91CF\u68C0\u6D4BSFT", fact: "\u4E8B\u5B9E\uFF1A\u6295\u653E\u6D41\u6C34\u660E\u7EC6+\u70B9\u51FB/\u8F6C\u5316\u65E5\u5FD7\uFF08\u4F5C\u4E1A\u4FA7\u56DE\u6D41\uFF09", model: "\u4E8B\u7406\uFF1A\u5F02\u5E38\u6A21\u5F0F\u68C0\u6D4B\u9608\u503C\u89C4\u5219L1", infer: "\u63A8\u7406\uFF1A\u5F02\u5E38\u9884\u8B66+\u53CD\u4F5C\u5F0A\u5224\u5B9A\uFF0C\u9884\u8B66\u7C7B\u9010\u9879\u786E\u8BA4", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.7 \u79C1\u57DF\u8425\u9500\u4E0E\u7528\u6237\u8FD0\u8425", a3: "\u79C1\u57DF\u7528\u6237\u65C5\u7A0B\u4E0E\u81EA\u52A8\u5316\u89E6\u8FBE\u7F16\u6392", train: "\u8BAD\u7EC3\uFF1A\u89E6\u8FBE\u65F6\u673ACOT\uFF08\u884C\u4E3A\u2192\u52A8\u4F5C\uFF09", fact: "\u4E8B\u5B9E\uFF1A\u4F1A\u5458\u4E3B\u6570\u636E+\u4F01\u5FAE/\u5C0F\u7A0B\u5E8F\u884C\u4E3A\u4E8B\u4EF6\u8868+\u65C5\u7A0B\u914D\u7F6E\uFF08N:M\uFF09", model: "\u4E8B\u7406\uFF1A\u65C5\u7A0B\u7F16\u6392\u672C\u4F53L2\uFF08\u6D41\u7A0B+\u89E6\u8FBE\u5BA1\u6279/\u9891\u63A7/\u9000\u8BA2\u6743\u9650\u8BED\u4E49\uFF09", infer: "\u63A8\u7406\uFF1A\u89E6\u8FBE\u6279\u6B21\u63A8\u8350+\u7F16\u6392\u6307\u4EE4\uFF0C\u6279\u6B21\u7EA7\u4EBA\u5DE5\u5BA1\u6279\uFF08H1\uFF0CPIPL\u6700\u5C0F\u5FC5\u8981\uFF09", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.7 \u79C1\u57DF\u8425\u9500\u4E0E\u7528\u6237\u8FD0\u8425", a3: "\u793E\u7FA4\u8FD0\u8425\u5185\u5BB9\u52A9\u624B\uFF08\u8F85\u52A9\u578B\u53EF\u6807\uFF09", train: "\u8BAD\u7EC3\uFF1A\u793E\u7FA4\u8BED\u8C03\u8F7B\u91CFSFT", fact: "\u4E8B\u5B9E\uFF1ARAG\u793E\u7FA4FAQ\u5E93+\u54C1\u724C\u7D20\u6750\uFF08N:M\u5171\u4EAB5.5-A01\uFF09", model: "\u4E8B\u7406\uFF1A\u793E\u7FA4\u8BDD\u672F\u6846\u67B6L0\uFF08Prompt\u6A21\u677F\uFF09", infer: "\u63A8\u7406\uFF1A\u5185\u5BB9/\u7B54\u7591\u8349\u7A3F\u751F\u6210\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0", l5: "Chunk+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.7 \u79C1\u57DF\u8425\u9500\u4E0E\u7528\u6237\u8FD0\u8425", a3: "\u4F1A\u5458\u5206\u5C42\u4E0E\u6743\u76CA\u667A\u80FD\u63A8\u8350", train: "\u8BAD\u7EC3\uFF1A\u6743\u76CAuplift\u5339\u914DCOT", fact: "\u4E8B\u5B9E\uFF1A\u4F1A\u5458\u4E3B\u6570\u636E+\u79EF\u5206/\u6D88\u8D39\u8868+\u6743\u76CA\u6210\u672C\u8868\uFF08N:M\uFF09", model: "\u4E8B\u7406\uFF1A\u5206\u5C42\u6743\u76CA\u672C\u4F53L2\uFF08\u89C4\u5219+PIPL\u4E2A\u4F53\u7EA7\u51B3\u7B56\u6743\u9650\u8BED\u4E49\uFF09", infer: "\u63A8\u7406\uFF1A\u6743\u76CA\u63A8\u8350\uFF0C\u9010\u9879\u786E\u8BA4\uFF08H2\u5F31\u4E2A\u4F53\u7EA7\u51B3\u7B56\u7559\u75D5\uFF09", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.7 \u79C1\u57DF\u8425\u9500\u4E0E\u7528\u6237\u8FD0\u8425", a3: "\u7528\u6237\u6D41\u5931\u9884\u8B66\u4E0E\u53EC\u56DE\u7B56\u7565", train: "\u8BAD\u7EC3\uFF1A\u6D41\u5931\u9884\u6D4BSFT", fact: "\u4E8B\u5B9E\uFF1A\u4F1A\u5458\u6D3B\u8DC3/\u590D\u8D2D\u5468\u671F\u884C\u4E3A\u8868+\u4EA4\u6613\u8868+\u53EC\u56DE\u54CD\u5E94\u5386\u53F2\uFF08N:M\uFF09", model: "\u4E8B\u7406\uFF1A\u6D41\u5931\u9608\u503C\u4E0E\u53EC\u56DE\u7B56\u7565\u672C\u4F53L2\uFF08\u89C4\u5219+PIPL\u540D\u5355\u6743\u9650\uFF09", infer: "\u63A8\u7406\uFF1A\u6D41\u5931\u8BC4\u5206\u9884\u8B66+\u53EC\u56DE\u63A8\u8350\uFF0C\u9010\u9879\u786E\u8BA4\uFF08H2\u5F31\uFF1B\u89E6\u8FBE\u968F5.7-A01 H1\uFF09", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.8 \u8425\u9500\u7EE9\u6548\u7BA1\u7406", a3: "\u8425\u9500\u7D20\u6750\u667A\u80FD\u6253\u6807\u4E0E\u68C0\u7D22\u63A8\u8350", train: "\u8BAD\u7EC3\uFF1A\u591A\u6A21\u6001\u6253\u6807SFT", fact: "\u4E8B\u5B9E\uFF1A\u7D20\u6750\u8D44\u4EA7\u5E93\uFF08\u56FE/\u89C6\u9891/\u6587\u6848\uFF0C\u975E\u7ED3\u6784\u5316\uFF09+\u4F7F\u7528\u6548\u679C\u56DE\u6D41", model: "\u4E8B\u7406\uFF1A\u8425\u9500\u6807\u7B7E\u6811\u672F\u8BEDL1", infer: "\u63A8\u7406\uFF1A\u6253\u6807\u5206\u7C7B+\u68C0\u7D22\u63A8\u8350\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0", l5: "Chunk+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.8 \u8425\u9500\u7EE9\u6548\u7BA1\u7406", a3: "\u8425\u9500\u6307\u6807\u5F02\u52A8\u5F52\u56E0 \u2605", train: "\u8BAD\u7EC3\uFF1A\u6307\u6807\u5F02\u52A8\u5F52\u56E0COT", fact: "\u4E8B\u5B9E\uFF1A\u8425\u9500\u57DF\u6307\u6807\uFF087385\u6307\u6807\u5E93\uFF09+POS\u4EA4\u6613+\u6295\u653E\u6570\u636E\uFF08N:M\u5F15\u7528\u5206\u6790\u4FA7\uFF09", model: "\u4E8B\u7406\uFF1A\u6307\u6807\u6811\u4E0E\u4E0B\u94BB\u5F52\u56E0\u672C\u4F53L2\uFF08\u672F\u8BED+\u89C4\u5219\uFF09", infer: "\u63A8\u7406\uFF1A\u5F02\u52A8\u9884\u8B66+\u5F52\u56E0\u7B80\u62A5\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0", l5: "\u5B57\u6BB5+Triple+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.8 \u8425\u9500\u7EE9\u6548\u7BA1\u7406", a3: "\u8425\u9500\u6570\u636E\u8D44\u4EA7\u7F16\u76EE\u4E0E\u53E3\u5F84\u6CBB\u7406", train: "", fact: "\u4E8B\u5B9E\uFF1A\u8425\u9500\u6570\u636E\u8D44\u4EA7\u5143\u6570\u636E\uFF08\u8868/\u6307\u6807/\u62A5\u8868\u6E05\u5355\uFF0C\u5F15\u7528\u76EE\u5F55\u4FA7\uFF09", model: "\u4E8B\u7406\uFF1A\u53E3\u5F84\u7EDF\u4E00\u672C\u4F53L2\uFF08\u672F\u8BED\uFF09", infer: "\u63A8\u7406\uFF1A\u53E3\u5F84\u51B2\u7A81\u5224\u5B9A+\u6CBB\u7406\u62A5\u544A\uFF0C\u51B2\u7A81\u9879\u9010\u9879\u786E\u8BA4\uFF08\u4E0E10.5-A01\u540C\u6784\uFF0C\u4E0D\u5217\u8BAD\u7EC3\uFF09", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.8 \u8425\u9500\u7EE9\u6548\u7BA1\u7406", a3: "\u8425\u9500 ROI \u5F52\u56E0\uFF08MTA/MMM\uFF09\u2605", train: "\u8BAD\u7EC3\uFF1A\u8F6C\u5316\u8DEF\u5F84\u5F52\u56E0COT", fact: "\u4E8B\u5B9E\uFF1A\u6295\u653E\u660E\u7EC6+\u7535\u5546\u8BA2\u5355\u89E6\u70B9\u94FE\u8DEF+\u4F1A\u5458ID\u6620\u5C04\uFF08N:M\uFF09", model: "\u4E8B\u7406\uFF1A\u5F52\u56E0\u89C4\u5219\u672C\u4F53L2\uFF08MTA\u89E6\u70B9\u6743\u91CD/MMM\u53E3\u5F84\uFF09", infer: "\u63A8\u7406\uFF1AROI\u8D21\u732E\u8BC4\u5206+\u5F52\u56E0\u62A5\u544A\uFF0C\u8003\u6838\u7528\u9014\u9010\u9879\u4EBA\u5DE5\u88C1\u5B9A", l5: "\u5B57\u6BB5+Triple+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "5.8 \u8425\u9500\u7EE9\u6548\u7BA1\u7406", a3: "\u6E20\u9053\u4E0E\u4EE3\u7406\u5546\u7EE9\u6548\u5BF9\u6807\u8BC4\u7EA7", train: "\u8BAD\u7EC3\uFF1A\u591A\u7EF4\u5BF9\u6807\u8BC4\u7EA7COT", fact: "\u4E8B\u5B9E\uFF1A\u6E20\u9053\u9500\u552E/\u8D39\u7528\u8868+\u4EE3\u7406\u5546\u4E1A\u7EE9\u6570\u636E\uFF08\u5F15\u7528\u5206\u6790\u4FA7\uFF09", model: "\u4E8B\u7406\uFF1A\u5BF9\u6807\u8BC4\u7EA7\u7EF4\u5EA6\u6743\u91CD\u89C4\u5219L1", infer: "\u63A8\u7406\uFF1A\u7EE9\u6548\u8BC4\u5206+\u8BC4\u7EA7\u62A5\u544A\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0\uFF08\u5546\u52A1\u8C08\u5224\u7559\u4EBA\uFF09", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "6.1 \u5546\u54C1\u8D44\u6599\u7BA1\u7406", a3: "\u5546\u54C1\u7D20\u6750\u751F\u6210\u4E0E\u7EF4\u62A4\uFF08\u4E3B\u56FE/\u8BE6\u60C5\u56FE/FAB\uFF09", train: "\u8BAD-\u54C1\u724C\u89C6\u89C9\u5FAE\u8C03\u96C6\uFF08AIGC\uFF09", fact: "\u4E8B-\u5546\u54C1\u5C5E\u6027/\u5356\u70B9 FAB \u8868+\u7ADE\u54C1\u7D20\u6750 RAG[\u6E906.1.3.1-.3]", model: "\u7406-\u7D20\u6750\u5408\u89C4\u4E0E\u54C1\u724C\u89C4\u8303\u89C4\u5219\uFF08\u8981\u7D20\u2461\u2463\u2465\uFF09L2 \u672C\u4F53[H2 \u54C1\u724C\u590D\u6838\xB7\u5E38\u89C4\u56FE\uFF08\u786E\u8BA4\uFF1A\u81EA\u52A8+\u62BD\u68C0\uFF09]", infer: "\u63A8-\u4E3B\u56FE/\u8BE6\u60C5/FAB \u7D20\u6750[\u5206\u7EA7\u786E\u8BA4]", l5: "Chunk(\u7D20\u6750/\u7ADE\u54C1\u5757)+\u5B57\u6BB5(FAB \u5C5E\u6027)+\u63A8\u7406\u5B9E\u4F8B(\u7D20\u6750\u7248\u672C\xB7\u542B\u590D\u6838\u6001)" },
  { l2: "6.2 \u5546\u54C1\u751F\u547D\u5468\u671F\u7BA1\u7406", a3: "\u5E97\u8D27\u6807\u7B7E\u786E\u8BA4\uFF08\u9996\u8BA2/\u8FED\u4EE3\uFF09", train: "\u8BAD-\u5E97\u94FA\u5206\u5C42\u805A\u7C7B\u8BAD\u7EC3\u96C6", fact: "\u4E8B-\u5E97\u94FA\u9500\u5B58/\u5BA2\u6D41\u533A\u4F4D/\u5386\u53F2\u8BA2\u9500\u8868[\u6E906.2.1.1/6.2.4.1]", model: "\u7406-\u5E97\u8D27\u6807\u7B7E\u5206\u7EA7\u6807\u51C6\uFF08\u8981\u7D20\u2461\u2462\uFF09L2 \u672C\u4F53[H2\xB7\u6807\u7B7E\u786E\u8BA4\u540E\u751F\u6548]", infer: "\u63A8-\u5E97\u8D27\u6807\u7B7E\u5EFA\u8BAE[\u4EBA\u5DE5\u786E\u8BA4\u751F\u6548]", l5: "\u5B57\u6BB5(\u6807\u7B7E\u7EF4\u5EA6\u503C)+\u63A8\u7406\u5B9E\u4F8B(\u6807\u7B7E\u786E\u8BA4\u5355)" },
  { l2: "6.2 \u5546\u54C1\u751F\u547D\u5468\u671F\u7BA1\u7406", a3: "\u8BA2\u8D27\u4E0E\u8FED\u4EE3\u91CF\u8BA1\u5212", train: "\u8BAD-\u8BA2\u8D27\u91CF\u9884\u6D4B\u8BAD\u7EC3\u96C6\uFF08\u9500\u91CF+\u5B63\u8282\u7279\u5F81\uFF09", fact: "\u4E8B-\u5386\u53F2\u9500\u91CF/\u5E97\u8D27\u6807\u7B7E/\u4E0A\u5E02\u8282\u594F\u8868+\u5355\u54C1\u751F\u547D\u5468\u671F\u6570\u636E[\u6E906.2.1.2/6.2.4.2]", model: "\u7406-\u8BA2\u8D27\u91CF\u6D4B\u7B97\u89C4\u5219\uFF08\u8981\u7D20\u2463\u2467\uFF09L2 \u672C\u4F53[H2\xB7\u8D85\u9608\u503C\u4EBA\u5DE5\u590D\u8BAE]", infer: "\u63A8-\u9996\u8BA2/\u8FED\u4EE3\u91CF\u5EFA\u8BAE[\u8D85\u9608\u503C\u4EBA\u5DE5\u590D\u8BAE]", l5: "\u5B57\u6BB5(\u5E97-SKU \u8BA2\u91CF)+\u5355\u6761\u8BED\u4E49(\u6D4B\u7B97\u53E3\u5F84\u53E5)+\u63A8\u7406\u5B9E\u4F8B(\u8BA2\u8D27\u8BA1\u5212\u7248\u672C)" },
  { l2: "6.2 \u5546\u54C1\u751F\u547D\u5468\u671F\u7BA1\u7406", a3: "\u9009\u6B3E\u8BC4\u7EA7\uFF08\u9996\u8BA2/\u8FED\u4EE3\uFF09", train: "\u8BAD-\u6B3E\u5F0F\u52A8\u9500\u8BC4\u5206\u8BAD\u7EC3\u96C6\uFF08\u540C\u578B\u6B3E\u751F\u547D\u5468\u671F\u7279\u5F81\uFF09", fact: "\u4E8B-\u6B3E\u5F0F\u7279\u5F81/\u8BD5\u9500\u6570\u636E/\u5386\u53F2\u540C\u578B\u6B3E\u8868\u73B0\u8868[\u6E906.2.1.4/6.2.4.4]", model: "\u7406-\u8BC4\u7EA7\u7EF4\u5EA6\u4E0E\u6743\u91CD\u89C4\u5219\uFF08\u8981\u7D20\u2461\u2467\uFF09L2 \u672C\u4F53[H2\xB7\u8BC4\u5BA1\u4F1A\u51B3\u7B56]", infer: "\u63A8-\u9009\u6B3E\u6392\u5E8F\u5EFA\u8BAE[\u8BC4\u5BA1\u4F1A\u91C7\u7EB3]", l5: "\u5B57\u6BB5(\u8BC4\u7EA7\u7EF4\u5EA6\u5206)+\u63A8\u7406\u5B9E\u4F8B(\u8BC4\u7EA7\u5355)" },
  { l2: "6.2 \u5546\u54C1\u751F\u547D\u5468\u671F\u7BA1\u7406", a3: "\u94FA\u8D27\u4E0E\u4E0A\u67DC\u8282\u594F\u8BA1\u5212", train: "", fact: "\u4E8B-\u5E97\u8D27\u6807\u7B7E/\u67DC\u4F4D\u5BB9\u91CF/\u5B63\u8282\u65E5\u5386\u8868[\u6E906.2.2.1/6.2.2.2]", model: "\u7406-\u94FA\u8D27\u5339\u914D\u4E0E\u8282\u594F\u89C4\u5219\uFF08\u8981\u7D20\u2461\u2463\uFF09L2 \u672C\u4F53[\u8BA1\u5212\u5185\u81EA\u52A8\uFF08\u786E\u8BA4\uFF1A\u81EA\u52A8+\u62BD\u68C0\uFF09\xB7\u4F8B\u5916\u5355 H2]", infer: "\u63A8-\u94FA\u8D27\u4E0E\u4E0A\u67DC\u65B9\u6848[\u8BA1\u5212\u5185\u81EA\u52A8\uFF0C\u4F8B\u5916\u5355\u4EBA\u5DE5]", l5: "\u5B57\u6BB5(\u5E97-SKU \u94FA\u8D27\u884C)+\u63A8\u7406\u5B9E\u4F8B(\u94FA\u8D27\u5355)" },
  { l2: "6.2 \u5546\u54C1\u751F\u547D\u5468\u671F\u7BA1\u7406", a3: "\u8865\u8D27\u7A7A\u95F4\u786E\u8BA4", train: "", fact: "\u4E8B-\u5E93\u5BB9\u4ED3\u4F4D/\u5F53\u524D\u5E93\u5B58/\u5728\u9014\u8868[\u6E906.2.3.1]", model: "\u7406-\u8865\u8D27\u7A7A\u95F4\u5206\u914D\u89C4\u5219\uFF08\u8981\u7D20\u2461\u2463\uFF09L2 \u672C\u4F53[H2\xB7\u4EBA\u5DE5\u590D\u6838]", infer: "\u63A8-\u8865\u8D27\u7A7A\u95F4\u5206\u914D\u65B9\u6848[\u4EBA\u5DE5\u590D\u6838\u540E\u6267\u884C]", l5: "\u5B57\u6BB5(\u4ED3\u4F4D\u5BB9\u91CF\u503C)+\u63A8\u7406\u5B9E\u4F8B(\u7A7A\u95F4\u5206\u914D\u5355)" },
  { l2: "6.2 \u5546\u54C1\u751F\u547D\u5468\u671F\u7BA1\u7406", a3: "\u5355\u54C1\u5206\u6790\u4E0E\u5F00\u653E\u6B3E\u4E0B\u8FBE\uFF08\u8865\u8D27\u91CF\u9884\u6D4B\uFF09", train: "\u8BAD-\u8865\u8D27\u91CF\u9884\u6D4B\u8BAD\u7EC3\u96C6\uFF08\u5355\u54C1\u9500\u5B58+\u9F50\u7801\u7387\uFF09", fact: "\u4E8B-\u5B58\u9500\u6BD4/\u552E\u7F44\u7387\u8868[\u5F15\u7528\u5206\u6790\u4FA7\xB7\u6E906.2.3.2]+\u4E3D\u5F71\u5355\u54C1\u5168\u751F\u547D\u5468\u671F\u6570\u636E", model: "\u7406-\u8865\u8D27\u89C4\u5219\uFF08\u8981\u7D20\u2463\u2465\uFF09L2 \u672C\u4F53[H2\xB7\u5F00\u653E\u6B3E\u4E0B\u8FBE\u7559\u4EBA]", infer: "\u63A8-\u8865\u8D27\u91CF\u5EFA\u8BAE+\u5F00\u653E\u6B3E\u540D\u5355[\u9010\u9879\u786E\u8BA4\u540E\u4E0B\u8FBE]", l5: "\u5B57\u6BB5(\u5355\u54C1\u9F50\u7801\u7387/\u9500\u91CF)+Triple(\u8865\u8D27\u63A7\u5236\u89C4\u5219)+\u63A8\u7406\u5B9E\u4F8B(\u8865\u8D27\u5355\u9010\u6761\xB7\u542B\u786E\u8BA4\u6001)" },
  { l2: "6.2 \u5546\u54C1\u751F\u547D\u5468\u671F\u7BA1\u7406", a3: "\u9500\u5B58\u7ED3\u6784\u5206\u6790\uFF08\u5E97\u94FA/\u5168\u56FD\uFF0C\u8C03\u8D27\u4E0E O2O \u4F9D\u636E\uFF09", train: "", fact: "\u4E8B-\u5E97\u94FA/\u5168\u56FD\u9500\u5B58\u4E0E\u65AD\u7801\u7ED3\u6784\u8868+\u5B63\u8282\u8FDB\u5EA6\u8868[\u6E906.2.5.1/6.2.7.1]", model: "\u7406-\u7ED3\u6784\u5065\u5EB7\u5EA6\u6307\u6807\u89C4\u5219\uFF08\u8981\u7D20\u2461\u2467\uFF09L2 \u672C\u4F53[\u62A5\u544A\u81EA\u52A8\u751F\u6210\uFF08\u786E\u8BA4\uFF1A\u81EA\u52A8+\u62BD\u68C0\uFF09]", infer: "\u63A8-\u9500\u5B58\u7ED3\u6784\u8BCA\u65AD\u62A5\u544A[\u81EA\u52A8\u751F\u6210+\u62BD\u68C0]", l5: "\u5B57\u6BB5(\u9500\u5B58\u7ED3\u6784\u6307\u6807)+\u63A8\u7406\u5B9E\u4F8B(\u8BCA\u65AD\u62A5\u544A)" },
  { l2: "6.2 \u5546\u54C1\u751F\u547D\u5468\u671F\u7BA1\u7406", a3: "\u8C03\u8D27\u76EE\u6807\u4E0E\u6307\u4EE4\u751F\u6210\uFF08\u57DF\u5185\u8C03\u8D27\uFF09", train: "", fact: "\u4E8B-\u9500\u5B58\u7ED3\u6784\u7ED3\u679C\uFF08\u5F15\u7528 A6-08 \u63A8\u7406\uFF09+\u5E97\u95F4\u8DDD\u79BB/\u7269\u6D41\u6210\u672C\u8868[\u6E906.2.5.2/6.2.5.3]", model: "\u7406-\u5E97-\u5E97\u914D\u5BF9\u4E0E\u8C03\u8D27\u91CF\u89C4\u5219\uFF08\u8981\u7D20\u2463\u2464\uFF09L2 \u672C\u4F53[H2\xB7\u6307\u4EE4\u6279\u91CF\u62BD\u6838]", infer: "\u63A8-\u8C03\u8D27\u6307\u4EE4[\u6279\u91CF\u4EBA\u5DE5\u62BD\u6838\u540E\u4E0B\u8FBE]", l5: "Triple(\u5E97-\u8D27\u5339\u914D)+\u5B57\u6BB5(\u8C03\u8D27\u5BF9)+\u63A8\u7406\u5B9E\u4F8B(\u8C03\u8D27\u6307\u4EE4)" },
  { l2: "6.2 \u5546\u54C1\u751F\u547D\u5468\u671F\u7BA1\u7406", a3: "\u7EBF\u4E0B\u8C03\u7EBF\u4E0A\uFF08O2O\uFF09\u8C03\u8D27\u65B9\u6848", train: "", fact: "\u4E8B-\u5168\u56FD\u9500\u5B58\u7ED3\u6784+\u7EBF\u4E0A\u9700\u6C42\u9884\u6D4B\u8868[\u6E906.2.7.2]", model: "\u7406-\u7EBF\u4E0B-\u7EBF\u4E0A\u8C03\u62E8\u89C4\u5219\uFF08\u8981\u7D20\u2463\u2467\uFF09L2 \u672C\u4F53[H2\xB7\u4EBA\u5DE5\u590D\u6838]", infer: "\u63A8-O2O \u8C03\u8D27\u65B9\u6848[\u4EBA\u5DE5\u786E\u8BA4\u540E\u6267\u884C]", l5: "\u5B57\u6BB5(SKU \u8C03\u62E8\u884C)+\u63A8\u7406\u5B9E\u4F8B(O2O \u65B9\u6848\u5355)" },
  { l2: "6.2 \u5546\u54C1\u751F\u547D\u5468\u671F\u7BA1\u7406", a3: "\u4EF7\u683C\u548C\u7ED3\u6784\u5206\u6790\u53CA\u4EF7\u683C\u7BA1\u63A7\u7B56\u7565", train: "", fact: "\u4E8B-\u4EF7\u683C\u5E26\u9500\u5B58/\u6298\u6263\u6DF1\u5EA6/\u7ADE\u54C1\u4EF7/\u6BDB\u5229\u7ED3\u6784\u8868[\u6E906.2.6.1/6.2.6.2]", model: "\u7406-\u6E05\u5E93\u5B58-\u6BDB\u5229\u5E73\u8861\u7B56\u7565\u89C4\u5219\uFF08\u8981\u7D20\u2463\u2467\uFF09L2 \u672C\u4F53[H2\xB7\u7B56\u7565\u4EBA\u5DE5\u91C7\u7EB3]", infer: "\u63A8-\u4EF7\u683C\u7BA1\u63A7\u7B56\u7565\u4EFF\u771F\u7ED3\u8BBA[\u4EBA\u5DE5\u91C7\u7EB3]", l5: "\u5B57\u6BB5(\u4EF7\u683C\u5E26\u6307\u6807)+\u63A8\u7406\u5B9E\u4F8B(\u7B56\u7565\u4EFF\u771F\u5355)" },
  { l2: "6.2 \u5546\u54C1\u751F\u547D\u5468\u671F\u7BA1\u7406", a3: "\u8C03\u4EF7\u5EFA\u8BAE\u4E0E\u5BA1\u6279", train: "", fact: "\u4E8B-\u5E93\u9F84/\u7ADE\u54C1\u4EF7/\u4EF7\u683C\u5F39\u6027\u8868[\u6E906.2.6.3]+\u7BA1\u63A7\u7B56\u7565\uFF08A6-11 \u5F15\u7528\uFF09", model: "\u7406-\u8C03\u4EF7\u5E45\u5EA6\u4E0E\u5BA1\u6279\u6D41\u89C4\u5219\uFF08\u8981\u7D20\u2463\u2465\uFF09L2 \u672C\u4F53[H1\xB7\u8C03\u4EF7\u4EBA\u5DE5\u5BA1\u6279\uFF0CAI \u4EC5\u5EFA\u8BAE]", infer: "\u63A8-\u8C03\u4EF7\u5EFA\u8BAE\u5355[\u4EBA\u5DE5\u5BA1\u6279]", l5: "\u5B57\u6BB5(SKU \u4EF7\u683C\u9879)+\u63A8\u7406\u5B9E\u4F8B(\u8C03\u4EF7\u5BA1\u6279\u5355)" },
  { l2: "6.3 \u5E93\u5B58\u4E0E\u5904\u7F6E\u7BA1\u7406", a3: "\u5E93\u5B58\u5DEE\u5F02\u8BA4\u8D23\u5F52\u56E0", train: "", fact: "\u4E8B-\u5E93\u5B58\u6D41\u6C34/\u76D8\u70B9\u5DEE\u5F02/\u8282\u70B9\u64CD\u4F5C\u65E5\u5FD7\u8868[\u6E906.3.6.2]", model: "\u7406-\u8BA4\u8D23\u5224\u5B9A\u89C4\u5219\uFF08\u8981\u7D20\u2463\u2465\uFF09L2 \u672C\u4F53[H2\xB7\u8BA4\u8D23\u4EBA\u5DE5\u88C1\u5B9A]", infer: "\u63A8-\u8BA4\u8D23\u5F52\u56E0\u610F\u89C1[\u4EBA\u5DE5\u88C1\u5B9A\xB7\u6D89\u8003\u6838]", l5: "\u5B57\u6BB5(\u6D41\u6C34\u5DEE\u5F02\u884C)+Triple(\u64CD\u4F5C\u8D23\u4EFB\u94FE)+\u63A8\u7406\u5B9E\u4F8B(\u8BA4\u8D23\u5355)" },
  { l2: "6.3 \u5E93\u5B58\u4E0E\u5904\u7F6E\u7BA1\u7406", a3: "\u6B8B\u6B21\u4E0E\u8FD4\u4FEE\u54C1\u8D28\u9274\u5B9A\uFF08\u5BA2\u6B8B/\u95E8\u5E97\u6B8B\u6B21/\u7EF4\u4FEE\u9274\u5B9A\uFF09", train: "\u8BAD-\u7455\u75B5\u56FE\u50CF\u5206\u7C7B\u8BAD\u7EC3\u96C6", fact: "\u4E8B-\u7455\u75B5\u56FE\u50CF+\u68C0\u9A8C\u8BB0\u5F55/\u7EF4\u4FEE\u5386\u53F2 RAG[\u6E906.3.8.1/6.3.10.1/.3]", model: "\u7406-\u9274\u5B9A\u5206\u7EA7\u89C4\u5219\uFF08\u8981\u7D20\u2461\u2463\uFF09L2 \u672C\u4F53[H2 \u4E89\u8BAE\u590D\u6838\xB7\u62A5\u5E9F H1]", infer: "\u63A8-\u9274\u5B9A\u7ED3\u8BBA\u4E0E\u5904\u7F6E\u5EFA\u8BAE[\u5206\u7EA7\u786E\u8BA4]", l5: "\u5B57\u6BB5(\u7455\u75B5\u56FE\u50CF+\u90E8\u4F4D\u6807\u7B7E)+Chunk(\u7EF4\u4FEE\u6863\u6848\u5757)+\u63A8\u7406\u5B9E\u4F8B(\u9274\u5B9A\u5355)" },
  { l2: "6.4 \u6279\u53D1\u7BA1\u7406", a3: "\u6279\u53D1\u5BA2\u6237\u4F59\u989D\u8D44\u8D28\u5BA1\u6838", train: "\u8BAD-\u4FE1\u7528\u98CE\u9669\u8BC4\u5206\u8BAD\u7EC3\u96C6\uFF08\u5C65\u7EA6+\u56DE\u6B3E\u7279\u5F81\uFF09", fact: "\u4E8B-\u5BA2\u6237\u4FE1\u7528\u6863\u6848/\u5E94\u6536\u4F59\u989D/\u5386\u53F2\u5C65\u7EA6\u8868[\u6E906.4.2.2]", model: "\u7406-\u4F59\u989D\u8D44\u8D28\u5BA1\u6838\u89C4\u5219\uFF08\u8981\u7D20\u2463\u2465\uFF09L2 \u672C\u4F53[H1\xB7\u4FE1\u7528\u653E\u884C\u4EBA\u5DE5\u5BA1\u6279]", infer: "\u63A8-\u8D44\u8D28\u9884\u8B66\u4E0E\u653E\u884C\u5EFA\u8BAE[\u4EBA\u5DE5\u5BA1\u6279]", l5: "\u5B57\u6BB5(\u4FE1\u7528\u6307\u6807\u503C)+\u63A8\u7406\u5B9E\u4F8B(\u8D44\u8D28\u5BA1\u6838\u5355)" },
  { l2: "7.1 \u6E20\u9053\u7BA1\u7406", a3: "\u5F00\u5E97\u8BC4\u4F30\u4E0E\u9009\u5740\u9500\u552E\u9884\u6D4B \u2605", train: "\u8BAD\u7EC3\uFF1A\u7C7B\u6BD4\u5E97\u9500\u552E\u9884\u6D4BSFT", fact: "\u4E8B\u5B9E\uFF1A\u95E8\u5E97\u4E3B\u6570\u636E+\u7C7B\u6BD4\u5E97POS+\u5546\u5708\u5BA2\u6D41/\u7ADE\u54C1\u5BC6\u5EA6\uFF08N:M\u4E0E1.1-A01/A02\u5171\u4EAB\uFF09", model: "\u4E8B\u7406\uFF1A\u5F00\u5E97\u8BC4\u4F30\u672C\u4F53L2\uFF08\u89C4\u5219\uFF1A\u6295\u8D44\u56DE\u62A5\u6D4B\u7B97\u6A21\u578B\uFF09", infer: "\u63A8\u7406\uFF1A\u9500\u552E\u9884\u6D4B+\u56DE\u62A5\u6D4B\u7B97\u62A5\u544A\uFF0C\u9010\u9879\u786E\u8BA4\uFF08H1\u6295\u8D44\u51B3\u7B56\u7559\u4EBA\uFF09", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "7.1 \u6E20\u9053\u7BA1\u7406", a3: "\u5173\u5E97\u8BC4\u4F30\u4E0E\u6B62\u635F\u51B3\u7B56 \u2605", train: "\u8BAD\u7EC3\uFF1A\u5386\u53F2\u5173\u5E97\u6848\u4F8BCOT", fact: "\u4E8B\u5B9E\uFF1A\u95E8\u5E97P&L\u8868+POS\u8870\u9000\u66F2\u7EBF+\u79DF\u7EA6\u4E0E\u4EBA\u5458\u6210\u672C\u8868\uFF08N:M\u5F15\u7528\uFF09", model: "\u4E8B\u7406\uFF1A\u5173\u5E97\u6B62\u635F\u672C\u4F53L2\uFF08\u89C4\u5219\uFF1A\u6B62\u635F\u9608\u503C/\u76C8\u4E8F\u5E73\u8861\uFF09", infer: "\u63A8\u7406\uFF1A\u6B62\u635F\u5EFA\u8BAE\u5224\u5B9A+\u6D4B\u7B97\u62A5\u544A\uFF0C\u9010\u9879\u786E\u8BA4\uFF08H1\u8D44\u672C/\u5B89\u7F6E\u51B3\u7B56\u7559\u4EBA\uFF09", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "7.1 \u6E20\u9053\u7BA1\u7406", a3: "\u8C03\u6539\u5E97\u65B9\u6848\u8BC4\u4F30\u4E0E\u6536\u76CA\u9884\u6D4B", train: "\u8BAD\u7EC3\uFF1A\u6295\u5165\u2192\u4EA7\u51FA\u6536\u76CACOT", fact: "\u4E8B\u5B9E\uFF1A\u95E8\u5E97P&L+\u8C03\u6539\u6295\u5165\u8868+\u540C\u7C7B\u5E97\u8C03\u6539\u524D\u540E\u5BF9\u6BD4\uFF08\u5F15\u7528\u5206\u6790\u4FA7\uFF09", model: "\u4E8B\u7406\uFF1A\u8C03\u6539\u6536\u76CA\u56DE\u6536\u6D4B\u7B97\u89C4\u5219L1", infer: "\u63A8\u7406\uFF1A\u6536\u76CA\u9884\u6D4B+\u8BC4\u4F30\u62A5\u544A\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0\uFF08\u62CD\u677F\u7559\u4EBA\uFF09", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "7.1 \u6E20\u9053\u7BA1\u7406", a3: "\u6E20\u9053\u5408\u540C\u6761\u6B3E\u4E0E\u88C5\u4FEE\u9020\u4EF7\u667A\u80FD\u5BA1\u67E5", train: "\u8BAD\u7EC3\uFF1A\u6761\u6B3E\u62BD\u53D6/\u98CE\u9669\u68C0\u6D4BSFT", fact: "\u4E8B\u5B9E\uFF1ARAG\u5408\u540C\u8303\u672C\u5E93+\u5386\u53F2\u5408\u540C\u53F0\u8D26+\u88C5\u4FEE\u62A5\u4EF7\u6E05\u5355\uFF08\u4F5C\u4E1A\u4FA7\uFF09", model: "\u4E8B\u7406\uFF1A\u6761\u6B3E\u98CE\u9669\u4E0E\u9020\u4EF7\u504F\u5DEE\u672C\u4F53L2\uFF08\u89C4\u5219+\u7B7E\u6279\u7559\u75D5\u6743\u9650\uFF09", infer: "\u63A8\u7406\uFF1A\u98CE\u9669/\u504F\u5DEE\u5224\u5B9A+\u9884\u8B66\uFF0C\u9010\u9879\u786E\u8BA4\uFF08H2\u590D\u6838\u540E\u7B7E\u6279\uFF09", l5: "Chunk+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "7.2 \u7EBF\u4E0B\u95E8\u5E97\u8FD0\u8425", a3: "\u95E8\u5E97\u9500\u552E\u9884\u6D4B\uFF08\u65E5/\u5468/\u5E97-SKU \u7EA7\uFF09\u2605", train: "\u8BAD\u7EC3\uFF1A\u5E97-SKU\u65F6\u5E8F\u9884\u6D4BSFT", fact: "\u4E8B\u5B9E\uFF1APOS\u4EA4\u6613\u660E\u7EC6\uFF08\u5E97-SKU\u65E5\u7C92\u5EA6\uFF09+\u95E8\u5E97/\u5546\u54C1\u4E3B\u6570\u636E+\u8282\u5047\u65E5\u5929\u6C14\uFF08N:M\u5E95\u5EA7\u5171\u4EAB\uFF09", model: "\u4E8B\u7406\uFF1A\u9884\u6D4B\u53E3\u5F84\u89C4\u5219L1\uFF08\u7C92\u5EA6/\u8282\u5047\u65E5\u4FEE\u6B63\uFF09", infer: "\u63A8\u7406\uFF1A\u9884\u6D4B\u6570\u503C\u5E95\u5EA7\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0\uFF08\u4E09\u7EC4\u4EF6\u5171\u7528\uFF09", l5: "\u5B57\u6BB5+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "7.2 \u7EBF\u4E0B\u95E8\u5E97\u8FD0\u8425", a3: "\u95E8\u5E97\u9500\u552E\u5F52\u56E0\u7B80\u62A5\uFF08\u5E97\u957F AI \u52A9\u624B\xB7\u7EC4\u4EF6\u4E00\uFF09\u2605", train: "\u8BAD\u7EC3\uFF1A\u9884\u6D4Bvs\u5B9E\u9645\u5F52\u56E0COT", fact: "\u4E8B\u5B9E\uFF1A\u6D88\u8D397.2-A01\u9884\u6D4B+POS\u5B9E\u9645+\u95E8\u5E97\u6307\u6807\uFF08N:M\u5F15\u7528\u5206\u6790\u4FA7\uFF09", model: "\u4E8B\u7406\uFF1A\u5F52\u56E0\u7B80\u62A5\u6A21\u677FL1\uFF08\u6D41\u7A0B\uFF09", infer: "\u63A8\u7406\uFF1A\u65E5/\u5468\u5F52\u56E0\u7B80\u62A5\u62A5\u544A\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "7.2 \u7EBF\u4E0B\u95E8\u5E97\u8FD0\u8425", a3: "\u95E8\u5E97\u8D27\u54C1\u8BCA\u65AD\uFF1A\u65AD\u7801/\u6EDE\u9500/\u7ED3\u6784\uFF08\u5E97\u957F AI \u52A9\u624B\xB7\u7EC4\u4EF6\u4E8C\uFF09\u2605", train: "\u8BAD\u7EC3\uFF1A\u9500\u5B58\u7ED3\u6784\u8BCA\u65ADCOT", fact: "\u4E8B\u5B9E\uFF1A\u95E8\u5E97\u5E93\u5B58\u8868+POS\u5C3A\u7801\u9500\u52A8+\u5546\u54C1\u4E3B\u6570\u636E\uFF08N:M\uFF09", model: "\u4E8B\u7406\uFF1A\u8D27\u54C1\u8BCA\u65AD\u672C\u4F53L2\uFF08\u89C4\u5219\uFF1A\u65AD\u7801/\u6EDE\u9500\u9608\u503C\uFF09", infer: "\u63A8\u7406\uFF1A\u8BCA\u65AD\u5224\u5B9A+\u8865\u8D27/\u8C03\u62E8\u5EFA\u8BAE\uFF08\u6267\u884C\u843DA6-07 H2\u590D\u6838\uFF09\uFF0C\u5224\u5B9A\u7C7B\u9010\u9879", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "7.2 \u7EBF\u4E0B\u95E8\u5E97\u8FD0\u8425", a3: "\u95E8\u5E97\u667A\u80FD\u6392\u73ED\uFF08\u5E97\u957F AI \u52A9\u624B\xB7\u7EC4\u4EF6\u4E09\uFF09\u2605", train: "\u8BAD\u7EC3\uFF1A\u6392\u73ED\u4F18\u5316RL/SFT", fact: "\u4E8B\u5B9E\uFF1A\u6392\u73ED\u8003\u52E4\u8868+\u5BA2\u6D41\u9884\u6D4B\uFF08\u6D88\u8D397.2-A01\uFF09+\u5458\u5DE5\u6280\u80FD\u5DE5\u65F6\u6570\u636E[\u4E3B\u951A 9.3-A01\uFF0C\u6B64\u4E3A\u95E8\u5E97\u573A\u666F\u89C6\u56FE]", model: "\u4E8B\u7406\uFF1A\u6392\u73ED\u5408\u89C4\u672C\u4F53L2\uFF08\u89C4\u5219+\u5DE5\u65F6\u6CD5\u89C4/\u5F02\u8BAE\u5904\u7406\u6743\u9650\uFF09", infer: "\u63A8\u7406\uFF1A\u6392\u73ED\u8868\u63A8\u8350\uFF0C\u9010\u9879\u786E\u8BA4\uFF08H2\u5E97\u957F\u786E\u8BA4\u751F\u6548\uFF09", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "7.2 \u7EBF\u4E0B\u95E8\u5E97\u8FD0\u8425", a3: "\u95E8\u5E97\u9648\u5217\u63A8\u8350\u4E0E\u51FA\u6837\u7EC4\u5408 \u2605", train: "\u8BAD\u7EC3\uFF1A\u9648\u5217\u65B9\u6848COT\uFF08\u7A7A\u95F4\xD7\u5546\u54C1\uFF09", fact: "\u4E8B\u5B9E\uFF1A\u95E8\u5E97\u7A7A\u95F4/\u8D27\u67B6\u6570\u636E+\u5546\u54C1\u4E3B\u6570\u636E\uFF08\u8272\u5F69\u7CFB\u5217\uFF09+\u9648\u5217\u56FE\u50CF\u5E93+\u9500\u552E\uFF08N:M\uFF09", model: "\u4E8B\u7406\uFF1A\u51FA\u6837\u7EC4\u5408\u4E0E\u9648\u5217\u6807\u51C6\u89C4\u5219L1", infer: "\u63A8\u7406\uFF1A\u9648\u5217\u65B9\u6848\u63A8\u8350\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0", l5: "\u5B57\u6BB5+Chunk+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "7.2 \u7EBF\u4E0B\u95E8\u5E97\u8FD0\u8425", a3: "\u5DE1\u5E97\u667A\u80FD\u68C0\u67E5\uFF08\u9648\u5217/\u5E97\u52A1\u56FE\u50CF\u5408\u89C4\u68C0\u6D4B\uFF09", train: "\u8BAD\u7EC3\uFF1A\u9648\u5217/\u5E97\u52A1\u8FDD\u89C4\u68C0\u6D4BSFT", fact: "\u4E8B\u5B9E\uFF1A\u5DE1\u5E97\u56FE\u50CF\u6D41\uFF08\u89C6\u9891/\u7167\u7247\uFF0C\u975E\u7ED3\u6784\u5316\uFF09+\u9648\u5217\u6807\u51C6RAG\u5E93", model: "\u4E8B\u7406\uFF1A\u5DE1\u68C0\u9879\u4E0E\u5408\u683C\u9608\u503C\u89C4\u5219L1", infer: "\u63A8\u7406\uFF1A\u5408\u89C4\u5224\u5B9A+\u5DE1\u68C0\u62A5\u544A\uFF0C\u8FDD\u89C4\u9879\u9010\u9879\u786E\u8BA4", l5: "Chunk+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "7.3 \u7EBF\u4E0A\u7535\u5546\u8FD0\u8425", a3: "\u7535\u5546\u5546\u54C1\u8FD0\u8425\u4F18\u5316\uFF08\u9009\u54C1/\u6807\u9898/\u641C\u7D22\u6D41\u91CF\u5361\u4F4D\uFF09", train: "\u8BAD\u7EC3\uFF1A\u6807\u9898\u751F\u6210SFT+\u9009\u54C1COT", fact: "\u4E8B\u5B9E\uFF1A\u7535\u5546\u5546\u54C1\u6570\u636E+\u641C\u7D22\u5173\u952E\u8BCD\u6392\u540D+\u54C1\u7C7B\u9500\u552E\uFF08\u5E73\u53F0\u56DE\u6D41\uFF09", model: "\u4E8B\u7406\uFF1A\u5361\u4F4D/\u6807\u9898\u4F18\u5316\u7B56\u7565\u89C4\u5219L1", infer: "\u63A8\u7406\uFF1A\u9009\u54C1/\u6807\u9898/\u5361\u4F4D\u63A8\u8350\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0", l5: "\u5B57\u6BB5+Chunk+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "7.3 \u7EBF\u4E0A\u7535\u5546\u8FD0\u8425", a3: "\u7535\u5546\u5E97\u94FA\u7ECF\u8425\u8BCA\u65AD\uFF08\u6D41\u91CF/\u8F6C\u5316\u6F0F\u6597/\u5927\u4FC3\u8282\u594F\uFF09", train: "\u8BAD\u7EC3\uFF1A\u6F0F\u6597\u5F02\u5C42\u5F52\u56E0COT", fact: "\u4E8B\u5B9E\uFF1A\u5E73\u53F0\u6D41\u91CF\u770B\u677F\uFF08UV/\u6F0F\u6597\uFF09+\u7535\u5546\u8BA2\u5355\u8868\uFF08\u56DE\u6D41N:M\uFF09", model: "\u4E8B\u7406\uFF1A\u6F0F\u6597\u57FA\u51C6\u9608\u503C\u8BCA\u65AD\u6846\u67B6L1", infer: "\u63A8\u7406\uFF1A\u8BCA\u65AD\u62A5\u544A+\u673A\u4F1A\u9884\u8B66\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "7.3 \u7EBF\u4E0A\u7535\u5546\u8FD0\u8425", a3: "\u7535\u5546\u8425\u9500\u6D3B\u52A8\u7B56\u5212\u4E0E\u6548\u679C\u590D\u76D8", train: "\u8BAD\u7EC3\uFF1A\u5927\u4FC3\u6848\u4F8B\u7B56\u5212SFT", fact: "\u4E8B\u5B9E\uFF1A\u5E73\u53F0\u6D3B\u52A8\u6570\u636E+\u5386\u53F2\u5927\u4FC3\u6548\u679C+\u5546\u54C1\u5E93\u5B58\uFF08N:M\u5F15\u7528\uFF09", model: "\u4E8B\u7406\uFF1A\u7B56\u5212-\u590D\u76D8SOP\u6D41\u7A0BL1", infer: "\u63A8\u7406\uFF1A\u6D3B\u52A8\u65B9\u6848\u751F\u6210+\u590D\u76D8\u62A5\u544A\uFF0C\u6458\u8981\u7C7B\u62BD\u68C0\uFF08\u7B56\u5212\u91C7\u7EB3\u7559\u4EBA\uFF09", l5: "\u5B57\u6BB5+Chunk+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "7.3 \u7EBF\u4E0A\u7535\u5546\u8FD0\u8425", a3: "\u667A\u80FD\u5BA2\u670D\u4E0E\u552E\u540E\u5DE5\u5355\u667A\u80FD\u5904\u7F6E", train: "\u8BAD\u7EC3\uFF1A\u610F\u56FE\u8BC6\u522B\u4E0E\u8BDD\u672FSFT", fact: "\u4E8B\u5B9E\uFF1A\u5BA2\u670D\u4F1A\u8BDD\u8BB0\u5F55RAG+\u5DE5\u5355\u8868+\u8BA2\u5355\u7269\u6D41\u6570\u636E+\u552E\u540E\u653F\u7B56\u5E93", model: "\u4E8B\u7406\uFF1A\u5224\u8D23\u89C4\u5219\u672C\u4F53L2\uFF08\u89C4\u5219+\u8D54\u4ED8\u515C\u5E95/\u654F\u611F\u8F6C\u4EBA\u5DE5\u6743\u9650\uFF09", infer: "\u63A8\u7406\uFF1A\u5224\u8D23\u5224\u5B9A+\u56DE\u590D\u751F\u6210\uFF0C\u8D54\u4ED8\u7C7B\u9010\u9879\u4EBA\u5BA1\uFF08H2\u515C\u5E95\u8F6C\u4EBA\u5DE5\uFF09", l5: "Chunk+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "7.4 \u5176\u4ED6\u8FD0\u8425", a3: "\u5206\u9500\u4E0E\u6279\u53D1\u7EC8\u7AEF\u52A8\u9500\u5206\u6790\uFF08\u542B\u7A9C\u8D27\u68C0\u6D4B\uFF09", train: "\u8BAD\u7EC3\uFF1A\u7A9C\u8D27\u5F02\u5E38\u6A21\u5F0FSFT", fact: "\u4E8B\u5B9E\uFF1A\u5206\u9500/\u6279\u53D1\u8BA2\u5355\u4E0E\u5E93\u5B58\u8868+\u7EC8\u7AEF\u626B\u7801/\u7269\u6D41\u8F68\u8FF9\uFF08\u4F5C\u4E1A\u4FA7\uFF09", model: "\u4E8B\u7406\uFF1A\u7A9C\u8D27\u5224\u5B9A\u89C4\u5219L1\uFF08\u533A\u57DF\u4EF7\u5DEE/\u8F68\u8FF9\u5F02\u5E38\u9608\u503C\uFF09", infer: "\u63A8\u7406\uFF1A\u52A8\u9500\u5206\u6790\u62A5\u544A+\u7A9C\u8D27\u5224\u5B9A\u9884\u8B66\uFF0C\u5224\u5B9A\u7C7B\u9010\u9879\u786E\u8BA4", l5: "\u5B57\u6BB5+\u5355\u6761\u8BED\u4E49+\u63A8\u7406\u5B9E\u4F8B" },
  { l2: "8.1 \u8D22\u52A1\u4E3B\u6570\u636E", a3: "\u8D22\u52A1\u4E3B\u6570\u636E\u67E5\u91CD\u4E0E\u53E3\u5F84\u4E00\u81F4\u6027\u68C0\u6838", train: "\u8BAD\u7EC3=\u91CD\u590D\u5BF9\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9E=\u516C\u53F8/\u4F9B\u5E94\u5546\u5BA2\u6237/\u5E97\u94FA\u90E8\u95E8\u4E3B\u6570\u636E\u9EC4\u91D1\u8868+\u522B\u540D\u6620\u5C04\u8868+\u53E3\u5F84\u5B57\u5178RAG", model: "\u4E8B\u7406=\u67E5\u91CD\u4E0E\u53E3\u5F84\u4E00\u81F4\u6027\u89C4\u5219L2", infer: "\u63A8\u7406=\u7591\u4F3C\u91CD\u590D\u5BF9+\u53E3\u5F84\u504F\u5DEE\u5355[\u4EBA\u5BA1\u91C7\u7EB3]", l5: "\u5B57\u6BB5\uFF08\u7A0E\u53F7/\u8D26\u53F7/\u540D\u79F0\uFF09+Triple\uFF08\u4E3B\u4F53-\u522B\u540D-\u53E3\u5F84\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u91CD\u590D\u5BF9\uFF09" },
  { l2: "8.1 \u8D22\u52A1\u4E3B\u6570\u636E", a3: "\u4F9B\u5E94\u5546&\u5BA2\u6237\u6536\u4ED8\u6B3E\u8D26\u6237\u53D8\u66F4\u6838\u9A8C\uFF08\u53CD\u6B3A\u8BC8\uFF09", train: "\u8BAD\u7EC3=\u6B3A\u8BC8\u53D8\u66F4\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9E=\u4F9B\u5E94\u5546\u5BA2\u6237\u4E3B\u6863+\u8D26\u6237\u53D8\u66F4\u5386\u53F2+\u5DE5\u5546\u53D8\u66F4\u8868", model: "\u4E8B\u7406=\u8D26\u6237\u753B\u50CF\u6BD4\u5BF9\u89C4\u5219L2", infer: "\u63A8\u7406=\u53D8\u66F4\u98CE\u9669\u8BC4\u5206+\u56DE\u62E8\u6838\u9A8C\u5EFA\u8BAE[\u53D8\u66F4\u751F\u6548\u8D70\u5BA1\u6279\u6D41\u7559\u4EBA]", l5: "\u5B57\u6BB5\uFF08\u8D26\u53F7/\u5F00\u6237\u884C/\u53D8\u66F4\u65F6\u70B9\uFF09+Chunk\uFF08\u53D8\u66F4\u7533\u8BF7\u9644\u4EF6\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u6B21\u53D8\u66F4\u8BC4\u5206\uFF09" },
  { l2: "8.1 \u8D22\u52A1\u4E3B\u6570\u636E", a3: "\u5E97\u94FA&\u90E8\u95E8\u8D39\u7528\u5206\u644A\u4E0E\u76C8\u5229\u6838\u7B97\u6A21\u62DF", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u79DF\u91D1/\u4EBA\u529B/\u7BA1\u7406/\u7535\u5546\u8D39\u7528\u660E\u7EC6\u8868+\u5206\u644A\u53C2\u6570\u8868+\u5E97\u94FA\u5229\u6DA6\u8868", model: "\u4E8B\u7406=\u5206\u644A\u6A21\u62DF\u5668\uFF08\u89C4\u5219\u5F15\u64CEL1\uFF09", infer: "\u63A8\u7406=\u5206\u644A\u7ED3\u679C+\u5E97\u94FA\u76C8\u5229\u8BCA\u65AD[\u89C4\u5219\u5B9A\u7A3F\u7559\u4EBA]", l5: "\u5B57\u6BB5\uFF08\u8D39\u7528\u9879\xD7\u5E97\u94FA\xD7\u671F\u95F4\uFF09+\u5355\u6761\u8BED\u4E49\uFF08\u6BCF\u5E97\u94FA\u5206\u644A\u7EBF\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u5E97\u94FA\u76C8\u5229\u6A21\u62DF\u65B9\u6848\uFF09" },
  { l2: "8.1 \u8D22\u52A1\u4E3B\u6570\u636E", a3: "\u7528\u5370\u6587\u4EF6\u5408\u89C4\u6838\u9A8C\uFF08\u8F85\u52A9\uFF09", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u7528\u5370\u7533\u8BF7\u6587\u4EF6RAG+\u7528\u5370\u6743\u9650/\u5370\u7AE0\u7C7B\u578B\u672C\u4F53\u8868", model: "\u4E8B\u7406=\u7528\u5370\u5408\u89C4\u89C4\u5219L2\uFF08\u6743\u9650-\u7C7B\u578B\u5339\u914D\uFF09", infer: "\u63A8\u7406=\u6587\u4EF6\u6458\u8981+\u5408\u89C4\u6838\u9A8C\u5355[H2\xB7\u590D\u6838\u540E\u7528\u5370\uFF0C\u7269\u7406\u7528\u5370\u7559\u4EBA]", l5: "Chunk\uFF08\u7533\u8BF7\u6587\u4EF6\u6BB5\uFF09+Triple\uFF08\u7533\u8BF7\u4EBA-\u5370\u7AE0\u7C7B\u578B-\u6743\u9650\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u4EFD\u7533\u8BF7\u6838\u9A8C\u5355\uFF09" },
  { l2: "8.2 \u603B\u5E10\u53CA\u51ED\u8BC1\u5F15\u64CE", a3: "\u4E1A\u8D22\u79D1\u76EE\u667A\u80FD\u6620\u5C04", train: "\u8BAD\u7EC3=\u4EBA\u5DE5\u91C7\u7EB3\u6620\u5C04\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9E=\u4E1A\u52A1\u5355\u636E\u6458\u8981\u8868+\u79D1\u76EE\u8868+\u6838\u7B97\u7EF4\u5EA6\u8868+\u5386\u53F2\u6620\u5C04\u5BF9", model: "\u4E8B\u7406=\u6620\u5C04\u63A8\u8350\u6A21\u578B\uFF08\u8BED\u4E49+\u89C4\u5219\uFF0CL1\u2192L2\uFF09", infer: "\u63A8\u7406=\u6620\u5C04\u63A8\u8350+\u8986\u76D6\u7387\u8BCA\u65AD[\u91C7\u7EB3\u7559\u4EBA]", l5: "\u5B57\u6BB5\uFF08\u5355\u636E\u7C7B\u578B/\u6458\u8981\u2192\u79D1\u76EE\uFF09+Triple\uFF08\u5355\u636E-\u79D1\u76EE-\u7EF4\u5EA6\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u7B14\u6620\u5C04\u63A8\u8350\uFF09" },
  { l2: "8.2 \u603B\u5E10\u53CA\u51ED\u8BC1\u5F15\u64CE", a3: "\u4F1A\u8BA1\u51ED\u8BC1\u5F02\u5E38\u68C0\u6D4B\u4E0E\u62E6\u622A", train: "\u8BAD\u7EC3=\u5F02\u5E38\u51ED\u8BC1\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9E=\u51ED\u8BC1\u5168\u91CF\u8868+\u79D1\u76EE\u4F59\u989D\u8868+\u5F02\u5E38\u6848\u4F8B\u5E93", model: "\u4E8B\u7406=\u89C4\u5219+\u6A21\u578B\u53CC\u8F68L2\uFF08\u9519\u914D/\u501F\u8D37\u4E0D\u5E73/\u91CD\u590D/\u8DE8\u671F\uFF09", infer: "\u63A8\u7406=\u5F02\u5E38\u51ED\u8BC1\u5224\u5B9A+\u62E6\u622A\u5EFA\u8BAE[\u6458\u8981\u62BD\u68C0]", l5: "\u5B57\u6BB5\uFF08\u79D1\u76EE/\u501F\u8D37/\u91D1\u989D/\u65E5\u671F\uFF09+\u5355\u6761\u8BED\u4E49\uFF08\u51ED\u8BC1\u7279\u5F81\u9879\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u5F02\u5E38\u5224\u5B9A\uFF09" },
  { l2: "8.2 \u603B\u5E10\u53CA\u51ED\u8BC1\u5F15\u64CE", a3: "\u5173\u8D26\u68C0\u67E5\u6E05\u5355\u4E0E\u671F\u672B\u7ED3\u8F6C\u5EFA\u8BAE\uFF08\u8F85\u52A9\uFF09", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u5173\u8D26\u4EFB\u52A1\u5E93+\u672A\u8FC7\u8D26/\u6302\u8D26\u660E\u7EC6\u8868", model: "\u4E8B\u7406=\u6E05\u5355\u751F\u6210\u6A21\u677FL1", infer: "\u63A8\u7406=\u6708\u7ED3\u68C0\u67E5\u6E05\u5355+\u7ED3\u8F6C\u5EFA\u8BAE\u8349\u7A3F[\u7ED3\u8D26\u786E\u8BA4\u7559\u4EBA]", l5: "\u5355\u6761\u8BED\u4E49\uFF08\u68C0\u67E5\u9879\uFF09+Chunk\uFF08\u7ED3\u8F6C\u8BF4\u660E\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u6708\u7ED3\u8D26\u5305\uFF09" },
  { l2: "8.2 \u603B\u5E10\u53CA\u51ED\u8BC1\u5F15\u64CE", a3: "\u5F80\u6765\u8D26\u9F84\u4E0E\u957F\u671F\u6302\u8D26\u6E05\u7406\u5EFA\u8BAE\uFF08\u8F85\u52A9\uFF09", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u5F80\u6765\u660E\u7EC6\u8868+\u8D26\u9F84\u5206\u6BB5\u8868+\u51FD\u8BC1\u6A21\u677FRAG", model: "\u4E8B\u7406=\u8D26\u9F84\u5206\u6790\u89C4\u5219L1", infer: "\u63A8\u7406=\u6E05\u7406\u5EFA\u8BAE\u6E05\u5355+\u51FD\u8BC1\u8349\u7A3F[\u6E05\u7406\u52A8\u4F5C\u7559\u4EBA]", l5: "\u5B57\u6BB5\uFF08\u5F80\u6765\u6237/\u8D26\u9F84/\u4F59\u989D\uFF09+Chunk\uFF08\u51FD\u8BC1\u51FD\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u6237\u6E05\u7406\u5EFA\u8BAE\uFF09" },
  { l2: "8.3 \u6863\u6848\u7BA1\u7406", a3: "\u4F1A\u8BA1\u6863\u6848\u667A\u80FD\u91C7\u96C6\u4E0E\u81EA\u52A8\u5206\u7C7B\u5F52\u6863", train: "\u8BAD\u7EC3=OCR\u5206\u7C7B\u6807\u6CE8\u6837\u672C", fact: "\u4E8B\u5B9E=\u6863\u6848\u5F71\u50CF\u5E93\uFF08\u51ED\u8BC1/\u53D1\u7968/\u5408\u540C/\u62A5\u8868\uFF09+\u5143\u6570\u636E\u8868", model: "\u4E8B\u7406=\u5206\u7C7B\u5F52\u6863\u89C4\u5219+\u62BD\u53D6\u6A21\u677FL1\u2192L2", infer: "\u63A8\u7406=\u5206\u7C7B\u7ED3\u679C+\u5143\u6570\u636E\u62BD\u53D6[\u6458\u8981\u62BD\u68C0]", l5: "Chunk\uFF08\u5F71\u50CF\u9875\uFF09+\u5B57\u6BB5\uFF08\u6863\u6848\u5143\u6570\u636E\u56DB\u8981\u7D20\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u4EF6\u6863\u6848\u5206\u7C7B\uFF09" },
  { l2: "8.3 \u6863\u6848\u7BA1\u7406", a3: "\u6863\u6848\u5230\u671F\u9274\u5B9A\u4E0E\u9500\u6BC1\u5408\u89C4\uFF08\u8F85\u52A9\uFF09", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u6863\u6848\u76EE\u5F55\u8868+\u4FDD\u7BA1\u671F\u9650\u6CD5\u89C4\u672C\u4F53", model: "\u4E8B\u7406=\u5230\u671F\u9274\u5B9A\u89C4\u5219L2", infer: "\u63A8\u7406=\u5230\u671F\u9884\u8B66+\u9500\u6BC1\u9274\u5B9A\u610F\u89C1\u8349\u7A3F[H2\xB7\u9500\u6BC1\u5BA1\u6279\u4E0E\u7269\u7406\u9500\u6BC1\u7559\u4EBA]", l5: "\u5B57\u6BB5\uFF08\u6863\u53F7/\u671F\u9650/\u5230\u671F\u65E5\uFF09+Triple\uFF08\u6863\u6848-\u671F\u9650-\u6CD5\u89C4\u4F9D\u636E\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u5377\u9274\u5B9A\u610F\u89C1\uFF09" },
  { l2: "8.3 \u6863\u6848\u7BA1\u7406", a3: "\u4F1A\u8BA1\u6863\u6848\u667A\u80FD\u68C0\u7D22\u4E0E\u95EE\u7B54", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08\u7EAF\u68C0\u7D22\uFF09", fact: "\u4E8B\u5B9E=\u6863\u6848\u5143\u6570\u636E\u672C\u4F53+\u5168\u6587RAG\u5E93\uFF08\u4F9D\u8D56A01\u91C7\u96C6\uFF09", model: "\u4E8B\u7406=\u68C0\u7D22\u95EE\u7B54Agent\uFF08RAG\uFF0CL1\u2192L2\uFF09", infer: "\u63A8\u7406=\u95EE\u7B54\u7ED3\u679C+\u501F\u9605\u63A8\u8350[\u5F15\u7528\u6EAF\u6E90]", l5: "Chunk\uFF08\u6863\u6848\u5168\u6587\u6BB5\uFF09+Triple\uFF08\u6863\u6848-\u4E8B\u4EF6-\u4E3B\u4F53\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u6B21\u95EE\u7B54\u5E26\u5F15\u7528\uFF09" },
  { l2: "8.3 \u6863\u6848\u7BA1\u7406", a3: "\u5BA1\u8BA1\u68C0\u67E5\u53D6\u8BC1\u652F\u6491\uFF08\u8F85\u52A9\uFF09", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08\u7EAF\u68C0\u7D22\uFF09", fact: "\u4E8B\u5B9E=\u6863\u6848RAG+\u51ED\u8BC1-\u8D26\u8868\u5173\u8054GraphRAG", model: "\u4E8B\u7406=\u8BC1\u636E\u94FE\u68C0\u7D22\u6A21\u677FL1", infer: "\u63A8\u7406=\u8BC1\u636E\u94FE\u6C47\u7F16+\u5E95\u7A3F\u5EFA\u8BAE[\u6210\u6587\u8D23\u4EFB\u7559\u4EBA]", l5: "Triple\uFF08\u51ED\u8BC1-\u79D1\u76EE-\u5355\u636E-\u6863\u6848\u94FE\uFF09+Chunk\uFF08\u5E95\u7A3F\u6BB5\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u4E8B\u9879\u8BC1\u636E\u5305\uFF09" },
  { l2: "8.4 \u5408\u5E76\u62A5\u8868", a3: "\u5408\u5E76\u8303\u56F4\u4E0E\u6295\u8D44\u5173\u7CFB\u6821\u9A8C", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u80A1\u6743\u7ED3\u6784\u8868+\u6295\u8D44\u534F\u8BAERAG+\u516C\u53F8\u4E3B\u6863", model: "\u4E8B\u7406=\u5E76\u8868\u8303\u56F4\u5224\u5B9A\u89C4\u5219L1\u2192L2\uFF08\u6301\u80A1/\u63A7\u5236\uFF09", infer: "\u63A8\u7406=\u8303\u56F4\u53D8\u5316\u5EFA\u8BAE+\u5173\u7CFB\u5B8C\u6574\u6027\u6821\u9A8C\u5355[\u4EBA\u5BA1]", l5: "Triple\uFF08\u6BCD-\u5B50-\u6301\u80A1\u6BD4-\u5E76\u8868\u6807\u5FD7\uFF09+Chunk\uFF08\u534F\u8BAE\u6761\u6B3E\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u6B21\u80A1\u6743\u53D8\u52A8\u6821\u9A8C\uFF09" },
  { l2: "8.4 \u5408\u5E76\u62A5\u8868", a3: "\u62B5\u9500\u5206\u5F55\u667A\u80FD\u751F\u6210\u4E0E\u5408\u5E76\u52FE\u7A3D", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u5185\u90E8\u4EA4\u6613\u5BF9\u8D26\u8868+\u5408\u5E76\u5DE5\u4F5C\u5E95\u7A3F", model: "\u4E8B\u7406=\u62B5\u9500\u5206\u5F55\u751F\u6210\u89C4\u5219L1\u2192L2\uFF08\u4EA4\u6613/\u5F80\u6765/\u6295\u8D44\u4E09\u7C7B\u62B5\u9500\uFF09", infer: "\u63A8\u7406=\u62B5\u9500\u5206\u5F55\u5EFA\u8BAE+\u52FE\u7A3D\u5DEE\u5F02\u5B9A\u4F4D[\u5173\u8D26\u786E\u8BA4\u7559\u4EBA]", l5: "\u5B57\u6BB5\uFF08\u4EA4\u6613\u65B9/\u79D1\u76EE/\u91D1\u989D\uFF09+Triple\uFF08\u5185\u90E8\u4EA4\u6613\u5BF9\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u7B14\u62B5\u9500\u5206\u5F55\uFF09" },
  { l2: "8.4 \u5408\u5E76\u62A5\u8868", a3: "\u5408\u5E76\u62A5\u8868\u5BA1\u9605\u5F02\u5E38\u68C0\u6D4B", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u5408\u5E76\u62A5\u8868\u5168\u91CF+\u524D\u671F\u5BF9\u6BD4\u8868+\u52FE\u7A3D\u89C4\u5219\u5E93", model: "\u4E8B\u7406=\u5BA1\u9605\u5F02\u5E38\u68C0\u6D4B\u6A21\u578BL1\u2192L2\uFF08\u52FE\u7A3D/\u6CE2\u52A8/\u91CD\u5206\u7C7B\uFF09", infer: "\u63A8\u7406=\u5BA1\u9605\u5F02\u5E38\u6E05\u5355[\u4EBA\u5BA1]", l5: "\u5B57\u6BB5\uFF08\u62A5\u8868\u9879\u76EE/\u53D8\u52A8\u989D\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u6761\u52FE\u7A3D\u5F02\u5E38\uFF09" },
  { l2: "8.4 \u5408\u5E76\u62A5\u8868", a3: "\u9644\u6CE8\u62AB\u9732\u5E95\u7A3F\u751F\u6210\u4E0E\u53E3\u5F84\u6838\u9A8C\uFF08\u8F85\u52A9\uFF09", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u9644\u6CE8\u6A21\u677FRAG+\u62AB\u9732\u53E3\u5F84\u672C\u4F53\uFF08\u5171\u4EAB8.5-A01\uFF09+\u5408\u5E76\u5E95\u7A3F\u6570\u636E", model: "\u4E8B\u7406=\u62AB\u9732\u5408\u89C4\u89C4\u5219L2", infer: "\u63A8\u7406=\u9644\u6CE8\u8349\u7A3F+\u53E3\u5F84\u6838\u9A8C\u5355[H2\xB7\u5B9A\u7A3F\u4E0E\u62AB\u9732\u7559\u4EBA]", l5: "Chunk\uFF08\u9644\u6CE8\u6BB5\uFF09+Triple\uFF08\u62AB\u9732\u9879-\u53E3\u5F84-\u51C6\u5219\u4F9D\u636E\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u9644\u6CE8\u9879\u6838\u9A8C\uFF09" },
  { l2: "8.5 \u7BA1\u7406\u62A5\u8868", a3: "\u7BA1\u7406\u62A5\u8868\u6307\u6807\u4F53\u7CFB\u672C\u4F53\uFF08\u6218\u7565\u5FC5\u5EFA\uFF09", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u6307\u6807/\u7EF4\u5EA6/\u53E3\u5F84/\u5206\u644A\u89C4\u5219\u56DB\u672C\u4F53\u8868\uFF08\u5168\u57DF\u7EDF\u4E00\u6E90\uFF09", model: "\u4E8B\u7406=\u6307\u6807\u4F53\u7CFB\u672C\u4F53L2\uFF08\u6536\u5165\u2212\u6210\u672C=\u6BDB\u5229\uFF0C\u6BDB\u5229\u2212\u8D39\u7528=\u5229\u6DA6\u4F20\u5BFC\u94FE\uFF09", infer: "\u63A8\u7406=\u53E3\u5F84\u6CE8\u518C\u4E0E\u673A\u5668\u6821\u9A8C\u670D\u52A1\u8F93\u51FA[\u53E3\u5F84\u53D8\u66F4\u5355\xB7\u4EBA\u5BA1]", l5: "Triple\uFF08\u6307\u6807-\u7EF4\u5EA6-\u53E3\u5F84-\u5206\u644A\u89C4\u5219\uFF09+\u5B57\u6BB5\uFF08\u6307\u6807\u53E3\u5F84\u5361\uFF09+\u5355\u6761\u8BED\u4E49\uFF08\u53E3\u5F84\u53D8\u66F4\u5355\uFF09" },
  { l2: "8.5 \u7BA1\u7406\u62A5\u8868", a3: "\u7EBF\u4E0A\u7EBF\u4E0B\u62A5\u8868\u53E3\u5F84\u4E00\u81F4\u6027\u8BCA\u65AD", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u7EBF\u4E0BExcel\u5E95\u7A3F\u4E0E\u7EBF\u4E0ABI\u6307\u6807\u503C\u53CC\u8868", model: "\u4E8B\u7406=\u53E3\u5F84\u4E00\u81F4\u6027\u6821\u9A8C\u89C4\u5219L2\uFF08\u6D88\u8D39A01\u672C\u4F53\uFF09", infer: "\u63A8\u7406=\u5DEE\u5F02\u5B9A\u4F4D\u62A5\u544A\uFF08\u53E3\u5F84\u6F02\u79FB/\u53D6\u6570\u65F6\u70B9/\u7EF4\u5EA6\u4E0D\u4E00\u81F4\uFF09[\u4EBA\u5BA1]", l5: "\u5B57\u6BB5\uFF08\u6307\u6807/\u6765\u6E90/\u65F6\u70B9/\u503C\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u6307\u6807\u5DEE\u5F02\u8BCA\u65AD\uFF09" },
  { l2: "8.5 \u7BA1\u7406\u62A5\u8868", a3: "\u7BA1\u62A5\u5F02\u52A8\u5F52\u56E0\u4E0E\u7ECF\u8425\u89E3\u8BFB", train: "\u8BAD\u7EC3=\u5386\u53F2\u5F02\u52A8\u5F52\u56E0\u6848\u4F8B\u96C6", fact: "\u4E8B\u5B9E=\u7BA1\u62A5\u6570+\u6307\u6807\u6811\u672C\u4F53+8.6\u5F52\u56E0\u8F93\u51FA\u8868", model: "\u4E8B\u7406=\u5F52\u56E0\u94FE\u63D0\u793A\u8BCDL1", infer: "\u63A8\u7406=\u5F02\u52A8\u5F52\u56E0+\u7ECF\u8425\u89E3\u8BFB\u62A5\u544A[\u6458\u8981\u62BD\u68C0]", l5: "\u5B57\u6BB5\uFF08\u6307\u6807\u7011\u5E03\u53D8\u52A8\uFF09+Chunk\uFF08\u5F52\u56E0\u53D9\u4E8B\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u6307\u6807\u5F02\u52A8\u5F52\u56E0\uFF09" },
  { l2: "8.5 \u7BA1\u7406\u62A5\u8868", a3: "\u7075\u6D3B\u62A5\u8868\u81EA\u7136\u8BED\u8A00\u53D6\u6570NL2SQL\uFF08\u8F85\u52A9\uFF09", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u8BED\u4E49\u5C42\uFF08\u8868/\u5B57\u6BB5/\u53E3\u5F84\u6620\u5C04\uFF0C\u4F9D\u8D56A01\u672C\u4F53\uFF09", model: "\u4E8B\u7406=NL2SQL\u89E3\u6790\u6A21\u578BL1", infer: "\u63A8\u7406=\u53D6\u6570SQL+\u7ED3\u679C\u8868[\u7ED3\u679C\u4EBA\u6838]", l5: "\u5B57\u6BB5\uFF08\u8BED\u4E49\u6620\u5C04\u9879\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u6B21\u53D6\u6570\u95EE\u7B54\uFF09" },
  { l2: "8.6 \u7ED3\u7B97\u7BA1\u7406", a3: "\u7ED3\u7B97\u5BF9\u8D26\u5DEE\u5F02\u5F52\u56E0\uFF08\u5BA2\u6237\u5BF9\u8D26+\u7535\u5546\u4E09\u65B9\u7A3D\u6838\uFF09", train: "\u8BAD\u7EC3=\u5DEE\u5F02\u7C7B\u578B\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9E=\u5E73\u53F0\u8D26\u5355/OMS\u8BA2\u5355/\u94F6\u884C\u56DE\u6B3E\u4E09\u65B9\u8868+\u5BA2\u6237\u5BF9\u8D26\u5355+\u5386\u53F2\u5DEE\u5F02\u6848\u4F8B\u5E93", model: "\u4E8B\u7406=\u4E09\u65B9\u52FE\u7A3D\u89C4\u5219L2+\u5DEE\u5F02\u5F52\u56E0\u6A21\u578B", infer: "\u63A8\u7406=\u5DEE\u5F02\u5F52\u56E0\u5355[\u5BF9\u8D26\u5458\u786E\u8BA4]", l5: "\u5B57\u6BB5\uFF08\u5355\u53F7/\u91D1\u989D/\u65F6\u70B9\u4E09\u65B9\uFF09+Triple\uFF08\u5355-\u5355-\u6B3E\u52FE\u7A3D\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u7B14\u5DEE\u5F02\u5F52\u56E0\uFF09" },
  { l2: "8.6 \u7ED3\u7B97\u7BA1\u7406", a3: "\u5E94\u6536\u574F\u8D26\u98CE\u9669\u8BC4\u5206", train: "\u8BAD\u7EC3=\u5386\u53F2\u574F\u8D26\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9E=\u5E94\u6536\u8D26\u9F84\u8868+\u56DE\u6B3E\u6D41\u6C34+\u5BA2\u6237\u4FE1\u7528\u8868", model: "\u4E8B\u7406=\u574F\u8D26\u8BC4\u5206\u6A21\u578BL1\u2192L2+\u8BA1\u63D0\u77E9\u9635\u89C4\u5219", infer: "\u63A8\u7406=\u574F\u8D26\u6982\u7387\u5206+\u8BA1\u63D0\u5EFA\u8BAE\u53C2\u8003[\u8D22\u52A1\u5BA1\u5B9A]", l5: "\u5B57\u6BB5\uFF08\u5BA2\u6237/\u8D26\u9F84/\u56DE\u6B3E\u884C\u4E3A\u7279\u5F81\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u5BA2\u6237\u8BC4\u5206\u5361\uFF09" },
  { l2: "8.6 \u7ED3\u7B97\u7BA1\u7406", a3: "\u8FDB\u9879\u53D1\u7968\u8BC6\u522B\u9A8C\u771F\u67E5\u91CD", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u53D1\u7968\u5F71\u50CFRAG\u5E93+\u7A0E\u5C40\u67E5\u9A8C\u901A\u9053+\u5386\u53F2\u53D1\u7968\u5E93[\u67E5\u91CD]+\u7A0E\u52A1\u9ED1\u540D\u5355\u8868", model: "\u4E8B\u7406=\u53D1\u7968\u5408\u89C4\u89C4\u5219L2\uFF08\u8FDE\u53F7/\u91CD\u590D/\u9A8C\u771F\uFF09", infer: "\u63A8\u7406=\u9A8C\u771F\u67E5\u91CD\u7ED3\u8BBA[\u6458\u8981\u62BD\u68C0]", l5: "Chunk\uFF08\u5F71\u50CF\u9875\uFF09+\u5B57\u6BB5\uFF08\u53D1\u7968\u4E03\u8981\u7D20\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u7968\u9A8C\u771F\u7ED3\u8BBA\uFF09" },
  { l2: "8.6 \u7ED3\u7B97\u7BA1\u7406", a3: "\u4E09\u5355\u5339\u914D\uFF08\u8BA2\u5355-\u6536\u8D27-\u53D1\u7968\uFF09", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=PO\u8BA2\u5355/\u6536\u8D27\u5355/\u53D1\u7968\u4E09\u8868+\u5BB9\u5DEE\u53C2\u6570\u8868", model: "\u4E8B\u7406=\u4E09\u5355\u5339\u914D\u89C4\u5219L2\uFF08\u4EF7/\u91CF\u5BB9\u5DEE\uFF09", infer: "\u63A8\u7406=\u5339\u914D\u5224\u5B9A+\u5DEE\u5F02\u5904\u7F6E\u5EFA\u8BAE[\u5E94\u4ED8\u786E\u8BA4\u4EBA\u5BA1]", l5: "\u5B57\u6BB5\uFF08\u5355\u53F7/\u6570\u91CF/\u5355\u4EF7/\u91D1\u989D\uFF09+Triple\uFF08\u8BA2\u5355-\u6536\u8D27-\u53D1\u7968\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u5355\u5339\u914D\u5224\u5B9A\uFF09" },
  { l2: "8.6 \u7ED3\u7B97\u7BA1\u7406", a3: "\u5B58\u8D27\u6210\u672C\u6BDB\u5229\u7387\u5F52\u56E0", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u6210\u672C\u7ED3\u8F6C\u6D41\u6C34+\u5E93\u5B58\u8868+\u6BDB\u5229\u6307\u6807\u53E3\u5F84\uFF08A01\u672C\u4F53\uFF09", model: "\u4E8B\u7406=\u6BDB\u5229\u7387\u5DEE\u5F02\u5206\u89E3\u6A21\u578BL1\u2192L2\uFF08\u6B3E\u5F0F/\u95E8\u5E97/\u6E20\u9053\uFF09", infer: "\u63A8\u7406=\u6BDB\u5229\u7387\u5F52\u56E0\u62A5\u544A[\u4F9B8.5-A03\u6D88\u8D39]", l5: "\u5B57\u6BB5\uFF08\u6B3E\u5F0F/\u95E8\u5E97/\u6E20\u9053\u6BDB\u5229\u7387\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u6B3E\u5F0F\u5F52\u56E0\u9879\uFF09" },
  { l2: "8.6 \u7ED3\u7B97\u7BA1\u7406", a3: "\u5B58\u8D27\u8DCC\u4EF7\u51C6\u5907\u5EFA\u8BAE", train: "\u8BAD\u7EC3=\u5386\u53F2\u8BA1\u63D0\u5BA1\u5B9A\u96C6", fact: "\u4E8B\u5B9E=\u5E93\u9F84/\u52A8\u9500/\u53EF\u53D8\u73B0\u51C0\u503C\u8868+\u552E\u4EF7\u6D41\u6C34", model: "\u4E8B\u7406=\u8DCC\u4EF7\u8BA1\u63D0\u6D4B\u7B97\u89C4\u5219L1\u2192L2", infer: "\u63A8\u7406=\u8DCC\u4EF7\u8BA1\u63D0\u5EFA\u8BAE[\u8BA1\u63D0\u5BA1\u5B9A\u7559\u4EBA]", l5: "\u5B57\u6BB5\uFF08SKU\u5E93\u9F84/\u52A8\u9500/NRV\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCFSKU\u8BA1\u63D0\u5EFA\u8BAE\uFF09" },
  { l2: "8.6 \u7ED3\u7B97\u7BA1\u7406", a3: "\u6536\u5165\u786E\u8BA4\u5224\u5B9A", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u591A\u6E20\u9053\u8BA2\u5355/\u9000\u8D27/\u8FD4\u70B9\u8868+\u6536\u5165\u51C6\u5219\u4E94\u6B65\u6CD5\u672C\u4F53", model: "\u4E8B\u7406=\u6536\u5165\u786E\u8BA4\u5224\u5B9A\u89C4\u5219L2\uFF08\u65F6\u70B9/\u91D1\u989D/\u9000\u8D27\u8FD4\u70B9\u51C6\u5907\uFF09", infer: "\u63A8\u7406=\u6536\u5165\u786E\u8BA4\u5224\u5B9A\u5355[\u8D22\u52A1\u5BA1\u5B9A]", l5: "Triple\uFF08\u8BA2\u5355-\u5C65\u7EA6-\u6536\u6B3E\u4E8B\u4EF6\u94FE\uFF09+\u5B57\u6BB5\uFF08\u786E\u8BA4\u65F6\u70B9/\u91D1\u989D\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u8BA2\u5355\u5224\u5B9A\uFF09" },
  { l2: "8.7 \u8D44\u91D1\u7BA1\u7406", a3: "\u4ED8\u6B3E\u5BA1\u6838\u667A\u80FD\u6838\u9A8C", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u4ED8\u6B3E\u7533\u8BF7\u5355\u636ERAG+\u5408\u540C/\u53D1\u7968/\u4E09\u5355\u4E8B\u5B9E+\u4F9B\u5E94\u5546\u8D26\u6237\u8868", model: "\u4E8B\u7406=\u4ED8\u6B3E\u5408\u89C4\u6838\u9A8C\u89C4\u5219L2", infer: "\u63A8\u7406=\u6838\u9A8C\u610F\u89C1+\u4ED8\u6B3E\u6458\u8981[H1\xB7AI\u53EA\u505A\u6458\u8981\u6838\u9A8C\uFF0C\u652F\u4ED8\u6267\u884C\u7559\u4EBA]", l5: "Chunk\uFF08\u5355\u636E\u6458\u8981\u6BB5\uFF09+\u5B57\u6BB5\uFF08\u4ED8\u6B3E\u8981\u7D20\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u7B14\u4ED8\u6B3E\u6838\u9A8C\u5355\uFF09" },
  { l2: "8.7 \u8D44\u91D1\u7BA1\u7406", a3: "\u4ED8\u6B3E\u6392\u7A0B\u4E0E\u4ED8\u6B3E\u6761\u6B3E\u4F18\u5316", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u73B0\u91D1\u5934\u5BF8\u8868+\u5E94\u4ED8\u8D26\u9F84\u8868+\u5408\u540C\u6761\u6B3E\u5E93\uFF08\u6298\u6263\u7A97\u53E3\uFF09", model: "\u4E8B\u7406=\u6392\u7A0B\u4F18\u5316\u6A21\u578BL1\uFF08\u4F18\u5148\u7EA7/\u65E9\u4ED8\u6298\u6263\u6355\u83B7\uFF09", infer: "\u63A8\u7406=\u4ED8\u6B3E\u6392\u7A0B\u5EFA\u8BAE[\u91C7\u7EB3\u7559\u4EBA]", l5: "\u5B57\u6BB5\uFF08\u4ED8\u6B3E\u9879/\u5230\u671F/\u6298\u6263\u7A97\u53E3\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u671F\u6392\u7A0B\u65B9\u6848\uFF09" },
  { l2: "8.7 \u8D44\u91D1\u7BA1\u7406", a3: "\u8D44\u91D1\u6C60\u5934\u5BF8\u9884\u6D4B\u4E0E\u5F52\u96C6\u5EFA\u8BAE", train: "\u8BAD\u7EC3=\u5386\u53F2\u5934\u5BF8\u65F6\u5E8F\u6837\u672C", fact: "\u4E8B\u5B9E=\u94F6\u884C\u6D41\u6C34+\u8D26\u6237\u4F59\u989D\u8868+\u8D44\u91D1\u8BA1\u5212\u8868", model: "\u4E8B\u7406=\u5934\u5BF8\u9884\u6D4B\u6A21\u578B+\u5F52\u96C6\u89C4\u5219L2", infer: "\u63A8\u7406=\u65E5\u5934\u5BF8\u9884\u6D4B+\u5F52\u96C6\u4E0B\u62E8\u5EFA\u8BAE[H1\xB7\u5212\u6B3E\u6267\u884C\u7559\u4EBA]", l5: "\u5B57\u6BB5\uFF08\u8D26\u6237/\u65E5\u4F59\u989D\u5E8F\u5217\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u65E5\u5934\u5BF8\u4E0E\u5F52\u96C6\u5EFA\u8BAE\uFF09" },
  { l2: "8.7 \u8D44\u91D1\u7BA1\u7406", a3: "\u94F6\u884C\u8D26\u6237\u76D1\u6D4B\u4E0E\u5F02\u5E38\u9884\u8B66", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u8D26\u6237\u53F0\u8D26+\u94F6\u884C\u6D41\u6C34+\u5F00\u9500\u6237\u8BB0\u5F55\u8868", model: "\u4E8B\u7406=\u8D26\u6237\u5408\u89C4\u4E0E\u5F02\u5E38\u6D41\u6C34\u89C4\u5219L2\uFF08\u95F2\u7F6E/\u7761\u7720/\u5F02\u5E38\uFF09", infer: "\u63A8\u7406=\u8D26\u6237\u5F02\u5E38\u9884\u8B66\u5355[H2\xB7\u5904\u7F6E\u7559\u4EBA]", l5: "\u5B57\u6BB5\uFF08\u8D26\u6237/\u6D41\u6C34\u7279\u5F81\uFF09+Triple\uFF08\u8D26\u6237-\u4E3B\u4F53-\u72B6\u6001\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u6761\u5F02\u5E38\u9884\u8B66\uFF09" },
  { l2: "8.7 \u8D44\u91D1\u7BA1\u7406", a3: "\u94F6\u4F01\u5BF9\u8D26\u4E0E\u672A\u8FBE\u8D26\u9879\u5F52\u56E0", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u94F6\u884C\u5BF9\u8D26\u5355+\u8D26\u9762\u4F59\u989D\u8868", model: "\u4E8B\u7406=\u4F59\u989D\u8C03\u8282\u4E0E\u672A\u8FBE\u5F52\u56E0\u89C4\u5219L1\u2192L2", infer: "\u63A8\u7406=\u4F59\u989D\u8C03\u8282\u8868+\u672A\u8FBE\u8D26\u9879\u5F52\u56E0[\u6708\u672B\u4EBA\u6838]", l5: "\u5B57\u6BB5\uFF08\u6D41\u6C34/\u8D26\u9762\u989D\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u7B14\u672A\u8FBE\u8D26\u9879\u5F52\u56E0\uFF09" },
  { l2: "8.8 \u7A0E\u52A1\u7BA1\u7406", a3: "\u9500\u9879\u7A0E\u7801\u5339\u914D\u4E0E\u5F00\u7968\u6838\u9A8C", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u5546\u54C1\u4E3B\u6570\u636E\uFF086.1\u5206\u7C7B\u5C5E\u6027\uFF09+\u7A0E\u6536\u5206\u7C7B\u7F16\u7801\u8868+\u5F00\u7968\u6D41\u6C34", model: "\u4E8B\u7406=\u7A0E\u7801\u5339\u914D\u89C4\u5219L2+\u5F00\u7968\u5F02\u5E38\u68C0\u6D4B\uFF08\u4F5C\u5E9F/\u7EA2\u51B2/\u989D\u5EA6\uFF09", infer: "\u63A8\u7406=\u7A0E\u7801\u5339\u914D\u5EFA\u8BAE+\u5F02\u5E38\u6E05\u5355[H2\xB7\u5F00\u7968\u6267\u884C\u7559\u4EBA]", l5: "Triple\uFF08\u5546\u54C1-\u7A0E\u7801-\u7A0E\u7387\uFF09+\u5B57\u6BB5\uFF08\u5F00\u7968\u8981\u7D20\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u7968\u5339\u914D/\u5F02\u5E38\u5224\u5B9A\uFF09" },
  { l2: "8.8 \u7A0E\u52A1\u7BA1\u7406", a3: "\u7EB3\u7A0E\u7533\u62A5\u5E95\u7A3F\u751F\u6210\u4E0E\u7A0E\u8D1F\u6D4B\u7B97", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u5404\u7A0E\u79CD\u7533\u62A5\u8868\u5F0F+\u53D1\u7968\u6C47\u603B\u8868+\u8D26\u8F7D\u6570\u636E+\u7A0E\u6536\u4F18\u60E0\u653F\u7B56RAG", model: "\u4E8B\u7406=\u7533\u62A5\u52FE\u7A3D\u89C4\u5219L2+\u7A0E\u8D1F\u6D4B\u7B97\u6A21\u578B", infer: "\u63A8\u7406=\u7533\u62A5\u5E95\u7A3F\u8349\u7A3F+\u7A0E\u8D1F\u6D4B\u7B97[H1\xB7\u7533\u62A5\u63D0\u4EA4\u4E0E\u6CD5\u5B9A\u8D23\u4EFB\u7559\u4EBA]", l5: "Chunk\uFF08\u653F\u7B56\u4E0E\u5E95\u7A3F\u6BB5\uFF09+\u5B57\u6BB5\uFF08\u7A0E\u79CD/\u7A0E\u57FA/\u7A0E\u989D\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u7A0E\u79CD\u6BCF\u671F\u5E95\u7A3F\uFF09" },
  { l2: "9.1 \u7EC4\u7EC7\u7BA1\u7406", a3: "\u7EC4\u7EC7\u6807\u7B7E\u667A\u80FD\u751F\u6210\u4E0E\u7EF4\u62A4", train: "\u8BAD\u7EC3=\u6807\u7B7E\u6807\u6CE8\u6837\u672C", fact: "\u4E8B\u5B9E=\u7EC4\u7EC7\u67B6\u6784\u6811+\u5E97\u6548\u68AF\u961F+\u4EBA\u5458\u7ED3\u6784+\u533A\u57DF\u5546\u5708\u8868", model: "\u4E8B\u7406=\u7EC4\u7EC7\u6807\u7B7E\u751F\u6210\u89C4\u5219L1\u2192L2", infer: "\u63A8\u7406=\u7EC4\u7EC7\u6807\u7B7E\u96C6+\u7EF4\u62A4\u5EFA\u8BAE[\u91C7\u7EB3\u7559\u4EBA]", l5: "\u5355\u6761\u8BED\u4E49\uFF08\u6BCF\u6807\u7B7E\u5B9A\u4E49\uFF09+Triple\uFF08\u7EC4\u7EC7\u8282\u70B9-\u6807\u7B7E-\u4F9D\u636E\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u6B21\u6807\u7B7E\u66F4\u65B0\uFF09" },
  { l2: "9.1 \u7EC4\u7EC7\u7BA1\u7406", a3: "\u8425\u8FD0\u7BA1\u5E97\u7F16\u5236\u6D4B\u7B97\uFF08\u5F85\u4E1A\u52A1\u786E\u8BA4\uFF09", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u5E97\u6548\u5BA2\u6D41\u9884\u6D4B+\u8425\u4E1A\u9762\u79EF\u4E1A\u6001+\u5C97\u804C\u5E8F\u5217+\u6392\u73ED\u7EA6\u675F\u8868", model: "\u4E8B\u7406=\u7F16\u5236\u6D4B\u7B97\u6A21\u578BL2\uFF08\u4EBA\u6548\u6BD4\u7EA6\u675F\uFF09", infer: "\u63A8\u7406=\u7F16\u5236\u5EFA\u8BAE\u65B9\u6848[H1\xB7\u4E1A\u52A1\u786E\u8BA4+\u5BA1\u6279\u7559\u4EBA]", l5: "\u5B57\u6BB5\uFF08\u5E97\u94FA/\u5C97\u4F4D/\u7F16\u5236\u6570\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u5E97\u94FA\u7F16\u5236\u65B9\u6848\uFF09" },
  { l2: "9.2 \u4EBA\u5458\u7BA1\u7406", a3: "\u4EBA\u4E8B\u6D41\u7A0B\u5F02\u5E38\u68C0\u6D4B", train: "\u8BAD\u7EC3=\u5F02\u5E38\u6D41\u7A0B\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9E=\u5165\u8F6C\u8C03\u79BB\u6D41\u7A0B\u65E5\u5FD7+\u8282\u70B9\u65F6\u6548+\u6750\u6599\u5B8C\u5907\u6027\u8868", model: "\u4E8B\u7406=\u6D41\u7A0B\u5F02\u5E38\u89C4\u5219L2", infer: "\u63A8\u7406=\u6D41\u7A0B\u5F02\u5E38\u5DE5\u5355[H2\xB7\u590D\u6838\u540E\u5904\u7F6E\uFF08\u6D89\u5458\u5DE5\u6743\u76CA\uFF09]", l5: "\u5B57\u6BB5\uFF08\u8282\u70B9/\u65F6\u6548/\u5B8C\u5907\u6027\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u5F02\u5E38\u4E8B\u4EF6\uFF09" },
  { l2: "9.2 \u4EBA\u5458\u7BA1\u7406", a3: "\u79BB\u804C\u98CE\u9669\u9884\u8B66\u4E0E\u4FDD\u7559\u5EFA\u8BAE", train: "\u8BAD\u7EC3=\u5386\u53F2\u79BB\u804C\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9E=\u8003\u52E4\u8282\u5F8B/\u7EE9\u6548\u8D70\u52BF/\u85AA\u916C\u53D8\u5316/\u6392\u73ED\u8D1F\u8377\u7279\u5F81\u8868[H2\xB7HRBP\u884C\u7EA7\u9650\u6240\u8F96]", model: "\u4E8B\u7406=\u79BB\u804C\u98CE\u9669\u9884\u6D4B\u6A21\u578BL2", infer: "\u63A8\u7406=\u98CE\u9669\u5206+\u4FDD\u7559\u5EFA\u8BAE[H1\xB7\u7559\u4EFB\u51B3\u7B56\u7559\u4EBA]", l5: "\u5B57\u6BB5\uFF08\u4EBA\u5458\u98CE\u9669\u7279\u5F81\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u5458\u5DE5\u9884\u8B66\u5355\uFF09" },
  { l2: "9.2 \u4EBA\u5458\u7BA1\u7406", a3: "\u5458\u5DE5\u6863\u6848\u4E3B\u6570\u636E\u8D28\u91CF\u68C0\u6D4B", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u6863\u6848\u5B57\u6BB5\u5168\u91CF+\u7EC4\u7EC7\u5173\u7CFB+\u4E1A\u52A1\u5C5E\u6027+\u53D8\u66F4\u6D41\u6C34\u8868", model: "\u4E8B\u7406=\u8D28\u91CF\u68C0\u6838\u89C4\u5219L2\uFF08\u5B8C\u6574/\u4E00\u81F4/\u91CD\u590D\uFF09", infer: "\u63A8\u7406=\u8D28\u91CF\u5DE5\u5355[H2\xB7\u5BF9\u8C61\u7EA7\u7BA1\u63A7\uFF0C\u6743\u9650\u5185\u4E0B\u53D1]", l5: "\u5B57\u6BB5\uFF08\u6863\u6848\u5B57\u6BB5\u7EA7\u68C0\u6838\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u5458\u5DE5\u8D28\u68C0\u5355\uFF09" },
  { l2: "9.2 \u4EBA\u5458\u7BA1\u7406", a3: "\u52B3\u52A8\u5408\u540C\u667A\u80FD\u5BA1\u9A8C\u4E0E\u5230\u671F\u7BA1\u7406", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u5408\u540C\u6587\u672C\u5E93+\u4E94\u7C7B\u7528\u5DE5\u5F62\u5F0F\u8868+\u6CD5\u89C4\u6761\u6B3ERAG+\u7EED\u7B7E\u5386\u53F2", model: "\u4E8B\u7406=\u6761\u6B3E\u5BA1\u9A8C\u89C4\u5219L1\u2192L2+\u5230\u671F\u7BA1\u7406", infer: "\u63A8\u7406=\u6761\u6B3E\u5BA1\u9A8C\u610F\u89C1+\u7EED\u7B7E\u63D0\u9192[H2\xB7\u7EED\u7B7E\u5904\u7F6E\u4EBA\u5BA1]", l5: "Chunk\uFF08\u5408\u540C\u6761\u6B3E\u6BB5\uFF09+Triple\uFF08\u5408\u540C-\u7528\u5DE5\u5F62\u5F0F-\u671F\u9650\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u4EFD\u5408\u540C\u5BA1\u9A8C\uFF09" },
  { l2: "9.2 \u4EBA\u5458\u7BA1\u7406", a3: "\u4EBA\u4E8B\u7A3D\u6838\u4EA4\u53C9\u6838\u9A8C", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u6863\u6848\xD7\u8003\u52E4\xD7\u85AA\u916C\xD7\u4F63\u91D1\xD7\u7EC4\u7EC7\u5173\u7CFB\u4E94\u6E90\u8868[H2\xB7\u5BF9\u8C61\u7EA7\u767D\u540D\u5355\u805A\u5408]", model: "\u4E8B\u7406=\u4EA4\u53C9\u7A3D\u6838\u89C4\u5219L2+\u5386\u53F2\u6848\u4F8B\u5E93", infer: "\u63A8\u7406=\u7A3D\u6838\u53D1\u73B0\u6E05\u5355[H2\xB7\u590D\u6838\u540E\u5904\u7F6E]", l5: "\u5B57\u6BB5\uFF08\u4E94\u6E90\u4EA4\u53C9\u9879\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u6761\u7A3D\u6838\u53D1\u73B0\uFF09" },
  { l2: "9.3 \u8003\u52E4\u7BA1\u7406", a3: "\u95E8\u5E97\u667A\u80FD\u6392\u73ED\u4F18\u5316", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u5BA2\u6D41/\u9500\u552E\u9884\u6D4B+\u5458\u5DE5\u6280\u80FD\u53EF\u7528\u6027+\u5DE5\u65F6\u6CD5\u89C4+\u8003\u52E4\u7EC4\u7EA6\u675F\u8868[\u95E8\u5E97\u89C6\u56FE\u89C1 7.2-A04]", model: "\u4E8B\u7406=\u6392\u73ED\u4F18\u5316\u6A21\u578BL2\uFF08\u7EA6\u675F\u6C42\u89E3\uFF09", infer: "\u63A8\u7406=\u6392\u73ED\u8868\u5EFA\u8BAE[H2\xB7\u5E97\u957F/HRBP\u786E\u8BA4]", l5: "\u5B57\u6BB5\uFF08\u73ED\u6B21/\u4EBA\u5458/\u5DE5\u65F6\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u5E97\u6BCF\u5468\u6392\u73ED\u65B9\u6848\uFF09" },
  { l2: "9.3 \u8003\u52E4\u7BA1\u7406", a3: "\u8003\u52E4\u5F02\u5E38\u68C0\u6D4B", train: "\u8BAD\u7EC3=\u4EE3\u6253\u5361\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9E=\u6253\u5361\u6D41\u6C34+\u6392\u73ED\u8868+\u5730\u7406\u56F4\u680F+\u4E2A\u4EBA\u5386\u53F2\u8282\u5F8B\u8868[H2\xB7\u6253\u5361\u6570\u636E\u884C\u7EA7]", model: "\u4E8B\u7406=\u8003\u52E4\u5F02\u5E38\u89C4\u5219L2+\u68C0\u6D4B\u6A21\u578B", infer: "\u63A8\u7406=\u6F0F\u5361/\u4EE3\u6253\u5361\u5F02\u5E38\u5355[H2\xB7\u7EAA\u5F8B\u5904\u5206\u4EBA\u5BA1]", l5: "\u5B57\u6BB5\uFF08\u6253\u5361\u65F6\u70B9/\u4F4D\u7F6E/\u8BBE\u5907\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u6761\u5F02\u5E38\u5224\u5B9A\uFF09" },
  { l2: "9.4 \u4F63\u91D1\u7BA1\u7406", a3: "\u9500\u552E\u76EE\u6807\u6D4B\u7B97\u4E0E\u5206\u89E3", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u5386\u53F2\u9500\u552E+\u5E97\u6548\u68AF\u961F+\u5546\u54C1\u8BA1\u5212+\u5B63\u8282\u65E5\u5386+\u5408\u5E76\u5E97\u53E3\u5F84\u8868", model: "\u4E8B\u7406=\u76EE\u6807\u6D4B\u7B97\u5206\u89E3\u6A21\u578BL2", infer: "\u63A8\u7406=\u76EE\u6807\u5EFA\u8BAE\u503C[H1\xB7\u6D89\u4F63\u91D1\u6CD5\u76CA\uFF0C\u5BA1\u6279\u62CD\u677F\u7559\u4EBA]", l5: "\u5B57\u6BB5\uFF08\u5E97\u94FA/\u671F\u95F4/\u76EE\u6807\u989D\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u5E97\u94FA\u6BCF\u671F\u76EE\u6807\uFF09" },
  { l2: "9.4 \u4F63\u91D1\u7BA1\u7406", a3: "\u4F63\u91D1\u8BA1\u7B97\u6838\u9A8C", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u9500\u552E\u4E1A\u7EE9+\u4F63\u91D1\u89C4\u5219\u7248\u672C+\u5343\u9009\u6E20\u9053\u53E3\u5F84+\u8BA1\u7B97\u6D41\u6C34\u8868[H2\xB7\u91D1\u989D\u5C5E\u6027\u52A0\u5BC6]", model: "\u4E8B\u7406=\u4F63\u91D1\u91CD\u7B97\u6BD4\u5BF9\u89C4\u5219L2", infer: "\u63A8\u7406=\u8BA1\u7B97\u5DEE\u9519\u62E6\u622A\u5355[H2\xB7\u5F02\u5E38\u51BB\u7ED3\u53D1\u653E\u5F85\u4EBA\u5BA1]", l5: "\u5B57\u6BB5\uFF08\u4EBA\u5458/\u4E1A\u7EE9/\u4F63\u91D1\u989D\xB7\u52A0\u5BC6\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u7B14\u4F63\u91D1\u6838\u9A8C\uFF09" },
  { l2: "9.4 \u4F63\u91D1\u7BA1\u7406", a3: "\u9500\u552E\u4E1A\u7EE9\u5F52\u5C5E\u6838\u5B9A\u4E0E\u5F02\u5E38\u68C0\u6D4B", train: "\u8BAD\u7EC3=\u62C6\u5355\u5237\u5355\u5F02\u5E38\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9E=POS\u6D41\u6C34+\u5BFC\u8D2D\u5173\u8054+\u9000\u8D27\u51B2\u51CF+\u56E2\u961F\u5355\u62C6\u5355\u89C4\u5219\u8868", model: "\u4E8B\u7406=\u5F52\u5C5E\u6838\u5B9A\u89C4\u5219L2+\u5F02\u5E38\u68C0\u6D4B", infer: "\u63A8\u7406=\u5F52\u5C5E\u5224\u5B9A+\u5F02\u5E38\u7EBF\u7D22[H2\xB7\u8FDB\u4F63\u91D1\u7533\u8BC9\u94FE\u4EBA\u5BA1]", l5: "\u5B57\u6BB5\uFF08\u5355\u53F7/\u5BFC\u8D2D/\u5F52\u5C5E\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u5355\u5F52\u5C5E\u5224\u5B9A\uFF09" },
  { l2: "9.5 \u85AA\u916C\u7BA1\u7406", a3: "\u5B9A\u85AA\u5EFA\u8BAE\u6D4B\u7B97\uFF08\u8F85\u52A9\u578B\uFF09", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u85AA\u916C\u6807\u51C6\u8868+\u5E02\u573A\u5BF9\u6807\u6570\u636E+\u5386\u53F2\u5B9A\u85AA+\u4EFB\u804C\u8D44\u683C\u6807\u51C6[H2\xB7\u5BF9\u8C61\u7EA7]", model: "\u4E8B\u7406=\u5B9A\u85AA\u6D4B\u7B97\u63D0\u793A\u8BCDL1[H2\xB7\u4EBA\u4E8B\u51B3\u7B56\u9650 L1 \u4F8B\u5916]", infer: "\u63A8\u7406=\u5B9A\u85AA\u5EFA\u8BAE\u533A\u95F4[H1\xB7\u5B9A\u85AA\u5BA1\u6279\u4EBA\u5B9A]", l5: "\u5B57\u6BB5\uFF08\u5C97\u4F4D/\u5E26\u5BBD/\u5BF9\u6807\u4F4D\uFF09[H2\xB7\u91D1\u989D\u52A0\u5BC6]+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u5019\u9009\u4EBA\u5EFA\u8BAE\uFF09" },
  { l2: "9.5 \u85AA\u916C\u7BA1\u7406", a3: "\u8C03\u85AA\u5305\u5E72\u65B9\u6848\u6A21\u62DF\uFF08\u8F85\u52A9\u578B\uFF09", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u7EE9\u6548\u7ED3\u679C+\u5305\u5E72\u9884\u7B97+\u85AA\u916C\u7ED3\u6784+\u5386\u53F2\u8C03\u5E45\u8868[H2\xB7\u5BF9\u8C61\u7EA7]", model: "\u4E8B\u7406=\u5305\u5E72\u6A21\u62DF\u5668L1[H2\xB7\u4EBA\u4E8B\u51B3\u7B56\u9650 L1 \u4F8B\u5916]", infer: "\u63A8\u7406=\u8C03\u85AA\u65B9\u6848\u6A21\u62DF\u7EC4\u5408[H1\xB7\u8C03\u85AA\u5BA1\u6279\u4EBA\u5B9A]", l5: "\u5B57\u6BB5\uFF08\u4EBA\u5458/\u8C03\u5E45/\u5305\u5E72\u989D\uFF09[H2\xB7\u91D1\u989D\u52A0\u5BC6]+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u8F6E\u6A21\u62DF\u65B9\u6848\uFF09" },
  { l2: "9.5 \u85AA\u916C\u7BA1\u7406", a3: "\u85AA\u916C\u8BA1\u7B97\u5F02\u5E38\u68C0\u6D4B", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u85AA\u916C\u8BA1\u7B97\u6D41\u6C34+\u8003\u52E4\u85AA\u916C\u6362\u7B97+\u5386\u53F2\u5206\u5E03\u57FA\u7EBF+\u89C4\u5219\u7248\u672C\u8868[H2\xB7\u4E09\u7EA7\u5168\u843D\u70B9\uFF1A\u5BF9\u8C61\u7EA7\u9650\u85AA\u7EC4/\u91D1\u989D\u5C5E\u6027\u52A0\u5BC6/HRBP\u884C\u7EA7]", model: "\u4E8B\u7406=\u5F02\u5E38\u89C4\u5219+\u79BB\u7FA4\u68C0\u6D4BL2", infer: "\u63A8\u7406=\u505C\u53D1\u6838\u67E5\u5355[\u53D1\u653E\u524D\u4EBA\u5BA1]", l5: "\u5B57\u6BB5\uFF08\u4EBA\u5458/\u5E94\u53D1\u9879\xB7\u52A0\u5BC6\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u5458\u5DE5\u6BCF\u671F\u5F02\u5E38\u5355\uFF09" },
  { l2: "9.5 \u85AA\u916C\u7BA1\u7406", a3: "\u4EBA\u529B\u6210\u672C\u5206\u6790\u4E0E\u9884\u6D4B", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u7F16\u5236+\u85AA\u916C\u5305+\u8BA1\u63D0\u57FA\u6570+\u95E8\u5E97\u9500\u552E\u8054\u52A8\u8868[H2\xB7\u6309\u4E3B\u4F53\u805A\u5408\u8131\u654F\u540E\u653E\u5F00]", model: "\u4E8B\u7406=\u4EBA\u529B\u6210\u672C\u9884\u6D4B\u6A21\u578BL2", infer: "\u63A8\u7406=\u6210\u672C\u7387\u9884\u6D4B+\u5305\u5E72\u9884\u8B66[\u6458\u8981\u62BD\u68C0]", l5: "\u5B57\u6BB5\uFF08\u4E3B\u4F53/\u671F\u95F4/\u6210\u672C\u9879\u805A\u5408\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u4E3B\u4F53\u6BCF\u671F\u9884\u6D4B\uFF09" },
  { l2: "9.6 \u57F9\u8BAD", a3: "\u8BFE\u7A0B\u667A\u80FD\u751F\u6210\u4E0E\u63A8\u8350", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u5C97\u4F4D\u80FD\u529B\u6A21\u578B+\u5546\u54C1\u77E5\u8BC6\u5E93+\u9500\u552E\u6848\u4F8BRAG+\u5B66\u4E60\u884C\u4E3A\u56DE\u6D41\u8868", model: "\u4E8B\u7406=\u8BFE\u7A0B\u751F\u6210\u4E0E\u63A8\u8350\u6A21\u578BL1\u2192L2", infer: "\u63A8\u7406=\u8BFE\u7A0B\u5305+\u4E2A\u6027\u5316\u63A8\u8350[\u5B8C\u8BFE\u7387\u56DE\u6D41\u95ED\u73AF]", l5: "Chunk\uFF08\u8BFE\u7A0B/\u6848\u4F8B\u6BB5\uFF09+\u5355\u6761\u8BED\u4E49\uFF08\u8BFE\u7A0B\u6807\u7B7E\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u4EBA\u751F\u6210\u63A8\u8350\uFF09" },
  { l2: "9.6 \u57F9\u8BAD", a3: "\u5B9E\u64CD\u4F5C\u4E1A\u667A\u80FD\u8BC4\u9605", train: "\u8BAD\u7EC3=\u8BC4\u9605\u6821\u51C6\u6837\u672C", fact: "\u4E8B\u5B9E=\u9648\u5217/\u642D\u914D/\u8BDD\u672F\u4F5C\u4E1A\u56FE\u50CF\u6587\u672C+\u8BC4\u5206rubric+\u8BB2\u5E08\u6807\u6CE8\u96C6", model: "\u4E8B\u7406=\u4F5C\u4E1A\u8BC4\u9605\u6A21\u578BL2", infer: "\u63A8\u7406=\u8BC4\u9605\u5206\u6570+\u6539\u8FDB\u53CD\u9988[H2\xB7\u6D89\u8003\u6838\u8D44\u683C\uFF0C\u62BD\u68C0\u590D\u6838]", l5: "Chunk\uFF08\u4F5C\u4E1A\u5185\u5BB9\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u4EFD\u4F5C\u4E1A\u8BC4\u9605\uFF09" },
  { l2: "9.6 \u57F9\u8BAD", a3: "\u5B66\u4E60\u8DEF\u5F84\u89C4\u5212\u4E0E\u8FDB\u5EA6\u9884\u8B66", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u8FDB\u5EA6\u6D41\u6C34+\u80FD\u529B\u5DEE\u8DDD\u8868+\u5C97\u4F4D\u8FBE\u6807\u8981\u6C42\u8868", model: "\u4E8B\u7406=\u8DEF\u5F84\u89C4\u5212+\u8FDB\u5EA6\u9884\u8B66\u89C4\u5219L2", infer: "\u63A8\u7406=\u4E2A\u4EBA\u8DEF\u5F84\u8BA1\u5212+\u8FDB\u5EA6\u9884\u8B66\u5355[\u6458\u8981\u62BD\u68C0]", l5: "\u5B57\u6BB5\uFF08\u8BFE\u7A0B/\u8FDB\u5EA6/\u5DEE\u8DDD\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u4EBA\u751F\u6210\u8DEF\u5F84\u4E0E\u9884\u8B66\uFF09" },
  { l2: "9.6 \u57F9\u8BAD", a3: "\u8003\u8BD5\u667A\u80FD\u7EC4\u5377\u4E0E\u76D1\u8003\u9632\u4F5C\u5F0A", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u9898\u5E93\u80FD\u529B\u7EF4\u5EA6\u8868+\u7B54\u9898\u884C\u4E3A+\u5207\u5C4F/\u56FE\u50CF\u7279\u5F81\u6D41\u6C34", model: "\u4E8B\u7406=\u7EC4\u5377\u6A21\u578B+\u9632\u4F5C\u5F0A\u68C0\u6D4BL2", infer: "\u63A8\u7406=\u8BD5\u5377+\u4F5C\u5F0A\u5224\u5B9A[H2\xB7\u6D89\u4E0A\u5C97/\u8BA4\u8BC1\u8D44\u683C\uFF0C\u7533\u8BC9\u4EBA\u5BA1]", l5: "\u5B57\u6BB5\uFF08\u9898\u76EE/\u7EF4\u5EA6/\u96BE\u5EA6\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u573A\u7EC4\u5377\u4E0E\u6BCF\u8003\u751F\u5224\u5B9A\uFF09" },
  { l2: "9.7 OA", a3: "\u53D1\u7968\u667A\u80FD\u5BA1\u9A8C", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u62A5\u9500\u53D1\u7968\u5F71\u50CFRAG+\u62A5\u9500\u5355\u6D41\u6C34+\u5386\u53F2\u91CD\u590D\u5E93+\u7A0E\u52A1\u6821\u9A8C\u89C4\u5219\u8868", model: "\u4E8B\u7406=\u53D1\u7968\u5BA1\u9A8C\u89C4\u5219L2\uFF08\u771F\u4F2A/\u91CD\u590D/\u8D8A\u6807\uFF09", infer: "\u63A8\u7406=\u5BA1\u9A8C\u7ED3\u8BBA+\u9000\u5355\u5EFA\u8BAE[H2\xB7\u62E6\u622A\u540E\u4EBA\u5DE5\u590D\u6838]", l5: "Chunk\uFF08\u53D1\u7968\u5F71\u50CF\u9875\uFF09+\u5B57\u6BB5\uFF08\u7968\u9762\u8981\u7D20\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u7968\u5BA1\u9A8C\uFF09" },
  { l2: "9.8 \u62DB\u8058\u7BA1\u7406", a3: "\u7B80\u5386\u7B5B\u9009\u4E0E\u4EBA\u5C97\u5339\u914D", train: "\u8BAD\u7EC3=\u5339\u914D\u8BAD\u7EC3\u96C6\uFF08\u6027\u522B/\u5E74\u9F84/\u5730\u57DF/\u5A5A\u80B2\u654F\u611F\u7279\u5F81\u5F3A\u5236\u5254\u9664\uFF09", fact: "\u4E8B\u5B9E=\u7B80\u5386\u7ED3\u6784\u5316\u5E93+JD\u4EFB\u804C\u8981\u6C42\u8868+\u5F55\u7528-\u7EE9\u6548\u56DE\u6D41\u96C6", model: "\u4E8B\u7406=\u4EBA\u5C97\u5339\u914D\u6A21\u578BL2+\u516C\u5E73\u7EA6\u675F", infer: "\u63A8\u7406=\u6392\u5E8F\u5EFA\u8BAE[H1\xB7\u9080\u7EA6\u4EBA\u5B9A\uFF0C\u5B63\u5EA6\u504F\u89C1\u5BA1\u8BA1]", l5: "\u5B57\u6BB5\uFF08\u7B80\u5386\u8981\u7D20/\u5339\u914D\u7EF4\u5EA6\uFF09+\u5355\u6761\u8BED\u4E49\uFF08\u504F\u89C1\u5BA1\u8BA1\u8BB0\u5F55\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u5019\u9009\u4EBA\u6392\u5E8F\u5361\uFF09" },
  { l2: "9.8 \u62DB\u8058\u7BA1\u7406", a3: "\u804C\u4F4DJD\u667A\u80FD\u751F\u6210\u4E0E\u4EFB\u804C\u8981\u6C42\u89E3\u6790\uFF08\u8F85\u52A9\u578B\uFF09", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u5C97\u804C\u5E8F\u5217+\u5386\u53F2JD\u5E93+\u4EFB\u804C\u8D44\u683C\u6807\u51C6RAG", model: "\u4E8B\u7406=JD\u751F\u6210\u63D0\u793A\u8BCDL1", infer: "\u63A8\u7406=JD\u8349\u7A3F+\u4EFB\u804C\u8981\u6C42\u89E3\u6790[\u53D1\u5E03\u524D\u4EBA\u5BA1]", l5: "Chunk\uFF08JD\u6587\u672C\u6BB5\uFF09+\u5B57\u6BB5\uFF08\u4EFB\u804C\u8981\u6C42\u9879\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u804C\u4F4DJD\uFF09" },
  { l2: "9.8 \u62DB\u8058\u7BA1\u7406", a3: "\u4EBA\u624D\u5E93\u667A\u80FD\u68C0\u7D22\u4E0E\u6FC0\u6D3B", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08\u7EAF\u68C0\u7D22\uFF09", fact: "\u4E8B\u5B9E=\u5386\u53F2\u5019\u9009\u4EBA\u6C60+\u9762\u8BD5\u8BC4\u4EF7+\u5C97\u4F4D\u8BED\u4E49\u7D22\u5F15[H2\xB7\u5019\u9009\u4EBA\u4FE1\u606F\u5BF9\u8C61\u7EA7]", model: "\u4E8B\u7406=\u68C0\u7D22\u6FC0\u6D3B\u6A21\u578BL2\uFF08\u540CA01\u516C\u5E73\u7EA6\u675F\uFF09", infer: "\u63A8\u7406=\u6FC0\u6D3B\u63A8\u8350\u540D\u5355[H1\xB7\u9080\u7EA6\u4EBA\u5B9A+\u504F\u89C1\u5BA1\u8BA1]", l5: "\u5B57\u6BB5\uFF08\u5019\u9009\u4EBA\u7279\u5F81\uFF09+\u5355\u6761\u8BED\u4E49\uFF08\u504F\u89C1\u5BA1\u8BA1\u8BB0\u5F55\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u5C97\u4F4D\u63A8\u8350\u540D\u5355\uFF09" },
  { l2: "9.9 \u4EBA\u624D\u53D1\u5C55", a3: "\u4EFB\u804C\u8D44\u683C\u6838\u9A8C\u4E0E\u6807\u51C6\u89E3\u6790", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u8D44\u683C\u6807\u51C6\u77E5\u8BC6\u5E93+\u5458\u5DE5\u5C65\u5386+\u8BA4\u8BC1\u8BB0\u5F55\u8868", model: "\u4E8B\u7406=\u8D44\u683C\u6838\u9A8C\u89C4\u5219L1\u2192L2+\u6807\u51C6\u95EE\u7B54", infer: "\u63A8\u7406=\u6838\u9A8C\u7ED3\u8BBA+\u6807\u51C6\u89E3\u6790[H2\xB7\u6D89\u664B\u5347\u524D\u63D0\u4EBA\u5BA1]", l5: "Chunk\uFF08\u6807\u51C6\u6761\u6B3E\uFF09+Triple\uFF08\u5458\u5DE5-\u8D44\u683C\u9879-\u8BA4\u8BC1\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u4EBA\u8D44\u683C\u6838\u9A8C\uFF09" },
  { l2: "9.9 \u4EBA\u624D\u53D1\u5C55", a3: "\u80FD\u529B\u6D4B\u8BC4\u7EC4\u5377\u4E0E\u8BC4\u9605", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u6D4B\u8BC4\u6A21\u578B+\u9898\u5E93+\u884C\u4E3A\u6570\u636E+\u8BC4\u5206\u6821\u51C6\u96C6\uFF08\u4E0E9.6-A04\u540C\u578B\u5206\u7ACB\uFF09", model: "\u4E8B\u7406=\u6D4B\u8BC4\u7EC4\u5377\u8BC4\u9605\u6A21\u578BL2", infer: "\u63A8\u7406=\u6D4B\u8BC4\u62A5\u544A[H2\xB7\u4EBA\u4E8B\u7528\u9014\u4EBA\u5BA1]", l5: "\u5B57\u6BB5\uFF08\u7EF4\u5EA6/\u9898\u76EE/\u5F97\u5206\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u4EBA\u6D4B\u8BC4\u62A5\u544A\uFF09" },
  { l2: "9.9 \u4EBA\u624D\u53D1\u5C55", a3: "\u4EBA\u624D\u76D8\u70B9\u6821\u51C6\u4E0E\u7EE7\u4EFB\u6620\u5C04\uFF08\u8F85\u52A9\u578B\uFF09", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u7EE9\u6548+\u80FD\u529B\u6D4B\u8BC4+\u4EBA\u624D\u753B\u50CF\u6807\u7B7E+\u7EC4\u7EC7\u6807\u7B7E\u8868[H2\xB7\u884C\u7EA7\u9650HRBP]", model: "\u4E8B\u7406=\u4E5D\u5BAB\u683C\u6821\u51C6\u4E0E\u7EE7\u4EFB\u6620\u5C04\u63D0\u793A\u8BCDL1[H2\xB7\u4EBA\u4E8B\u51B3\u7B56\u9650 L1 \u4F8B\u5916]", infer: "\u63A8\u7406=\u76D8\u70B9\u8349\u7A3F+\u7EE7\u4EFB\u56FE\u8C31\u5EFA\u8BAE[H1\xB7\u6821\u51C6\u4F1A\u4EBA\u5B9A]", l5: "Triple\uFF08\u5C97\u4F4D-\u7EE7\u4EFB\u8005-\u5C31\u7EEA\u5EA6\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u5173\u952E\u5C97\u7EE7\u4EFB\u65B9\u6848\uFF09" },
  { l2: "9.9 \u4EBA\u624D\u53D1\u5C55", a3: "\u4EBA\u624D\u753B\u50CF\u751F\u6210\u4E0E\u7EF4\u62A4\uFF08\u5DF2\u6709\u767B\u8BB0L0\uFF09", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u5C65\u5386/\u7EE9\u6548/\u57F9\u8BAD/\u9500\u552E\u884C\u4E3A/\u6807\u7B7E\u56DE\u6D41\u4E94\u6E90\u8868[H2\xB7\u884C\u7EA7\u9650HRBP\u6240\u8F96]", model: "\u4E8B\u7406=\u753B\u50CF\u751F\u6210\u7EF4\u62A4\u6A21\u578B\uFF08L0\u2192L2\u5347\u7EA7\u4F4D\uFF09[H2\xB7\u4EBA\u4E8B\u51B3\u7B56\u9650 L1 \u4F8B\u5916]", infer: "\u63A8\u7406=\u753B\u50CF\u5361\u7247[\u53EF\u89E3\u91CA\u53EF\u7533\u8BC9]", l5: "\u5B57\u6BB5\uFF08\u753B\u50CF\u7EF4\u5EA6\uFF09+\u5355\u6761\u8BED\u4E49\uFF08\u753B\u50CF\u6807\u7B7E\u9879\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u4EBA\u753B\u50CF\u7248\u672C\uFF09" },
  { l2: "9.9 \u4EBA\u624D\u53D1\u5C55", a3: "\u4EBA\u624D\u6807\u7B7E\u751F\u6210", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u753B\u50CF\u7279\u5F81+\u4EBA\u5458\u4E1A\u52A1\u5C5E\u6027+\u6807\u7B7E\u89C4\u5219\u5E8F\u5217\u8868", model: "\u4E8B\u7406=\u6807\u7B7E\u751F\u6210\u89C4\u5219L1\u2192L2", infer: "\u63A8\u7406=\u6807\u7B7E\u53CA\u4F9D\u636E\u94FE[H2\xB7\u7528\u4E8E\u4EBA\u4E8B\u51B3\u7B56\u987B\u53EF\u89E3\u91CA\u53EF\u7533\u8BC9]", l5: "\u5355\u6761\u8BED\u4E49\uFF08\u6BCF\u6807\u7B7E\u5B9E\u4F8B\uFF09+Triple\uFF08\u5458\u5DE5-\u6807\u7B7E-\u4F9D\u636E\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u6B21\u6807\u7B7E\u751F\u6210\uFF09" },
  { l2: "9.10 \u7EE9\u6548\u7BA1\u7406", a3: "\u7EC4\u7EC7\u7EE9\u6548\u5206\u6790\u4E0E\u76EE\u6807\u6821\u51C6", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u7EC4\u7EC7KPI+\u9884\u7B97\u8FBE\u6210+\u7EC4\u7EC7\u6807\u7B7E+\u540C\u5C42\u7EA7\u5206\u5E03\u8868", model: "\u4E8B\u7406=\u7EE9\u6548\u5206\u6790\u4E0E\u76EE\u6807\u6821\u51C6\u6A21\u578BL2", infer: "\u63A8\u7406=\u6821\u51C6\u5EFA\u8BAE+\u5206\u6790\u62A5\u544A[\u6458\u8981\u62BD\u68C0]", l5: "\u5B57\u6BB5\uFF08\u7EC4\u7EC7/\u6307\u6807/\u8FBE\u6210\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u7EC4\u7EC7\u6BCF\u671F\u5206\u6790\uFF09" },
  { l2: "9.10 \u7EE9\u6548\u7BA1\u7406", a3: "\u7EE9\u6548\u7ED3\u679C\u5206\u5E03\u6D4B\u7B97\u4E0E\u5E94\u7528\u5EFA\u8BAE\uFF08\u8F85\u52A9\u578B\uFF09", train: "\u8BAD\u7EC3=\u4E0D\u8BBE\uFF08RAG/\u89C4\u5219\u5224\u5B9A\u7C7B\uFF09", fact: "\u4E8B\u5B9E=\u8BC4\u5B9A\u6D41\u6C34+\u5F3A\u5236\u5206\u5E03\u53C2\u6570+\u5386\u53F2\u5E94\u7528\u4E0E\u7533\u8BC9\u8BB0\u5F55\u8868[H2\xB7\u7EE9\u6548\u6863\u6848\u884C\u7EA7]", model: "\u4E8B\u7406=\u5206\u5E03\u6D4B\u7B97\u63D0\u793A\u8BCDL1[H2\xB7\u4EBA\u4E8B\u51B3\u7B56\u9650 L1 \u4F8B\u5916]", infer: "\u63A8\u7406=\u5206\u5E03\u65B9\u6848+\u5E94\u7528\u5EFA\u8BAE[H1\xB7\u664B\u5347/\u6DD8\u6C70/\u8C03\u85AA\u8054\u52A8\u4EBA\u5B9A]", l5: "\u5B57\u6BB5\uFF08\u7B49\u7EA7/\u6BD4\u4F8B\u5206\u5E03\uFF09+\u63A8\u7406\u5B9E\u4F8B\uFF08\u6BCF\u671F\u5206\u5E03\u65B9\u6848\uFF09" },
  { l2: "10.1 \u7BA1\u7406\u4E1A\u52A1\u7528\u6237\u5173\u7CFB", a3: "IT\u5BA2\u6237\u9700\u6C42\u4FE1\u53F7\u6316\u6398", train: "\u8BAD\u7EC31:1\uFF1A\u9700\u6C42\u5206\u7C7B\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u9700\u6C42\u5355/\u5DE5\u5355\u6587\u672C/\u5BA2\u6237\u6C9F\u901A\u8BB0\u5F55\uFF08RAG\uFF09+\u4E1A\u52A1\u89C4\u5212\u6587\u6863", model: "\u4E8B\u74061:1\uFF1A\u9700\u6C42\u4FE1\u53F7\u5206\u7C7B\u4E0E\u4F18\u5148\u7EA7\u5224\u5B9A\u89C4\u5219\uFF08L1\u2192L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u9700\u6C42\u4FE1\u53F7\u6E05\u5355+\u4F18\u5148\u7EA7\u5EFA\u8BAE\uFF08\u62BD\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u9700\u6C42\u5355\u6765\u6E90/\u72B6\u6001/\u7D27\u6025\u5EA6\uFF1BChunk\uFF1A\u6C9F\u901A\u8BB0\u5F55\u5207\u7247\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u9700\u6C42\u5206\u7C7B\u89C4\u5219\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761\u4FE1\u53F7\u8BB0\u5F55\uFF08\u6765\u6E90/\u5206\u7C7B/\u8BC4\u5206/\u786E\u8BA4\u6001\uFF09" },
  { l2: "10.1 \u7BA1\u7406\u4E1A\u52A1\u7528\u6237\u5173\u7CFB", a3: "IT\u5BA2\u6237\u80FD\u529B\u4E0E\u73AF\u5883\u8BC4\u4F30", train: "\u8BAD\u7EC31:1\uFF1A\u8BC4\u4F30\u6848\u4F8B\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u5BA2\u6237\u7EC4\u7EC7\u4E0E\u73AF\u5883\u6E05\u5355/\u8D26\u53F7\u6D3B\u8DC3\u6570\u636E/\u57F9\u8BAD\u8BB0\u5F55\uFF08\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u80FD\u529B\u6210\u719F\u5EA6\u5206\u7EA7\u4E0E\u73AF\u5883\u98CE\u9669\u672C\u4F53\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u80FD\u529B\u753B\u50CF+\u73AF\u5883\u98CE\u9669\u6E05\u5355\uFF08\u5168\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u8D26\u53F7\u6D3B\u8DC3\u5EA6/\u7CFB\u7EDF\u4F7F\u7528\u9891\u6B21\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u6210\u719F\u5EA6\u5206\u7EA7\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761\u5BA2\u6237\u8BC4\u4F30\u8BB0\u5F55" },
  { l2: "10.1 \u7BA1\u7406\u4E1A\u52A1\u7528\u6237\u5173\u7CFB", a3: "IT\u8D44\u4EA7\u76D8\u70B9\u4E0E\u8D44\u6E90\u9700\u6C42\u8BC4\u4F30", train: "\u8BAD\u7EC31:1\uFF1A\u5386\u53F2\u76D8\u70B9\u5DEE\u5F02\u6848\u4F8B\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1AIT\u8D44\u4EA7\u53F0\u8D26/CMDB/\u8BB8\u53EF\u8BC1\u6E05\u5355/\u4E91\u8D44\u6E90\uFF08\u8868+\u56FE\uFF09", model: "\u4E8B\u74061:1\uFF1A\u76D8\u70B9\u5DEE\u5F02\u4E0E\u8D44\u6E90\u7F3A\u53E3\u5224\u5B9A\u89C4\u5219\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u7F3A\u53E3\u62A5\u544A+\u8865\u914D\u5EFA\u8BAE\uFF08\u5168\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u8D44\u4EA7\u72B6\u6001/\u5728\u7528\u7387/\u8BB8\u53EF\u6570\uFF1BTriple\uFF1A\u8D44\u4EA7-\u5F52\u5C5E-\u4F7F\u7528\u4EBA\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u7F3A\u53E3\u5224\u5B9A\u89C4\u5219\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761\u7F3A\u53E3\u8BC4\u4F30" },
  { l2: "10.1 \u7BA1\u7406\u4E1A\u52A1\u7528\u6237\u5173\u7CFB", a3: "IT\u670D\u52A1\u9700\u6C42\u9884\u6D4B", train: "\u8BAD\u7EC31:1\uFF1A\u65F6\u5E8F\u9884\u6D4B\u8BAD\u7EC3\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u8BF7\u6C42\u91CF\u65F6\u5E8F/\u4E1A\u52A1\u65E5\u5386/\u4FC3\u9500\u4E0E\u7F16\u5236\u8BA1\u5212\uFF08\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u9700\u6C42\u9A71\u52A8\u56E0\u5B50\u6A21\u578B\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u5206\u670D\u52A1\u9700\u6C42\u9884\u6D4B\u66F2\u7EBF\uFF08\u62BD\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u8BF7\u6C42\u91CF/\u670D\u52A1\u7C7B\u522B/\u65F6\u6BB5\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u9A71\u52A8\u56E0\u5B50\u89C4\u5219\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6B21\u9884\u6D4B\u8BB0\u5F55\uFF08\u53E3\u5F84/\u7248\u672C/\u8BEF\u5DEE\uFF09" },
  { l2: "10.1 \u7BA1\u7406\u4E1A\u52A1\u7528\u6237\u5173\u7CFB", a3: "IT\u673A\u4F1A\u8BC6\u522B\u4E0E\u4F18\u5148\u7EA7\u8BC4\u5206", train: "\u8BAD\u7EC31:1\uFF1A\u5386\u53F2\u7ACB\u9879\u8BC4\u5206\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u9700\u6C42\u6C60/\u6280\u672F\u96F7\u8FBE/\u75DB\u70B9\u8BBF\u8C08\uFF08RAG+\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u673A\u4F1A\u8BC4\u5206\u5361\u89C4\u5219\u2014\u2014\u4EF7\u503C\xD7\u53EF\u884C\u6027\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u673A\u4F1A\u6E05\u5355+\u6392\u5E8F\uFF08\u5168\u5BA1\uFF09", l5: "Chunk\uFF1A\u8BBF\u8C08\u5207\u7247\uFF1B\u5B57\u6BB5\uFF1A\u8BC4\u5206\u7EF4\u5EA6\u503C\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u8BC4\u5206\u5361\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761\u673A\u4F1A\u8BC4\u5206\u8BB0\u5F55" },
  { l2: "10.1 \u7BA1\u7406\u4E1A\u52A1\u7528\u6237\u5173\u7CFB", a3: "\u53D8\u9769\u65B9\u6848\u4E0E\u4E1A\u52A1\u6848\u4F8B\u751F\u6210\uFF08\u8F85\u52A9\uFF09", train: "\u8BAD\u7EC31:1\uFF1A\u6848\u4F8B\u751F\u6210\u8BED\u6599", fact: "\u4E8B\u5B9EN:M\uFF1A\u53D8\u9769\u6A21\u677F/\u5386\u53F2\u4E1A\u52A1\u6848\u4F8B/\u6210\u672C\u6570\u636E\uFF08RAG\uFF09", model: "\u4E8B\u74061:1\uFF1A\u4E1A\u52A1\u6848\u4F8B\u7ED3\u6784\u8BED\u4E49\uFF08L1\uFF09", infer: "\u63A8\u74061:1\uFF1A\u6848\u4F8B\u8349\u6848\uFF08\u5168\u5BA1\uFF0C\u8F85\u52A9\u578B\u4EBA\u5DE5\u5B9A\u7A3F\uFF09", l5: "Chunk\uFF1A\u5386\u53F2\u6848\u4F8B\u5207\u7247\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u6848\u4F8B\u7AE0\u8282\u6A21\u677F\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u4EFD\u6848\u4F8B\u8349\u6848+\u786E\u8BA4\u6001" },
  { l2: "10.1 \u7BA1\u7406\u4E1A\u52A1\u7528\u6237\u5173\u7CFB", a3: "IT\u670D\u52A1\u8425\u9500\u4E0E\u5BA3\u4F20\u5185\u5BB9\u751F\u6210", train: "\u8BAD\u7EC31:1\uFF1A\u54C1\u724C\u5BA3\u4F20\u8BED\u6599", fact: "\u4E8B\u5B9EN:M\uFF1A\u670D\u52A1\u76EE\u5F55/\u6210\u529F\u6848\u4F8B/\u5BA3\u4F20\u7D20\u6750\u5E93\uFF08RAG\uFF09", model: "\u4E8B\u74061:1\uFF1A\u53D7\u4F17\u4E0E\u98CE\u683C\u9002\u914D\u89C4\u5219\uFF08L1\uFF09", infer: "\u63A8\u74061:1\uFF1A\u5BA3\u4F20\u6587\u6848/\u6750\u6599\uFF08\u62BD\u5BA1\uFF09", l5: "Chunk\uFF1A\u6848\u4F8B\u4E0E\u7D20\u6750\u5207\u7247\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u53D7\u4F17\u9002\u914D\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u7BC7\u6587\u6848+\u91C7\u7528\u72B6\u6001" },
  { l2: "10.1 \u7BA1\u7406\u4E1A\u52A1\u7528\u6237\u5173\u7CFB", a3: "SLA\u7EE9\u6548\u8BC4\u4F30\u4E0E\u6307\u6807\u63A8\u8350", train: "\u8BAD\u7EC31:1\uFF1A\u6307\u6807\u63A8\u8350\u6848\u4F8B\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1ASLA\u5408\u540C/\u76D1\u63A7\u8FBE\u6807\u6570\u636E/\u4E8B\u4EF6\u5355/\u7AD9\u70B9\u53EF\u9760\u6027\u6307\u6807\uFF08\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1ASLA\u6307\u6807\u4F53\u7CFB\u4E0E\u8FBE\u6807\u5224\u5B9A\u672C\u4F53\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u8FBE\u6807\u62A5\u544A+\u6307\u6807\u5EFA\u8BAE\uFF08\u5168\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1ASLA\u8FBE\u6210\u7387/MTTR\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u6307\u6807\u5B9A\u4E49\u4E0E\u8FBE\u6807\u89C4\u5219\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u671F\u8BC4\u4F30\u8BB0\u5F55" },
  { l2: "10.1 \u7BA1\u7406\u4E1A\u52A1\u7528\u6237\u5173\u7CFB", a3: "\u670D\u52A1\u7EE9\u6548\u95EE\u9898\u8BCA\u65AD\u4E0E\u6539\u8FDB\u5EFA\u8BAE", train: "\u8BAD\u7EC31:1\uFF1A\u5386\u53F2\u6539\u8FDB\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1ASLA\u8FDD\u7EA6\u8BB0\u5F55/\u4E8B\u4EF6\u4E0E\u95EE\u9898\u5355/\u6539\u8FDB\u6587\u6863\uFF08RAG+\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u7EE9\u6548\u5F52\u56E0\u4E0E\u6539\u8FDB\u63AA\u65BD\u6620\u5C04\u89C4\u5219\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u8BCA\u65AD+\u6539\u8FDB\u5EFA\u8BAE\uFF08\u5168\u5BA1\uFF09", l5: "Chunk\uFF1A\u6539\u8FDB\u6587\u6863\u5207\u7247\uFF1BTriple\uFF1A\u95EE\u9898-\u6839\u56E0-\u63AA\u65BD\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761\u8BCA\u65AD\u5EFA\u8BAE" },
  { l2: "10.1 \u7BA1\u7406\u4E1A\u52A1\u7528\u6237\u5173\u7CFB", a3: "\u5BA2\u6237\u53CD\u9988\u6EE1\u610F\u5EA6\u5206\u6790", train: "\u8BAD\u7EC31:1\uFF1A\u60C5\u611F\u4E3B\u9898\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u6EE1\u610F\u5EA6\u8C03\u67E5\u6587\u672C/\u6295\u8BC9\u5DE5\u5355/NPS\u8BC4\u5206\uFF08RAG+\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u60C5\u611F\u4E0E\u4E3B\u9898\u5206\u7C7B\u89C4\u5219\uFF08L1\uFF09", infer: "\u63A8\u74061:1\uFF1A\u6EE1\u610F\u5EA6\u6D1E\u5BDF\u62A5\u544A\uFF08\u62BD\u5BA1\uFF09", l5: "Chunk\uFF1A\u5F00\u653E\u53CD\u9988\u5207\u7247\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u4E3B\u9898\u5206\u7C7B\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761\u53CD\u9988\u5206\u7C7B\u8BB0\u5F55" },
  { l2: "10.1 \u7BA1\u7406\u4E1A\u52A1\u7528\u6237\u5173\u7CFB", a3: "IT\u670D\u52A1\u76EE\u5F55\u6761\u76EE\u667A\u80FD\u7EF4\u62A4", train: "\u8BAD\u7EC31:1\uFF1A\u76EE\u5F55\u6761\u76EE\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u670D\u52A1\u76EE\u5F55\u8868/\u5DE5\u5355\u5206\u7C7B\u6570\u636E/\u670D\u52A1\u5143\u6570\u636E\uFF08\u8868\uFF09[\u4E3B\u951A 10.2-A15\uFF0C\u6B64\u4E3A\u5173\u7CFB\u57DF\u89C6\u56FE]", model: "\u4E8B\u74061:1\uFF1A\u670D\u52A1\u5206\u7C7B\u4E0E\u6761\u76EE\u89C4\u8303\u672C\u4F53\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u6761\u76EE\u65B0\u589E/\u4FEE\u8BA2\u5EFA\u8BAE\uFF08\u5168\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u6761\u76EE\u72B6\u6001/Owner/\u53E3\u5F84\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u5206\u7C7B\u89C4\u8303\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761\u76EE\u5F55\u53D8\u66F4\u5EFA\u8BAE" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "IT\u6218\u7565\u60C5\u62A5\u6784\u5EFA\u4E0E\u5A01\u80C1\u673A\u4F1A\u8BC6\u522B", train: "\u8BAD\u7EC31:1\uFF1A\u60C5\u62A5\u6458\u8981\u8BED\u6599", fact: "\u4E8B\u5B9EN:M\uFF1A\u884C\u4E1A\u62A5\u544A/\u7ADE\u54C1\u4E0E\u653F\u7B56\u60C5\u62A5\uFF08RAG\uFF09+\u5185\u90E8\u7EE9\u6548\uFF08\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u5A01\u80C1\u673A\u4F1A\u5224\u5B9A\u6846\u67B6\uFF08L1\u2192L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u6218\u7565\u60C5\u62A5\u7B80\u62A5\uFF08\u62BD\u5BA1\uFF09", l5: "Chunk\uFF1A\u60C5\u62A5\u6E90\u5207\u7247\uFF1BTriple\uFF1A\u8D8B\u52BF-\u5F71\u54CD-\u4E1A\u52A1\u57DF\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u5A01\u80C1\u673A\u4F1A\u5224\u5B9A\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u671F\u7B80\u62A5\u8BB0\u5F55" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "\u65B0\u5174\u6280\u672F\u76D1\u63A7\u4E0E\u6280\u672F\u96F7\u8FBE\u6620\u5C04", train: "\u8BAD\u7EC31:1\uFF1A\u6280\u672F\u5206\u7C7B\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u65B0\u5174\u6280\u672F\u52A8\u6001/\u8BBA\u6587\u4E13\u5229/POC\u62A5\u544A\uFF08RAG\uFF09+\u96F7\u8FBE\u8868", model: "\u4E8B\u74061:1\uFF1A\u6280\u672F\u6210\u719F\u5EA6\u4E0E\u96F7\u8FBE\u8C61\u9650\u6620\u5C04\u89C4\u5219\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u96F7\u8FBE\u66F4\u65B0\u5EFA\u8BAE\uFF08\u5168\u5BA1\uFF09", l5: "Chunk\uFF1A\u6280\u672F\u8D44\u8BAF\u5207\u7247\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u8C61\u9650\u5224\u5B9A\u89C4\u5219\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6280\u672F\u6761\u76EE\u8BC4\u4F30" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "\u6570\u5B57\u5316\u8F6C\u578B\u6218\u7565\u8349\u6848\u751F\u6210\uFF08\u8F85\u52A9\uFF09", train: "\u8BAD\u7EC31:1\uFF1A\u6218\u7565\u8BED\u6599", fact: "\u4E8B\u5B9EN:M\uFF1A\u8F6C\u578B\u6750\u6599/\u6807\u6746\u6848\u4F8B\uFF08RAG\uFF09+\u73B0\u72B6\u8BCA\u65AD\uFF08\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u6218\u7565\u6846\u67B6\u6A21\u677F\u8BED\u4E49\uFF08L1\uFF09", infer: "\u63A8\u74061:1\uFF1A\u6218\u7565\u8349\u6848\uFF08\u5168\u5BA1\uFF0C\u7BA1\u7406\u5C42\u5B9A\u7A3F\uFF09", l5: "Chunk\uFF1A\u6807\u6746\u6848\u4F8B\u5207\u7247\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u7248\u8349\u6848+\u8BC4\u5BA1\u72B6\u6001" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "IT\u4EF7\u503C\u6807\u51C6\u751F\u6210\u4E0E\u57FA\u51C6\u5BF9\u6807\uFF08\u8F85\u52A9\uFF09", train: "\u8BAD\u7EC31:1\uFF1A\u5BF9\u6807\u6848\u4F8B\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u4E1A\u754C\u57FA\u51C6\u6570\u636E/\u5185\u90E8\u7EE9\u6548\uFF08\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u4EF7\u503C\u6807\u51C6\u8BED\u4E49\uFF08L1\uFF09", infer: "\u63A8\u74061:1\uFF1A\u6807\u51C6\u8349\u6848+\u5BF9\u6807\u7ED3\u679C\uFF08\u5168\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u57FA\u51C6\u6307\u6807\u503C\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u4EF7\u503C\u6807\u51C6\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6B21\u5BF9\u6807\u8BB0\u5F55" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "IT\u7EC4\u5408\u6295\u8D44\u5E73\u8861\u4F18\u5316\u5EFA\u8BAE", train: "\u8BAD\u7EC31:1\uFF1A\u7EC4\u5408\u914D\u7F6E\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u9879\u76EE\u7EC4\u5408\u53F0\u8D26/\u9884\u7B97/\u98CE\u9669\u767B\u8BB0\u518C\uFF08\u8868+\u56FE\uFF09", model: "\u4E8B\u74061:1\uFF1A\u6295\u8D44\u5E73\u8861\u7EA6\u675F\u2014\u2014\u98CE\u9669\xD7\u56DE\u62A5\xD7\u6218\u7565\u5951\u5408\uFF08L1\uFF09", infer: "\u63A8\u74061:1\uFF1A\u5E73\u8861\u914D\u7F6E\u5EFA\u8BAE\uFF08\u5168\u5BA1\uFF09", l5: "Triple\uFF1A\u9879\u76EE-\u4F9D\u8D56-\u8D44\u6E90\u51B2\u7A81\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u5E73\u8861\u7EA6\u675F\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u7248\u914D\u7F6E\u65B9\u6848" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "IT\u6295\u8D44\u9879\u76EE\u667A\u80FD\u8BC4\u4F30\uFF08\u542B\u9879\u76EE\u7ACB\u9879\uFF09", train: "\u8BAD\u7EC31:1\uFF1A\u5386\u53F2\u7ACB\u9879\u51B3\u7B56\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u7ACB\u9879\u4E66/\u53EF\u7814\u62A5\u544A\uFF08RAG\uFF09+\u5386\u53F2\u9879\u76EE\u7EE9\u6548\uFF08\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u7ACB\u9879\u8BC4\u4F30\u51C6\u5219\u672C\u4F53\uFF08L1\u2192L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u8BC4\u4F30\u62A5\u544A+\u7ACB\u9879\u5EFA\u8BAE\uFF08\u5168\u5BA1\uFF1BH1\uFF1A\u7ACB\u9879\u62CD\u677F\u7559\u4EBA\uFF09", l5: "Chunk\uFF1A\u53EF\u7814\u62A5\u544A\u5207\u7247\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u8BC4\u4F30\u51C6\u5219\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u9879\u76EE\u8BC4\u4F30\u8BB0\u5F55" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "IT\u9879\u76EE\u4F18\u5148\u7EA7\u591A\u51C6\u5219\u6392\u5E8F", train: "\u8BAD\u7EC31:1\uFF1A\u6392\u5E8F\u6848\u4F8B\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u9879\u76EE\u6E05\u5355/\u8D44\u6E90\u7EA6\u675F/\u4EF7\u503C\u8BC4\u5206\uFF08\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u591A\u51C6\u5219\u6743\u91CD\u4E0E\u6392\u5E8F\u89C4\u5219\uFF08L2\uFF0C\u53EF\u673A\u5BA1\uFF09", infer: "\u63A8\u74061:1\uFF1A\u4F18\u5148\u7EA7\u5E8F\u5217\uFF08\u5168\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u5404\u51C6\u5219\u5F97\u5206\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u6743\u91CD\u4E0E\u6392\u5E8F\u89C4\u5219\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u7248\u6392\u5E8F\u7ED3\u679C" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "IT\u8D44\u6E90\u4E0E\u6218\u7565\u4F18\u5148\u7EA7\u5339\u914D\u4F18\u5316", train: "\u8BAD\u7EC31:1\uFF1A\u5339\u914D\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u8D44\u6E90\u6295\u5165\u53F0\u8D26/\u6218\u7565\u4E3B\u9898\u6620\u5C04\uFF08\u8868+\u56FE\uFF09", model: "\u4E8B\u74061:1\uFF1A\u5339\u914D\u5EA6\u8BC4\u4F30\u89C4\u5219\uFF08L1\uFF09", infer: "\u63A8\u74061:1\uFF1A\u8D44\u6E90\u8C03\u6574\u5EFA\u8BAE\uFF08\u5168\u5BA1\uFF09", l5: "Triple\uFF1A\u8D44\u6E90-\u9879\u76EE-\u6218\u7565\u4E3B\u9898\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u5339\u914D\u5EA6\u89C4\u5219\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761\u5339\u914D\u8BC4\u4F30" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "IT\u7EC4\u5408\u4E0E\u4E1A\u52A1\u76EE\u6807\u5BF9\u9F50\u5206\u6790", train: "\u8BAD\u7EC31:1\uFF1A\u5BF9\u9F50\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u4E1A\u52A1\u6218\u7565\u76EE\u6807/\u7EC4\u5408\u6E05\u5355/KPI\uFF08\u8868+\u56FE\uFF09", model: "\u4E8B\u74061:1\uFF1A\u5BF9\u9F50\u6620\u5C04\u8BED\u4E49\uFF08L1\uFF09", infer: "\u63A8\u74061:1\uFF1A\u5BF9\u9F50\u5EA6\u5206\u6790\uFF08\u5168\u5BA1\uFF09", l5: "Triple\uFF1A\u9879\u76EE-\u652F\u6491-\u4E1A\u52A1\u76EE\u6807\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u5BF9\u9F50\u89C4\u5219\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u671F\u5BF9\u9F50\u5206\u6790" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "\u4F01\u4E1A\u67B6\u6784\u539F\u5219\u8349\u6848\u751F\u6210\uFF08\u8F85\u52A9\uFF09", train: "\u8BAD\u7EC31:1\uFF1A\u67B6\u6784\u539F\u5219\u8BED\u6599", fact: "\u4E8B\u5B9EN:M\uFF1A\u67B6\u6784\u8D44\u4EA7/\u884C\u4E1A\u6846\u67B6\uFF08RAG\uFF09", model: "\u4E8B\u74061:1\uFF1A\u539F\u5219\u6A21\u677F\u8BED\u4E49\uFF08L1\uFF09", infer: "\u63A8\u74061:1\uFF1A\u539F\u5219\u8349\u6848\uFF08\u5168\u5BA1\uFF0C\u67B6\u6784\u59D4\u5458\u4F1A\u5B9A\uFF09", l5: "Chunk\uFF1A\u6846\u67B6\u6587\u6863\u5207\u7247\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761\u539F\u5219\u8349\u6848+\u8BC4\u5BA1\u6001" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "\u4F01\u4E1A\u67B6\u6784\u6CBB\u7406\u4E0E\u5408\u89C4\u5BA1\u67E5\uFF08\u542B\u6F02\u79FB/\u7B26\u5408\u6027\uFF09", train: "\u8BAD\u7EC31:1\uFF1A\u8FDD\u89C4\u6848\u4F8B\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u67B6\u6784\u5236\u54C1\u5E93/\u9879\u76EE\u8BBE\u8BA1\u6587\u6863/\u6280\u672F\u9009\u578B\uFF08GraphRAG\u4F9D\u8D56\u56FE\u8C31\uFF09", model: "\u4E8B\u74061:1\uFF1A\u67B6\u6784\u6807\u51C6\u4E0E\u6F02\u79FB\u5224\u5B9A\u672C\u4F53\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u5408\u89C4\u7ED3\u8BBA+\u6F02\u79FB\u6E05\u5355\uFF08\u5168\u5BA1\uFF09", l5: "Triple\uFF1A\u7EC4\u4EF6-\u4F9D\u8D56-\u8FDD\u89C4\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u67B6\u6784\u6807\u51C6\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u9879\u76EE\u5BA1\u67E5\u8BB0\u5F55" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "\u6280\u672F\u7814\u7A76\u6D1E\u5BDF\u751F\u6210", train: "\u8BAD\u7EC31:1\uFF1A\u7EFC\u8FF0\u8BED\u6599", fact: "\u4E8B\u5B9EN:M\uFF1A\u8BBA\u6587/\u4E13\u5229/POC\u62A5\u544A\uFF08RAG\uFF09", model: "\u4E8B\u74061:1\uFF1A\u6D1E\u5BDF\u63D0\u70BC\u6846\u67B6\uFF08L1\uFF09", infer: "\u63A8\u74061:1\uFF1A\u7814\u7A76\u6D1E\u5BDF\u62A5\u544A\uFF08\u62BD\u5BA1\uFF09", l5: "Chunk\uFF1A\u6587\u732E\u5207\u7247\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u63D0\u70BC\u6846\u67B6\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u7BC7\u6D1E\u5BDF+\u91C7\u7528\u6001" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "EA\u89C6\u89D2\u9879\u76EE\u4EF7\u503C\u5206\u6790\u4E0E\u91CD\u6392\u5E8F\u8F93\u5165", train: "\u8BAD\u7EC31:1\uFF1A\u4EF7\u503C\u8BC4\u4F30\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u9879\u76EE\u6E05\u5355/\u67B6\u6784\u4F9D\u8D56\u56FE\u8C31\uFF08GraphRAG\uFF09", model: "\u4E8B\u74061:1\uFF1AEA\u4EF7\u503C\u8BC4\u4F30\u89C4\u5219\uFF08L1\uFF09", infer: "\u63A8\u74061:1\uFF1A\u91CD\u6392\u5E8F\u5EFA\u8BAE\uFF08\u5168\u5BA1\uFF09", l5: "Triple\uFF1A\u9879\u76EE-\u590D\u7528-\u67B6\u6784\u8D44\u4EA7\uFF1B\u5355\u6761\u8BED\u4E49\uFF1AEA\u4EF7\u503C\u89C4\u5219\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u9879\u76EE\u4EF7\u503C\u8BC4\u4F30" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "IT\u670D\u52A1\u8FD0\u8425\u4E0E\u6D41\u7A0B\u8981\u6C42\u8BC6\u522B", train: "\u8BAD\u7EC31:1\uFF1A\u6D41\u7A0B\u6587\u6863\u8BED\u6599", fact: "\u4E8B\u5B9EN:M\uFF1A\u6D41\u7A0B\u6846\u67B6/\u5DE5\u5355\u6570\u636E/\u670D\u52A1\u76EE\u5F55\uFF08RAG+\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u6D41\u7A0B\u8981\u6C42\u8BC6\u522B\u6A21\u677F\uFF08L1\u2192L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u8981\u6C42\u6E05\u5355\uFF08\u5168\u5BA1\uFF09", l5: "Chunk\uFF1A\u6D41\u7A0B\u6587\u6863\u5207\u7247\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u8981\u6C42\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u7248\u8981\u6C42\u6E05\u5355" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "IT\u670D\u52A1\u76EE\u5F55\u81EA\u52A8\u6784\u5EFA\u4E0E\u7EF4\u62A4", train: "\u8BAD\u7EC31:1\uFF1A\u670D\u52A1\u6761\u76EE\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1ACMDB/\u5DE5\u5355/\u76D1\u63A7\u544A\u8B66\u2014\u2014\u670D\u52A1\u53D1\u73B0\u4FE1\u53F7\uFF08\u8868+\u56FE\uFF09", model: "\u4E8B\u74061:1\uFF1A\u670D\u52A1\u5206\u7C7B\u672C\u4F53\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u76EE\u5F55\u6784\u5EFA/\u66F4\u65B0\u5EFA\u8BAE\uFF08\u5168\u5BA1\uFF09", l5: "Triple\uFF1ACI-\u652F\u6491-\u670D\u52A1\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u670D\u52A1\u5206\u7C7B\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761\u76EE\u5F55\u66F4\u65B0" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "IT\u7EE9\u6548\u76D1\u63A7\u5206\u6790\u4E0E\u504F\u5DEE\u9884\u8B66", train: "\u8BAD\u7EC31:1\uFF1A\u504F\u5DEE\u8BC6\u522B\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1AKPI\u65F6\u5E8F/\u9879\u76EE\u8FDB\u5EA6\uFF08\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u504F\u5DEE\u9608\u503C\u4E0E\u9884\u8B66\u89C4\u5219\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u504F\u5DEE\u9884\u8B66\uFF08\u62BD\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1AKPI\u5B9E\u9645vs\u76EE\u6807\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u9608\u503C\u89C4\u5219\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761\u9884\u8B66\u8BB0\u5F55" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "IT\u7EE9\u6548KPI\u4F53\u7CFB\u751F\u6210\uFF08\u8F85\u52A9\uFF09", train: "\u8BAD\u7EC31:1\uFF1A\u6307\u6807\u4F53\u7CFB\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u6218\u7565\u76EE\u6807/\u5386\u53F2KPI\uFF08\u8868+RAG\uFF09", model: "\u4E8B\u74061:1\uFF1AKPI\u5206\u89E3\u8BED\u4E49\uFF08L1\uFF09", infer: "\u63A8\u74061:1\uFF1AKPI\u4F53\u7CFB\u8349\u6848\uFF08\u5168\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u6307\u6807\u5B9A\u4E49/\u53E3\u5F84\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u5206\u89E3\u89C4\u5219\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u7248KPI\u8349\u6848" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "\u6574\u4F53IT\u7EE9\u6548\u6307\u6807\u5206\u6790\u4E0E\u8D28\u91CF\u7B26\u5408\u6027\u5224\u5B9A", train: "\u8BAD\u7EC31:1\uFF1A\u7EE9\u6548\u8BC4\u4F30\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u5168\u57DFKPI\u6570\u636E/\u8D28\u91CF\u6807\u51C6\uFF08\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u7B26\u5408\u6027\u5224\u5B9A\u89C4\u5219\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u7EE9\u6548\u5224\u5B9A\u62A5\u544A\uFF08\u5168\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u6307\u6807\u503C/\u8FBE\u6807\u6001\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u7B26\u5408\u6027\u89C4\u5219\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u671F\u5224\u5B9A\u8BB0\u5F55" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "IT\u8D22\u52A1\u7EE9\u6548\u5206\u6790\u4E0E\u76C8\u5229\u9884\u6D4B", train: "\u8BAD\u7EC31:1\uFF1A\u76C8\u5229\u9884\u6D4B\u8BAD\u7EC3\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1AIT\u9884\u7B97/\u5B9E\u9645\u6210\u672C/\u4E91\u8D26\u5355/\u5206\u644A\u89C4\u5219\uFF08\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u8D22\u52A1\u7EE9\u6548\u5206\u6790\u8BED\u4E49\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u8D22\u52A1\u5206\u6790+\u76C8\u5229\u9884\u6D4B\uFF08\u5168\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u9884\u7B97\u6267\u884C\u7387/\u5355\u4F4D\u6210\u672C\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u5206\u6790\u6A21\u578B\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u671F\u9884\u6D4B\u8BB0\u5F55" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "IT\u4EF7\u503C\u4E0E\u6536\u76CA\u6210\u672C\u5206\u6790", train: "\u8BAD\u7EC31:1\uFF1A\u6536\u76CA\u5206\u6790\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u9879\u76EE\u6295\u5165/\u4E1A\u52A1\u6536\u76CA\u6570\u636E\uFF08\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u6536\u76CA\u8BC6\u522B\u4E0E\u644A\u9500\u89C4\u5219\uFF08L1\uFF09", infer: "\u63A8\u74061:1\uFF1A\u4EF7\u503C\u5206\u6790\u62A5\u544A\uFF08\u5168\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u6295\u5165/\u6536\u76CA/\u56DE\u6536\u671F\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u644A\u9500\u89C4\u5219\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u9879\u76EE\u4EF7\u503C\u5206\u6790" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "IT\u8D44\u6E90\u914D\u7F6E\u4F18\u5316\u5EFA\u8BAE\uFF08\u542B\u9879\u76EE\u8D44\u6E90\u6295\u5165\u5206\u6790\uFF09", train: "\u8BAD\u7EC31:1\uFF1A\u914D\u7F6E\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u8D44\u6E90\u6295\u5165\u586B\u62A5/\u5DE5\u65F6/\u5BB9\u91CF\uFF08\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u914D\u7F6E\u4F18\u5316\u6A21\u578B\u89C4\u5219\uFF08L1\uFF09", infer: "\u63A8\u74061:1\uFF1A\u4F18\u5316\u5EFA\u8BAE\uFF08\u5168\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u4EBA\u65F6/\u5229\u7528\u7387\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u4F18\u5316\u89C4\u5219\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u7248\u4F18\u5316\u5EFA\u8BAE" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "IT\u9879\u76EE-\u670D\u52A1\u4F9D\u8D56\u5173\u7CFB\u8BC6\u522B\u4E0E\u5F71\u54CD\u5206\u6790", train: "\u8BAD\u7EC31:1\uFF1A\u4F9D\u8D56\u62BD\u53D6\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1ACMDB\u4F9D\u8D56\u56FE\u8C31/\u9879\u76EE\u6E05\u5355/\u670D\u52A1\u76EE\u5F55\uFF08GraphRAG\uFF09", model: "\u4E8B\u74061:1\uFF1A\u4F9D\u8D56\u5173\u7CFB\u8BED\u4E49\u89C4\u5219\uFF08L1\uFF09", infer: "\u63A8\u74061:1\uFF1A\u4F9D\u8D56\u56FE\u8C31+\u5F71\u54CD\u5206\u6790\uFF08\u5168\u5BA1\uFF09", l5: "Triple\uFF1A\u9879\u76EE-\u5F71\u54CD-\u670D\u52A1\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u4F9D\u8D56\u8BED\u4E49\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761\u5F71\u54CD\u94FE\u5206\u6790" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "IT\u670D\u52A1\u4E0E\u9879\u76EE\u7EE9\u6548\u62A5\u544A\u81EA\u52A8\u751F\u6210\uFF08\u542B\u9879\u76EE\u8FD0\u8425\u5206\u6790\uFF09", train: "\u8BAD\u7EC31:1\uFF1A\u62A5\u544A\u8BED\u6599", fact: "\u4E8B\u5B9EN:M\uFF1AKPI/\u9879\u76EE\u8FD0\u8425\u6570\u636E/\u62A5\u544A\u6A21\u677F\uFF08\u8868+RAG\uFF09", model: "\u4E8B\u74061:1\uFF1A\u62A5\u544A\u7ED3\u6784\u8BED\u4E49\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u7EE9\u6548\u62A5\u544A\uFF08\u62BD\u5BA1\uFF09", l5: "Chunk\uFF1A\u6A21\u677F\u4E0E\u89E3\u8BFB\u5207\u7247\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u62A5\u544A\u7ED3\u6784\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u671F\u62A5\u544A+\u53D1\u5E03\u6001" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "IT\u91C7\u8D2D\u9009\u578B\u8BC4\u4F30\uFF08\u8F85\u52A9\uFF09", train: "\u8BAD\u7EC31:1\uFF1A\u9009\u578B\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u4F9B\u5E94\u5546\u4E0E\u4EA7\u54C1\u8D44\u6599/POC\u7ED3\u679C\uFF08RAG+\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u9009\u578B\u8BC4\u5206\u89C4\u5219\uFF08L1\uFF09", infer: "\u63A8\u74061:1\uFF1A\u9009\u578B\u5EFA\u8BAE\uFF08\u5168\u5BA1\uFF09", l5: "Chunk\uFF1A\u4EA7\u54C1\u8D44\u6599\u5207\u7247\uFF1B\u5B57\u6BB5\uFF1A\u8BC4\u5206\u503C\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u9009\u578B\u89C4\u5219\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6B21\u9009\u578B\u8BC4\u4F30" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "\u7EC4\u5408\u7EE9\u6548\u6309\u4EF7\u503C\u6807\u51C6\u8BC4\u4F30", train: "\u8BAD\u7EC31:1\uFF1A\u8BC4\u4F30\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u7EC4\u5408\u7EE9\u6548\u6570\u636E/\u4EF7\u503C\u6807\u51C6\uFF08\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u7EE9\u6548-\u6807\u51C6\u6620\u5C04\u89C4\u5219\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u7EC4\u5408\u7EE9\u6548\u8BC4\u4F30\uFF08\u5168\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u6807\u51C6\u8FBE\u6210\u5EA6\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u6620\u5C04\u89C4\u5219\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u671F\u7EC4\u5408\u8BC4\u4F30" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "IT\u7EC4\u5408\u6295\u8D44\u4EF7\u503C\u91CF\u5316", train: "\u8BAD\u7EC31:1\uFF1A\u91CF\u5316\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u9879\u76EE\u6536\u76CA\u6210\u672C\u65F6\u5E8F/\u4EF7\u503C\u6807\u51C6\uFF08\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u91CF\u5316\u6A21\u578B\u89C4\u5219\uFF08L1\uFF09", infer: "\u63A8\u74061:1\uFF1A\u4EF7\u503C\u91CF\u5316\u7ED3\u679C\uFF08\u62BD\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u91CF\u5316\u6307\u6807\u503C\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u91CF\u5316\u89C4\u5219\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u9879\u76EE\u91CF\u5316\u8BB0\u5F55" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "\u8D8B\u52BF\u9A71\u52A8\u7684IT\u7EC4\u5408\u8C03\u6574\u5EFA\u8BAE", train: "\u8BAD\u7EC31:1\uFF1A\u8C03\u6574\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u6280\u672F\u8D8B\u52BF/\u7EC4\u5408\u72B6\u6001\uFF08RAG+\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u8C03\u6574\u89E6\u53D1\u89C4\u5219\uFF08L1\uFF09", infer: "\u63A8\u74061:1\uFF1A\u8C03\u6574\u5EFA\u8BAE\uFF08\u5168\u5BA1\uFF09", l5: "Chunk\uFF1A\u8D8B\u52BF\u62A5\u544A\u5207\u7247\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u89E6\u53D1\u89C4\u5219\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u7248\u8C03\u6574\u5EFA\u8BAE" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "\u65B0\u5174\u6280\u672F\u6982\u5FF5\u4E0E\u7EC4\u7EC7\u9002\u914D\u6027\u8BC4\u4F30\uFF08AI\u8BC4\u4F30AI\uFF09", train: "\u8BAD\u7EC31:1\uFF1A\u9002\u914D\u8BC4\u4F30\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u7EC4\u7EC7\u80FD\u529B\u753B\u50CF/\u6280\u672F\u96F7\u8FBE/POC\u6570\u636E\uFF08\u8868+\u56FE\uFF09", model: "\u4E8B\u74061:1\uFF1A\u9002\u914D\u6027\u8BC4\u4F30\u6846\u67B6\u2014\u2014\u542BAI\u80FD\u529B\u5143\u6A21\u578B\uFF08L1\uFF09", infer: "\u63A8\u74061:1\uFF1A\u9002\u914D\u6027\u8BC4\u4F30\u62A5\u544A\uFF08\u5168\u5BA1\uFF09", l5: "Triple\uFF1A\u6280\u672F-\u8981\u6C42-\u80FD\u529B\u7F3A\u53E3\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u9002\u914D\u51C6\u5219\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6280\u672F\u8BC4\u4F30\u8BB0\u5F55" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "\u6280\u672F\u6982\u5FF5\u4E0E\u80FD\u529B\u8981\u7D20\u8BC6\u522B", train: "\u8BAD\u7EC31:1\uFF1A\u8981\u7D20\u62BD\u53D6\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u6280\u672F\u6587\u6863/\u4E13\u5229/\u96F7\u8FBE\uFF08RAG\uFF09", model: "\u4E8B\u74061:1\uFF1A\u6982\u5FF5-\u80FD\u529B\u62BD\u53D6\u6A21\u5F0F\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u6982\u5FF5\u8981\u7D20\u6E05\u5355\uFF08\u62BD\u5BA1\uFF09", l5: "Chunk\uFF1A\u6280\u672F\u6587\u6863\u5207\u7247\uFF1BTriple\uFF1A\u6982\u5FF5-\u5C5E\u4E8E-\u80FD\u529B\u57DF\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761\u8981\u7D20\u62BD\u53D6" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "IT\u7814\u7A76\u9879\u76EE\u6267\u884C\u52A0\u901F\uFF08\u8F85\u52A9\uFF09", train: "\u8BAD\u7EC31:1\uFF1A\u9886\u57DF\u8BED\u6599", fact: "\u4E8B\u5B9EN:M\uFF1A\u6587\u732E/\u5B9E\u9A8C\u6570\u636E/\u4EE3\u7801\u4ED3\uFF08RAG\uFF09", model: "\u4E8B\u74061:1\uFF1A\u7814\u7A76\u65B9\u6CD5\u6A21\u677F\uFF08L1\uFF09", infer: "\u63A8\u74061:1\uFF1A\u52A0\u901F\u4EA7\u51FA\uFF08\u62BD\u5BA1\uFF0C\u8F85\u52A9\u578B\uFF09", l5: "Chunk\uFF1A\u6587\u732E\u4E0E\u5B9E\u9A8C\u8BB0\u5F55\u5207\u7247\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6B21\u52A0\u901F\u4EFB\u52A1\u8BB0\u5F55" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "IT\u7814\u7A76\u9879\u76EE\u6210\u679C\u5BF9\u7167\u8BC4\u4F30", train: "\u8BAD\u7EC31:1\uFF1A\u6210\u679C\u8BC4\u4F30\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u7ACB\u9879\u76EE\u6807\u4E66/\u6210\u679C\u62A5\u544A/\u91CC\u7A0B\u7891\uFF08RAG+\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u5BF9\u7167\u8BC4\u4F30\u51C6\u5219\uFF08L1\u2192L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u5BF9\u7167\u8BC4\u4F30\u62A5\u544A\uFF08\u5168\u5BA1\uFF09", l5: "Chunk\uFF1A\u6210\u679C\u62A5\u544A\u5207\u7247\uFF1B\u5B57\u6BB5\uFF1A\u76EE\u6807\u8FBE\u6210\u5EA6\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u9879\u76EE\u5BF9\u7167\u8BC4\u4F30" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "\u521B\u65B0\u6982\u5FF5\u53EF\u884C\u6027\u8BC4\u4F30", train: "\u8BAD\u7EC31:1\uFF1A\u53EF\u884C\u6027\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1APOC\u6570\u636E/\u8D44\u6E90\u7EA6\u675F/\u5E02\u573A\u4FE1\u53F7\uFF08\u8868+RAG\uFF09", model: "\u4E8B\u74061:1\uFF1A\u53EF\u884C\u6027\u8BC4\u4F30\u7EF4\u5EA6\u89C4\u5219\uFF08L1\uFF09", infer: "\u63A8\u74061:1\uFF1A\u53EF\u884C\u6027\u7ED3\u8BBA\uFF08\u5168\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u5404\u7EF4\u5EA6\u8BC4\u5206\uFF1BChunk\uFF1A\u5E02\u573A\u4FE1\u53F7\u5207\u7247\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6982\u5FF5\u53EF\u884C\u6027\u8BB0\u5F55" },
  { l2: "10.2 IT\u7B56\u7565\u4E0E\u89C4\u5212", a3: "IT\u521B\u65B0\u6295\u8D44\u957F\u671F\u914D\u7F6E\u89C4\u5212\u6A21\u62DF\uFF08\u8F85\u52A9\uFF09", train: "\u8BAD\u7EC31:1\uFF1A\u60C5\u666F\u6A21\u62DF\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u6295\u8D44\u5386\u53F2/\u8D8B\u52BF\u60C5\u666F\uFF08\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u914D\u7F6E\u89C4\u5212\u6A21\u62DF\u89C4\u5219\uFF08L1\uFF09", infer: "\u63A8\u74061:1\uFF1A\u914D\u7F6E\u89C4\u5212\u6A21\u62DF\uFF08\u5168\u5BA1\uFF0C\u8F85\u52A9\u578B\uFF09", l5: "\u5B57\u6BB5\uFF1A\u914D\u7F6E\u6BD4\u4F8B/\u60C5\u666F\u53C2\u6570\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u6A21\u62DF\u89C4\u5219\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u7248\u6A21\u62DF\u7ED3\u679C" },
  { l2: "10.3 \u5B89\u5168\u4E0E\u98CE\u9669\u7BA1\u7406", a3: "\u5B89\u5168\u98CE\u9669\u6301\u7EED\u8BC6\u522B\u4E0E\u5173\u952E\u98CE\u9669\u5224\u5B9A", train: "\u8BAD\u7EC31:1\uFF1A\u98CE\u9669\u6848\u4F8B\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u8D44\u4EA7\u6E05\u5355/\u6F0F\u6D1E\u5E93/\u5A01\u80C1\u60C5\u62A5/\u98CE\u9669\u767B\u8BB0\u518C\uFF08\u8868+RAG+\u56FE\uFF09", model: "\u4E8B\u74061:1\uFF1A\u98CE\u9669\u8BC6\u522B\u4E0E\u5173\u952E\u6027\u5224\u5B9A\u672C\u4F53\uFF08L1\u2192L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u98CE\u9669\u6E05\u5355+\u5173\u952E\u98CE\u9669\uFF08\u5168\u5BA1\uFF09", l5: "Triple\uFF1A\u8D44\u4EA7-\u66B4\u9732-\u5A01\u80C1\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u98CE\u9669\u5224\u5B9A\u89C4\u5219\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761\u98CE\u9669\u8BB0\u5F55" },
  { l2: "10.3 \u5B89\u5168\u4E0E\u98CE\u9669\u7BA1\u7406", a3: "\u5A01\u80C1\u60C5\u62A5\u5206\u6790\u4E0E\u6076\u610F\u6D3B\u52A8\u5224\u5B9A", train: "\u8BAD\u7EC31:1\uFF1A\u6076\u610F\u6837\u672C\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u5A01\u80C1\u60C5\u62A5\u6E90/\u6D41\u91CF\u65E5\u5FD7/\u544A\u8B66\uFF08RAG+\u56FE\uFF09", model: "\u4E8B\u74061:1\uFF1A\u5A01\u80C1\u5206\u7C7B\u4E0E\u6076\u610F\u5224\u5B9A\u672C\u4F53\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u5A01\u80C1\u5224\u5B9A+\u5904\u7F6E\u5EFA\u8BAE\uFF08\u5168\u5BA1\uFF1BH1\u5F31+H2\u5F31\uFF1A\u5904\u7F6E\u987B\u4EBA\u5DE5\u6388\u6743\uFF09", l5: "Chunk\uFF1A\u60C5\u62A5\u5207\u7247\uFF1BTriple\uFF1AIP/\u57DF\u540D-\u5173\u8054-\u6076\u610F\u6D3B\u52A8\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761\u5A01\u80C1\u5224\u5B9A+\u6388\u6743\u6001" },
  { l2: "10.3 \u5B89\u5168\u4E0E\u98CE\u9669\u7BA1\u7406", a3: "IT\u8D44\u4EA7\u5B89\u5168\u98CE\u9669\u7EFC\u5408\u8BC4\u4F30\uFF08\u542B\u6F0F\u6D1E\u68C0\u6D4B/\u6E17\u900F\uFF09", train: "\u8BAD\u7EC31:1\uFF1A\u6F0F\u6D1E-\u8D44\u4EA7\u6620\u5C04\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1ACMDB/\u6F0F\u6D1E\u626B\u63CF\u7ED3\u679C/\u6E17\u900F\u6D4B\u8BD5\u62A5\u544A\uFF08\u8868+RAG\uFF09", model: "\u4E8B\u74061:1\uFF1A\u98CE\u9669\u8BC4\u4F30\u77E9\u9635\u89C4\u5219\uFF08L1\u2192L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u98CE\u9669\u8BC4\u4F30\u62A5\u544A\uFF08\u5168\u5BA1\uFF1BH1\uFF1A\u6E17\u900F\u9650\u6388\u6743\u8303\u56F4\u672C\u4F53\uFF09", l5: "\u5B57\u6BB5\uFF1A\u6F0F\u6D1E\u7B49\u7EA7/\u66B4\u9732\u9762\uFF1BChunk\uFF1A\u6E17\u900F\u62A5\u544A\u5207\u7247\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u98CE\u9669\u77E9\u9635\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u8D44\u4EA7\u8BC4\u4F30\u8BB0\u5F55" },
  { l2: "10.3 \u5B89\u5168\u4E0E\u98CE\u9669\u7BA1\u7406", a3: "\u5B89\u5168\u6F0F\u6D1E\u4FEE\u590D\u4E0E\u7F13\u89E3\u65B9\u6848\u4F18\u9009", train: "\u8BAD\u7EC31:1\uFF1A\u4FEE\u590D\u6848\u4F8B\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u6F0F\u6D1E\u5E93/\u8865\u4E01\u77E5\u8BC6\u5E93/\u4FEE\u590D\u6848\u4F8B\uFF08RAG\uFF09", model: "\u4E8B\u74061:1\uFF1A\u4FEE\u590D\u65B9\u6848\u4F18\u9009\u89C4\u5219\uFF08L1\uFF09", infer: "\u63A8\u74061:1\uFF1A\u4FEE\u590D\u7F13\u89E3\u5EFA\u8BAE\uFF08\u5168\u5BA1\uFF09", l5: "Chunk\uFF1A\u8865\u4E01\u4E0E\u65B9\u6848\u5207\u7247\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u4F18\u9009\u89C4\u5219\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6F0F\u6D1E\u65B9\u6848\u8BB0\u5F55" },
  { l2: "10.3 \u5B89\u5168\u4E0E\u98CE\u9669\u7BA1\u7406", a3: "\u5B89\u5168\u4E8B\u4EF6\u5206\u7EA7\u4E0E\u6839\u56E0\u8BC6\u522B", train: "\u8BAD\u7EC31:1\uFF1A\u4E8B\u4EF6\u6848\u4F8B\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u4E8B\u4EF6\u5355/\u544A\u8B66/\u53D6\u8BC1\u65E5\u5FD7\uFF08\u8868+RAG\uFF09", model: "\u4E8B\u74061:1\uFF1A\u4E8B\u4EF6\u5206\u7EA7\u4E0E\u6839\u56E0\u6A21\u5F0F\u672C\u4F53\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u5206\u7EA7+\u6839\u56E0\u62A5\u544A\uFF08\u5168\u5BA1\uFF1BH1+H2\uFF1A\u5C01\u7981\u5904\u7F6E\u987B\u672C\u4F53\u7EA6\u675F+\u4EBA\u5DE5\u6388\u6743\uFF09", l5: "\u5B57\u6BB5\uFF1A\u4E8B\u4EF6\u7B49\u7EA7/\u5F71\u54CD\u9762\uFF1BTriple\uFF1A\u4E8B\u4EF6-\u6839\u56E0-\u8D44\u4EA7\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u4E8B\u4EF6\u5206\u7EA7\u8BB0\u5F55+\u6388\u6743\u94FE" },
  { l2: "10.3 \u5B89\u5168\u4E0E\u98CE\u9669\u7BA1\u7406", a3: "\u5B89\u5168\u544A\u8B66\u5206\u6790\u4E0E\u5206\u7EA7\u9884\u8B66", train: "\u8BAD\u7EC31:1\uFF1A\u544A\u8B66\u5206\u7C7B\u8BAD\u7EC3\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1ASIEM\u544A\u8B66/\u5B89\u5168\u65E5\u5FD7\u65F6\u5E8F\uFF08\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u544A\u8B66\u5206\u7EA7\u89C4\u5219\uFF08L1\u2192L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u5206\u7EA7\u9884\u8B66\uFF08\u62BD\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u544A\u8B66\u7EA7\u522B/\u7F6E\u4FE1\u5EA6\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u5206\u7EA7\u89C4\u5219\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761\u544A\u8B66\u5224\u5B9A" },
  { l2: "10.3 \u5B89\u5168\u4E0E\u98CE\u9669\u7BA1\u7406", a3: "\u5B89\u5168\u9632\u62A4\u6709\u6548\u6027\u5206\u6790", train: "\u8BAD\u7EC31:1\uFF1A\u7B56\u7565\u5BA1\u8BA1\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u9632\u62A4\u914D\u7F6E/\u7B56\u7565/\u8BBF\u95EE\u65E5\u5FD7/\u5BA1\u8BA1\u62A5\u544A\uFF08\u8868+RAG\uFF09", model: "\u4E8B\u74061:1\uFF1A\u9632\u62A4\u6709\u6548\u6027\u672C\u4F53\u2014\u2014H2\uFF1A\u8BBF\u95EE\u63A7\u5236\u8BED\u4E49\u673A\u5668\u53EF\u6821\u9A8C\uFF08L1\u2192L2\uFF0C\u987BL2\u672C\u4F53\uFF09", infer: "\u63A8\u74061:1\uFF1A\u6709\u6548\u6027\u8BC4\u4F30\uFF08\u5168\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u7B56\u7565\u547D\u4E2D/\u653E\u884C\u7387\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u6709\u6548\u6027\u5224\u5B9A\u6761\u76EE\uFF08\u53EF\u6821\u9A8C\uFF09\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6B21\u8BC4\u4F30\u8BB0\u5F55" },
  { l2: "10.3 \u5B89\u5168\u4E0E\u98CE\u9669\u7BA1\u7406", a3: "\u8EAB\u4EFD\u8BA4\u8BC1\u4E0E\u6743\u9650\u5F02\u5E38\u5224\u5B9A\u3010\u60AC\u7F6E\u3011", train: "\u8BAD\u7EC31:1\uFF1A\u5F02\u5E38\u884C\u4E3A\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1ASSO\u8D26\u53F7/\u6388\u6743\u77E9\u9635/\u8BBF\u95EE\u65E5\u5FD7\uFF08\u9489\u9489/\u4F18\u7EF4\uFF09\uFF08\u8868+\u56FE\uFF09", model: "\u4E8B\u74061:1\uFF1A\u8EAB\u4EFD\u6388\u6743\u672C\u4F53\u2014\u2014H2\u786C\u7EA2\u7EBF\uFF1A\u6743\u9650\u8BED\u4E49\u5FC5\u987B\u673A\u5668\u53EF\u6821\u9A8C\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u6743\u9650\u5F02\u5E38\u6E05\u5355\uFF08\u5F3A\u5236\u4EBA\u5BA1\uFF09", l5: "Triple\uFF1A\u4E3B\u4F53-\u6743\u9650-\u8D44\u6E90\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u6388\u6743\u8BED\u4E49\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761\u5F02\u5E38+\u4EBA\u5BA1\u8BB0\u5F55" },
  { l2: "10.3 \u5B89\u5168\u4E0E\u98CE\u9669\u7BA1\u7406", a3: "\u5408\u89C4\u4E49\u52A1\u8BC6\u522B\u4E0E\u5DEE\u8DDD\u8BC4\u4F30\u3010\u60AC\u7F6E\u3011", train: "\u8BAD\u7EC31:1\uFF1A\u5408\u89C4\u6761\u6B3E\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u6CD5\u89C4\u5E93\uFF08\u7B49\u4FDD/\u4E2A\u4FDD\u6CD5/\u7F51\u5B89\u6CD5\uFF09/\u63A7\u5236\u63AA\u65BD\u6E05\u5355\uFF08RAG\uFF09", model: "\u4E8B\u74061:1\uFF1A\u4E49\u52A1-\u63A7\u5236\u6620\u5C04\u89C4\u5219\uFF08L1\u2192L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u5408\u89C4\u5DEE\u8DDD\u62A5\u544A\uFF08\u5168\u5BA1\uFF09", l5: "Chunk\uFF1A\u6CD5\u89C4\u5207\u7247\uFF1BTriple\uFF1A\u4E49\u52A1-\u5BF9\u5E94-\u63A7\u5236\u9879\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761\u5DEE\u8DDD\u8BC4\u4F30" },
  { l2: "10.4 IT\u4EA7\u54C1\u6784\u5EFA\u548C\u7BA1\u7406", a3: "\u4EA7\u54C1\u5EFA\u8BBE\u65B9\u6848\u8BC4\u4F30\u4E0E\u7ACB\u9879\u5206\u6790", train: "\u8BAD\u7EC31:1\uFF1A\u7ACB\u9879\u51B3\u7B56\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u65B9\u6848\u4E66/\u5386\u53F2\u7ACB\u9879/\u5E02\u573A\u4E0E\u6210\u672C\u6570\u636E\uFF08RAG+\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u7ACB\u9879\u8BC4\u4F30\u51C6\u5219\uFF08L2 \u672C\u4F53\uFF1A\u7ACB\u9879\u6743\u9650/\u5BA1\u6279\u8BED\u4E49\u673A\u5668\u53EF\u6821\u9A8C\uFF09", infer: "\u63A8\u74061:1\uFF1A\u8BC4\u4F30\u62A5\u544A+\u7ACB\u9879\u5EFA\u8BAE\uFF08\u5168\u5BA1\uFF1BH1\uFF1A\u7ACB\u9879\u62CD\u677F\u7559\u4EBA\uFF09", l5: "Chunk\uFF1A\u65B9\u6848\u4E66\u5207\u7247\uFF1B\u5B57\u6BB5\uFF1A\u8BC4\u5206/\u56DE\u6536\u671F\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u8BC4\u4F30\u51C6\u5219\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u9879\u76EE\u8BC4\u4F30\u8BB0\u5F55" },
  { l2: "10.4 IT\u4EA7\u54C1\u6784\u5EFA\u548C\u7BA1\u7406", a3: "\u4EA7\u54C1\u8DEF\u7EBF\u56FE\u4F18\u5148\u7EA7\u6392\u671F\u5EFA\u8BAE\uFF08\u8F85\u52A9\uFF09", train: "\u8BAD\u7EC31:1\uFF1A\u6392\u671F\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u9700\u6C42\u6C60/\u8D44\u6E90\u7EA6\u675F/\u4F9D\u8D56\u5173\u7CFB\uFF08\u8868+\u56FE\uFF09", model: "\u4E8B\u74061:1\uFF1A\u6392\u671F\u4F18\u5148\u89C4\u5219\uFF08L1\uFF09", infer: "\u63A8\u74061:1\uFF1A\u6392\u671F\u5EFA\u8BAE\uFF08\u5168\u5BA1\uFF1B\u6218\u7565\u53D6\u820D\u7559\u4EBA\uFF09", l5: "Triple\uFF1A\u9700\u6C42-\u4F9D\u8D56-\u6279\u6B21\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u6392\u671F\u89C4\u5219\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u7248\u6392\u671F\u5EFA\u8BAE" },
  { l2: "10.4 IT\u4EA7\u54C1\u6784\u5EFA\u548C\u7BA1\u7406", a3: "\u9700\u6C42\u627F\u63A5\u4E0E\u667A\u80FD\u5206\u6790\uFF08\u4EA7\u54C1/\u6570\u636E\u670D\u52A1/\u91C7\u8D2D\u4E09\u57DF\u540C\u578B\u5408\u5E76\uFF09", train: "\u8BAD\u7EC31:1\uFF1A\u9700\u6C42\u5206\u7C7B\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u4E09\u57DF\u9700\u6C42\u5355+\u539F\u578B\u53CD\u9988+\u5386\u53F2\u9700\u6C42\uFF08RAG\uFF09", model: "\u4E8B\u74061:1\uFF1A\u9700\u6C42\u89E3\u6790\u4E0E\u62C6\u89E3\u8BED\u4E49\uFF08L1\u2192L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u9700\u6C42\u5206\u6790\u6587\u6863\uFF08\u5168\u5BA1\uFF09", l5: "Chunk\uFF1A\u9700\u6C42\u63CF\u8FF0\u5207\u7247\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u89E3\u6790\u62C6\u89E3\u89C4\u5219\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761\u9700\u6C42\u5206\u6790\u8BB0\u5F55" },
  { l2: "10.4 IT\u4EA7\u54C1\u6784\u5EFA\u548C\u7BA1\u7406", a3: "\u4EA7\u54C1/\u6280\u672F\u65B9\u6848\u8BBE\u8BA1\u751F\u6210\uFF08\u542B\u7EA6\u675F\u8BC4\u4F30\uFF09", train: "\u8BAD\u7EC31:1\uFF1A\u65B9\u6848\u8BED\u6599", fact: "\u4E8B\u5B9EN:M\uFF1A\u8BBE\u8BA1\u89C4\u8303/\u67B6\u6784\u8D44\u4EA7/\u5386\u53F2\u65B9\u6848\uFF08RAG+\u56FE\uFF09", model: "\u4E8B\u74061:1\uFF1A\u8BBE\u8BA1\u7EA6\u675F\u8BC4\u4F30\u89C4\u5219\uFF08L1\uFF09", infer: "\u63A8\u74061:1\uFF1A\u65B9\u6848\u8349\u6848\uFF08\u5168\u5BA1\uFF1B\u8BBE\u8BA1\u8BC4\u5BA1\u91C7\u7EB3\u7559\u4EBA\uFF09", l5: "Chunk\uFF1A\u89C4\u8303\u4E0E\u5386\u53F2\u65B9\u6848\u5207\u7247\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u7EA6\u675F\u89C4\u5219\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u7248\u65B9\u6848\u8349\u6848+\u8BC4\u5BA1\u6001" },
  { l2: "10.4 IT\u4EA7\u54C1\u6784\u5EFA\u548C\u7BA1\u7406", a3: "AI\u7F16\u7801\u8F85\u52A9\u4E0E\u4EE3\u7801\u5BA1\u67E5", train: "\u8BAD\u7EC31:1\uFF1A\u4EE3\u7801\u7F3A\u9677\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u4EE3\u7801\u4ED3/PR\u8BB0\u5F55/CI\u626B\u63CF\u62A5\u544A\uFF08\u8868+RAG\uFF09", model: "\u4E8B\u74061:1\uFF1A\u7F16\u7801\u89C4\u8303\u4E0E\u7F3A\u9677\u6A21\u5F0F\uFF08L2 \u672C\u4F53\uFF1A\u5408\u7801\u95E8\u7981/\u5BA1\u6279\u8BED\u4E49\u673A\u5668\u53EF\u6821\u9A8C\uFF09", infer: "\u63A8\u74061:1\uFF1A\u4EE3\u7801\u5EFA\u8BAE+\u7F3A\u9677\u6E05\u5355\uFF08\u62BD\u5BA1\uFF1BH1\uFF1A\u751F\u4EA7\u5408\u7801\u7ECF\u4EBA\u5BA1+CI\u95E8\u7981\uFF09", l5: "Chunk\uFF1A\u4EE3\u7801\u7247\u6BB5\u5207\u7247\uFF1B\u5B57\u6BB5\uFF1A\u7F3A\u9677\u7C7B\u578B/\u4E25\u91CD\u5EA6\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6B21\u5BA1\u67E5\u8BB0\u5F55+\u95E8\u7981\u6001" },
  { l2: "10.4 IT\u4EA7\u54C1\u6784\u5EFA\u548C\u7BA1\u7406", a3: "\u8D28\u91CF\u9A8C\u8BC1\u4E0E\u6D4B\u8BD5\u7528\u4F8B\u751F\u6210", train: "\u8BAD\u7EC31:1\uFF1A\u7528\u4F8B\u8BED\u6599", fact: "\u4E8B\u5B9EN:M\uFF1A\u9700\u6C42/\u4EE3\u7801\u53D8\u66F4/\u5386\u53F2\u7528\u4F8B/\u7F3A\u9677\u5E93\uFF08RAG+\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u7528\u4F8B\u751F\u6210\u4E0E\u8986\u76D6\u51C6\u5219\uFF08L1\u2192L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u6D4B\u8BD5\u7528\u4F8B+\u9A8C\u8BC1\u7ED3\u8BBA\uFF08\u62BD\u5BA1\uFF09", l5: "Chunk\uFF1A\u9700\u6C42\u4E0E\u7528\u4F8B\u5207\u7247\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u8986\u76D6\u51C6\u5219\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761\u7528\u4F8B+\u6267\u884C\u7ED3\u679C" },
  { l2: "10.4 IT\u4EA7\u54C1\u6784\u5EFA\u548C\u7BA1\u7406", a3: "\u53D1\u5E03\u90E8\u7F72\u65B9\u6848\u751F\u6210\u4E0E\u5C31\u7EEA\u6838\u9A8C", train: "\u8BAD\u7EC31:1\uFF1A\u53D1\u5E03\u6848\u4F8B\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u53D1\u5E03\u5355/\u914D\u7F6E\u9879/\u56DE\u6EDA\u9884\u6848/\u68C0\u67E5\u6E05\u5355\uFF08\u8868+RAG\uFF09", model: "\u4E8B\u74061:1\uFF1A\u5C31\u7EEA\u6838\u9A8C\u89C4\u5219\u2014\u2014H2\uFF1A\u751F\u4EA7\u53D1\u5E03\u6267\u884C\u7559\u4EBA/\u53D7\u63A7\u95E8\u7981\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u90E8\u7F72\u65B9\u6848+\u5C31\u7EEA\u7ED3\u8BBA\uFF08\u5168\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u68C0\u67E5\u9879\u901A\u8FC7\u6001\uFF1BChunk\uFF1A\u9884\u6848\u5207\u7247\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u6838\u9A8C\u89C4\u5219\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6B21\u53D1\u5E03\u6838\u9A8C+\u95E8\u7981\u8BB0\u5F55" },
  { l2: "10.4 IT\u4EA7\u54C1\u6784\u5EFA\u548C\u7BA1\u7406", a3: "\u90E8\u7F72\u540E\u9A8C\u8BC1\u4E0E\u504F\u5DEE\u8BC6\u522B\uFF08\u542B\u4EA4\u4ED8\u9A8C\u6536\u6838\u5BF9\uFF09", train: "\u8BAD\u7EC31:1\uFF1A\u504F\u5DEE\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u53D1\u5E03\u540E\u76D1\u63A7/\u9A8C\u6536\u6807\u51C6/\u5DE5\u5355\uFF08\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u504F\u5DEE\u5224\u5B9A\u89C4\u5219\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u9A8C\u8BC1\u62A5\u544A+\u504F\u5DEE\u6E05\u5355\uFF08\u5168\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u53D1\u5E03\u540E\u6307\u6807\u504F\u5DEE\u503C\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u504F\u5DEE\u89C4\u5219\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6B21\u9A8C\u8BC1\u8BB0\u5F55" },
  { l2: "10.4 IT\u4EA7\u54C1\u6784\u5EFA\u548C\u7BA1\u7406", a3: "\u4EA7\u54C1\u63A8\u5E7F\u5185\u5BB9\u4E0E\u4F7F\u7528\u5F15\u5BFC\u6750\u6599\u751F\u6210", train: "\u8BAD\u7EC31:1\uFF1A\u4EA7\u54C1\u8BED\u6599", fact: "\u4E8B\u5B9EN:M\uFF1A\u4EA7\u54C1\u6587\u6863/FAQ/\u6848\u4F8B\uFF08RAG\uFF09", model: "\u4E8B\u74061:1\uFF1A\u5185\u5BB9\u6A21\u677F\u8BED\u4E49\uFF08L1\uFF09", infer: "\u63A8\u74061:1\uFF1A\u63A8\u5E7F\u6750\u6599\uFF08\u62BD\u5BA1\uFF09", l5: "Chunk\uFF1A\u6587\u6863\u5207\u7247\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u7BC7\u6750\u6599+\u91C7\u7528\u6001" },
  { l2: "10.4 IT\u4EA7\u54C1\u6784\u5EFA\u548C\u7BA1\u7406", a3: "\u4EA7\u54C1\u4F7F\u7528\u6210\u6548\u8BC4\u4F30\uFF08\u542B\u9879\u76EE\u7ED3\u9879/\u8BC4\u4F30\u590D\u76D8\uFF09", train: "\u8BAD\u7EC31:1\uFF1A\u6210\u6548\u8BC4\u4F30\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u4F7F\u7528\u57CB\u70B9/\u7EE9\u6548\u6307\u6807/\u7ED3\u9879\u62A5\u544A\uFF08\u8868+RAG\uFF09", model: "\u4E8B\u74061:1\uFF1A\u6210\u6548\u8BC4\u4F30\u51C6\u5219\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u6210\u6548\u8BC4\u4F30\u62A5\u544A\uFF08\u5168\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u91C7\u7528\u7387/\u6D3B\u8DC3\u5EA6\uFF1BChunk\uFF1A\u7ED3\u9879\u62A5\u544A\u5207\u7247\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u671F\u6210\u6548\u8BC4\u4F30" },
  { l2: "10.4 IT\u4EA7\u54C1\u6784\u5EFA\u548C\u7BA1\u7406", a3: "\u4EA7\u54C1\u6301\u7EED\u4F18\u5316\u4E0E\u8FED\u4EE3\u65B9\u6848\u751F\u6210", train: "\u8BAD\u7EC31:1\uFF1A\u8FED\u4EE3\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u7528\u6237\u53CD\u9988/\u7F3A\u9677/\u76D1\u63A7\u6570\u636E\uFF08\u8868+RAG\uFF09", model: "\u4E8B\u74061:1\uFF1A\u4F18\u5316\u4F18\u5148\u7EA7\u89C4\u5219\uFF08L1\uFF09", infer: "\u63A8\u74061:1\uFF1A\u8FED\u4EE3\u65B9\u6848\uFF08\u5168\u5BA1\uFF1B\u91C7\u7EB3\u7559\u4EBA\uFF09", l5: "\u5B57\u6BB5\uFF1A\u53CD\u9988\u70ED\u5EA6/\u7F3A\u9677\u7B49\u7EA7\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u4F18\u5148\u7EA7\u89C4\u5219\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u7248\u8FED\u4EE3\u65B9\u6848" },
  { l2: "10.5 \u6570\u636E\u7BA1\u7406", a3: "\u4E1A\u52A1/\u6307\u6807\u6570\u636E\u76EE\u5F55\u667A\u80FD\u7F16\u76EE\u3010\u76EE\u5F55\u81EA\u4E3E\u3011", train: "\u8BAD\u7EC31:1\uFF1A\u76EE\u5F55\u6761\u76EE\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u5E93\u8868\u5143\u6570\u636E/BI\u6307\u6807/SQL\u811A\u672C\u2014\u2014\u4E8B\u5B9E\u6E90\u5373\u76EE\u5F55\u81EA\u8EAB\uFF08\u81EA\u4E3E\uFF09", model: "\u4E8B\u74061:1\uFF1A\u7F16\u76EE\u5206\u7C7B\u4E0E\u6253\u6807\u672C\u4F53\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u76EE\u5F55\u6761\u76EE+\u6253\u6807\u5EFA\u8BAE\uFF08\u5168\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u8868/\u6307\u6807\u53E3\u5F84\u4E0E\u4E1A\u52A1\u672F\u8BED\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u5206\u7C7B\u6253\u6807\u89C4\u5219\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761\u76EE\u5F55\u767B\u8BB0+\u786E\u8BA4\u6001" },
  { l2: "10.5 \u6570\u636E\u7BA1\u7406", a3: "\u5143\u6570\u636E\u667A\u80FD\u751F\u6210\u4E0E\u8840\u7F18\u8865\u5168", train: "\u8BAD\u7EC31:1\uFF1A\u8840\u7F18\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1ADDL/ETL\u4F5C\u4E1A/SQL/\u8C03\u5EA6\u65E5\u5FD7\u2014\u2014\u89E3\u6790\u5BF9\u8C61\u5373\u5143\u6570\u636E\uFF08\u81EA\u4E3E\uFF09", model: "\u4E8B\u74061:1\uFF1A\u8840\u7F18\u63A8\u65AD\u89C4\u5219\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u5143\u6570\u636E+\u8840\u7F18\u8FB9\uFF08\u62BD\u5BA1+\u5BF9\u8D26\u6821\u9A8C\uFF09", l5: "\u5B57\u6BB5\uFF1A\u6280\u672F/\u4E1A\u52A1\u5143\u6570\u636E\u5C5E\u6027\uFF1BTriple\uFF1A\u8868-\u6D3E\u751F-\u8868\uFF08\u8840\u7F18\u8FB9\uFF09\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761\u8840\u7F18\u63A8\u65AD+\u6821\u9A8C\u6001" },
  { l2: "10.5 \u6570\u636E\u7BA1\u7406", a3: "\u6570\u636E\u6A21\u578B\u667A\u80FD\u8BBE\u8BA1\uFF08\u6982\u5FF5/\u903B\u8F91/\u7269\u7406\u4E00\u4F53\uFF09", train: "\u8BAD\u7EC31:1\uFF1A\u6A21\u578B\u8BBE\u8BA1\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u4E1A\u52A1\u9700\u6C42/\u5B58\u91CF\u6A21\u578B/\u5EFA\u6A21\u89C4\u8303\uFF08RAG+\u56FE\uFF09\u2014\u2014\u8BBE\u8BA1\u4EA7\u7269\u5373\u5143\u6570\u636E\uFF08\u81EA\u4E3E\uFF09", model: "\u4E8B\u74061:1\uFF1A\u5EFA\u6A21\u89C4\u5219\u4E0E\u8303\u5F0F\u7EA6\u675F\uFF08L2\uFF1B\u6A21\u578B\u8BC4\u5BA1\u95ED\u73AF\uFF09", infer: "\u63A8\u74061:1\uFF1A\u4E09\u7EA7\u6A21\u578B\u8349\u6848\uFF08\u5168\u5BA1\uFF09", l5: "Chunk\uFF1A\u9700\u6C42\u4E0E\u89C4\u8303\u5207\u7247\uFF1BTriple\uFF1A\u5B9E\u4F53-\u5173\u7CFB-\u5B9E\u4F53\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u7248\u6A21\u578B\u8349\u6848+\u8BC4\u5BA1\u6001" },
  { l2: "10.5 \u6570\u636E\u7BA1\u7406", a3: "\u5916\u90E8\u6570\u636E\u6E90\u53EF\u4FE1\u5EA6\u4E0E\u5B89\u5168\u8BC4\u4F30", train: "\u8BAD\u7EC31:1\uFF1A\u8BC4\u4F30\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u4F9B\u5E94\u5546\u8D44\u6599/\u6837\u672C\u6570\u636E/\u5408\u540C\u6761\u6B3E\uFF08RAG+\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u53EF\u4FE1\u5EA6\u4E0E\u5B89\u5168\u8BC4\u4F30\u89C4\u5219\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u8BC4\u4F30\u62A5\u544A\uFF08\u5168\u5BA1\uFF09", l5: "Chunk\uFF1A\u5408\u540C\u4E0E\u8D44\u6599\u5207\u7247\uFF1B\u5B57\u6BB5\uFF1A\u8BC4\u4F30\u7EF4\u5EA6\u5206\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6E90\u8BC4\u4F30\u8BB0\u5F55" },
  { l2: "10.5 \u6570\u636E\u7BA1\u7406", a3: "\u6570\u636E\u6807\u51C6\u4E0E\u6CBB\u7406\u89C4\u8303\u667A\u80FD\u751F\u6210\uFF08\u8F85\u52A9\uFF09", train: "\u8BAD\u7EC31:1\uFF1A\u6807\u51C6\u8BED\u6599", fact: "\u4E8B\u5B9EN:M\uFF1A\u884C\u4E1A\u6807\u51C6/\u5185\u90E8\u5B9E\u8DF5/\u5B58\u91CF\u6807\u51C6\uFF08RAG\uFF09", model: "\u4E8B\u74061:1\uFF1A\u6807\u51C6\u7ED3\u6784\u6A21\u677F\u8BED\u4E49\uFF08L1\uFF1B\u5BA1\u5B9A\u7559\u4EBA\uFF09", infer: "\u63A8\u74061:1\uFF1A\u6807\u51C6\u8349\u6848\uFF08\u5168\u5BA1\uFF09", l5: "Chunk\uFF1A\u6807\u51C6\u6587\u6863\u5207\u7247\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u6807\u51C6\u7ED3\u6784\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u7248\u6807\u51C6\u8349\u6848+\u5BA1\u5B9A\u6001" },
  { l2: "10.5 \u6570\u636E\u7BA1\u7406", a3: "\u6570\u636E\u8D28\u91CF\u68C0\u6838\u4E0E\u95EE\u9898\u8BCA\u65AD", train: "\u8BAD\u7EC31:1\uFF1A\u8D28\u91CF\u95EE\u9898\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u8D28\u91CF\u89C4\u5219\u5E93/\u68C0\u6838\u7ED3\u679C/\u95EE\u9898\u5DE5\u5355\uFF08\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u8D28\u91CF\u89C4\u5219\u4E0E\u6839\u56E0\u5F52\u56E0\u8BED\u4E49\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u68C0\u6838\u62A5\u544A+\u6839\u56E0\uFF08\u62BD\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u89C4\u5219\u901A\u8FC7\u7387/\u52A3\u5316\u5EA6\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u8D28\u91CF\u89C4\u5219\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6B21\u68C0\u6838+\u6839\u56E0\u8BB0\u5F55" },
  { l2: "10.5 \u6570\u636E\u7BA1\u7406", a3: "\u6570\u636E\u5206\u7C7B\u5206\u7EA7\u4E0E\u654F\u611F\u6253\u6807", train: "\u8BAD\u7EC31:1\uFF1A\u654F\u611F\u5B57\u6BB5\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u8868\u5B57\u6BB5\u91C7\u6837/\u654F\u611F\u7279\u5F81\u5E93/\u5206\u7EA7\u6807\u51C6\uFF08\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u5206\u7EA7\u5224\u5B9A\u672C\u4F53\u2014\u2014H2\u5F31\uFF1A\u5BC6\u7EA7\u8BED\u4E49\u53EF\u6821\u9A8C\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u5206\u7EA7\u6253\u6807\uFF08\u62BD\u5BA1+\u62BD\u68C0\uFF09", l5: "\u5B57\u6BB5\uFF1A\u5B57\u6BB5\u5BC6\u7EA7/\u654F\u611F\u7C7B\u578B\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u5206\u7EA7\u5224\u5B9A\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u5B57\u6BB5\u6253\u6807+\u590D\u6838\u6001" },
  { l2: "10.5 \u6570\u636E\u7BA1\u7406", a3: "\u6570\u636E\u8BBF\u95EE\u8BF7\u6C42\u667A\u80FD\u5BA1\u67E5\uFF08\u542B\u63A5\u53E3\u8BA2\u9605\u5BA1\u6279\uFF09", train: "\u8BAD\u7EC31:1\uFF1A\u5BA1\u6279\u6848\u4F8B\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u7533\u8BF7\u5355/\u6743\u9650\u77E9\u9635/\u6570\u636E\u5206\u7EA7/\u5BA1\u6279\u8BB0\u5F55\uFF08\u8868+\u56FE\uFF09", model: "\u4E8B\u74061:1\uFF1A\u6388\u6743\u5BA1\u67E5\u672C\u4F53\u2014\u2014H2\uFF1A\u6388\u6743\u8BED\u4E49\u673A\u5668\u53EF\u6821\u9A8C\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u5BA1\u67E5\u610F\u89C1\uFF08\u9AD8\u5371\u5F3A\u5236\u4EBA\u5BA1\uFF09", l5: "Triple\uFF1A\u7533\u8BF7-\u76EE\u6807\u8D44\u4EA7-\u5BC6\u7EA7\u7EA6\u675F\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u6388\u6743\u89C4\u5219\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761\u5BA1\u67E5\u610F\u89C1+\u4EBA\u5BA1\u94FE" },
  { l2: "10.5 \u6570\u636E\u7BA1\u7406", a3: "\u6570\u636E\u8BBF\u95EE\u4E0E\u4F7F\u7528\u5BA1\u8BA1\u5F02\u5E38\u68C0\u6D4B", train: "\u8BAD\u7EC31:1\uFF1A\u5F02\u5E38\u884C\u4E3A\u8BAD\u7EC3\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u8BBF\u95EE\u65E5\u5FD7/\u8BA2\u9605\u8C03\u7528\u65E5\u5FD7/\u884C\u4E3A\u57FA\u7EBF\uFF08\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u5F02\u5E38\u884C\u4E3A\u6A21\u5F0F\u89C4\u5219\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u5F02\u5E38\u6E05\u5355\uFF08\u62BD\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u8C03\u7528\u91CF/\u8D8A\u6743\u6807\u5FD7\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u5F02\u5E38\u6A21\u5F0F\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761\u5F02\u5E38\u544A\u8B66" },
  { l2: "10.5 \u6570\u636E\u7BA1\u7406", a3: "\u6570\u636E\u8D44\u4EA7\u8FD0\u8425\u5206\u6790\u4E0EOwner\u63A8\u8350\uFF08\u8F85\u52A9\uFF09", train: "\u8BAD\u7EC31:1\uFF1AOwner\u5339\u914D\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u4F7F\u7528\u7EDF\u8BA1/\u70ED\u5EA6/\u6210\u672C/\u7EC4\u7EC7\u67B6\u6784\uFF08\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u8FD0\u8425\u5065\u5EB7\u5EA6\u89C4\u5219\uFF08L2\uFF1B\u8D23\u4EFB\u786E\u8BA4\u7559\u4EBA\uFF09", infer: "\u63A8\u74061:1\uFF1A\u8FD0\u8425\u62A5\u544A+Owner\u5EFA\u8BAE\uFF08\u5168\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u70ED\u5EA6/\u6210\u672C/\u5065\u5EB7\u5EA6\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u5065\u5EB7\u5EA6\u89C4\u5219\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761Owner\u63A8\u8350+\u786E\u8BA4\u6001" },
  { l2: "10.5 \u6570\u636E\u7BA1\u7406", a3: "\u6570\u636E\u8D44\u4EA7\u4EF7\u503C\u8BC4\u4F30", train: "\u8BAD\u7EC31:1\uFF1A\u4EF7\u503C\u8BC4\u4F30\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u4F7F\u7528/\u6210\u672C/\u8D28\u91CF/\u5171\u4EAB\u6570\u636E\uFF08\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u4EF7\u503C\u8BC4\u4F30\u6A21\u578B\u8BED\u4E49\uFF08L1\uFF1B\u53E3\u5F84\u6CBB\u7406\u59D4\u5458\u4F1A\u5B9A\uFF09", infer: "\u63A8\u74061:1\uFF1A\u4EF7\u503C\u8BC4\u5206\u5361\uFF08\u5168\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u4EF7\u503C\u5206/\u7EF4\u5EA6\u5206\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u8BC4\u4F30\u53E3\u5F84\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u8D44\u4EA7\u8BC4\u4F30\u8BB0\u5F55" },
  { l2: "10.5 \u6570\u636E\u7BA1\u7406", a3: "\u975E\u7ED3\u6784\u5316\u6570\u636E\u667A\u80FD\u89E3\u6790\u4E0E\u7ED3\u6784\u5316\u5165\u5E93", train: "\u8BAD\u7EC31:1\uFF1A\u89E3\u6790\u62BD\u53D6\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u978B\u670D\u4E1A\u52A1\u6587\u6863/\u56FE\u7247/\u97F3\u89C6\u9891\u8BED\u6599\uFF08RAG\u591A\u6A21\u6001\uFF09", model: "\u4E8B\u74061:1\uFF1A\u62BD\u53D6\u6A21\u5F0F\u4E0E\u6620\u5C04\u89C4\u5219\uFF08L1\u2192L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u7ED3\u6784\u5316\u8BB0\u5F55+\u5165\u5E93\u5EFA\u8BAE\uFF08\u62BD\u5BA1\uFF09", l5: "Chunk\uFF1A\u6587\u6863\u5207\u7247\uFF1B\u5B57\u6BB5\uFF1A\u62BD\u53D6\u5B57\u6BB5\u503C\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6587\u6863\u89E3\u6790\u8BB0\u5F55+\u5165\u5E93\u6001" },
  { l2: "10.5 \u6570\u636E\u7BA1\u7406", a3: "\u6570\u636E\u4EFB\u52A1\u8C03\u5EA6\u4F18\u5316\u4E0E\u4F5C\u4E1A\u5931\u8D25\u9884\u8B66", train: "\u8BAD\u7EC31:1\uFF1A\u5931\u8D25\u9884\u8B66\u8BAD\u7EC3\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u8C03\u5EA6\u65E5\u5FD7/\u4F9D\u8D56DAG/\u57FA\u7EBF\u65F6\u957F\uFF08\u8868+\u56FE\uFF09", model: "\u4E8B\u74061:1\uFF1A\u8C03\u5EA6\u4F9D\u8D56\u4E0E\u5931\u8D25\u6A21\u5F0F\u89C4\u5219\u2014\u2014H2\u5F31\uFF1A\u751F\u4EA7\u7A97\u53E3\u53D8\u66F4\u987B\u8FD0\u7EF4\u5BA1\u6279\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u4F18\u5316\u65B9\u6848+\u5931\u8D25\u9884\u8B66\uFF08\u62BD\u5BA1\uFF09", l5: "Triple\uFF1A\u4F5C\u4E1A-\u4F9D\u8D56-\u4E0A\u6E38\uFF1B\u5B57\u6BB5\uFF1A\u65F6\u957F\u504F\u5DEE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761\u9884\u8B66\u8BB0\u5F55" },
  { l2: "10.5 \u6570\u636E\u7BA1\u7406", a3: "\u670D\u52A1\u63A5\u53E3\u8BBE\u8BA1\u4E0E\u96C6\u6210\u9700\u6C42\u5206\u6790", train: "\u8BAD\u7EC31:1\uFF1A\u63A5\u53E3\u8BBE\u8BA1\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u63A5\u53E3\u9700\u6C42/\u73B0\u6709API/\u8C03\u7528\u65E5\u5FD7\uFF08\u8868+RAG\uFF09", model: "\u4E8B\u74061:1\uFF1A\u63A5\u53E3\u8BBE\u8BA1\u89C4\u8303\u8BED\u4E49\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u63A5\u53E3\u8BBE\u8BA1\u65B9\u6848\uFF08\u5168\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u63A5\u53E3\u53C2\u6570/\u9650\u6D41\u503C\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u8BBE\u8BA1\u89C4\u8303\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u7248\u63A5\u53E3\u8BBE\u8BA1" },
  { l2: "10.6 \u670D\u52A1\u652F\u6301", a3: "\u670D\u52A1\u8BF7\u6C42\u667A\u80FD\u5206\u6D41\u8DEF\u7531", train: "\u8BAD\u7EC31:1\uFF1A\u5DE5\u5355\u5206\u7C7B\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u5DE5\u5355\u6587\u672C/\u5386\u53F2\u8DEF\u7531\u8BB0\u5F55/\u670D\u52A1\u76EE\u5F55\uFF08RAG+\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u5206\u6D41\u8DEF\u7531\u89C4\u5219\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u8DEF\u7531\u51B3\u7B56\uFF08\u62BD\u5BA1\uFF1BH1\u5F31\uFF1A\u81EA\u52A8\u5173\u5355\u7981\u6B62\u3001\u654F\u611F\u5DE5\u5355\u4EBA\u5BA1\uFF09", l5: "Chunk\uFF1A\u5DE5\u5355\u63CF\u8FF0\u5207\u7247\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u8DEF\u7531\u89C4\u5219\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u5DE5\u5355\u8DEF\u7531\u8BB0\u5F55+\u5173\u5355\u4FDD\u62A4\u6807\u5FD7" },
  { l2: "10.6 \u670D\u52A1\u652F\u6301", a3: "\u8BF7\u6C42\u5347\u7EA7\u65F6\u673A\u4E0E\u5C42\u7EA7\u5224\u5B9A", train: "\u8BAD\u7EC31:1\uFF1A\u5347\u7EA7\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1ASLA\u65F6\u949F/\u5347\u7EA7\u77E9\u9635/\u5386\u53F2\u5347\u7EA7\u8BB0\u5F55\uFF08\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u5347\u7EA7\u65F6\u673A\u89C4\u5219\uFF08L1\uFF1B\u8DE8\u7EA7\u5347\u9AD8\u7BA1\u987B\u4EBA\u786E\u8BA4\uFF09", infer: "\u63A8\u74061:1\uFF1A\u5347\u7EA7\u5EFA\u8BAE\uFF08\u5168\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1ASLA\u5269\u4F59/\u5F71\u54CD\u9762\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u5347\u7EA7\u9608\u503C\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761\u5347\u7EA7\u5224\u5B9A" },
  { l2: "10.6 \u670D\u52A1\u652F\u6301", a3: "\u652F\u6301\u8BF7\u6C42\u91CF\u9884\u6D4B", train: "\u8BAD\u7EC31:1\uFF1A\u65F6\u5E8F\u9884\u6D4B\u8BAD\u7EC3\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u8BF7\u6C42\u91CF\u65F6\u5E8F/\u4E1A\u52A1\u65E5\u5386/\u53D8\u66F4\u8BA1\u5212\uFF08\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u9700\u6C42\u56E0\u5B50\u6A21\u578B\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u91CF\u4E0E\u9AD8\u5CF0\u9884\u6D4B\uFF08\u62BD\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u8BF7\u6C42\u91CF/\u961F\u5217\u65F6\u957F\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u56E0\u5B50\u89C4\u5219\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6B21\u9884\u6D4B\u8BB0\u5F55" },
  { l2: "10.6 \u670D\u52A1\u652F\u6301", a3: "\u4E8B\u4EF6\u5206\u7EA7\u4E0E\u4F18\u5148\u7EA7\u6392\u5E8F\uFF08\u542B\u4E0A\u7EBF\u95EE\u9898\u5206\u7C7B\uFF09", train: "\u8BAD\u7EC31:1\uFF1A\u4E8B\u4EF6\u5206\u7EA7\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u4E8B\u4EF6\u5355/CMDB\u5F71\u54CD\u9762/SLA\uFF08\u8868+\u56FE\uFF09", model: "\u4E8B\u74061:1\uFF1A\u4E8B\u4EF6\u5206\u7EA7\u672C\u4F53\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u5206\u7EA7+\u6392\u5E8F\uFF08P1/\u91CD\u5927\u4E8B\u4EF6\u4EBA\u5DE5\u53CC\u786E\u8BA4\uFF09", l5: "Triple\uFF1A\u4E8B\u4EF6-\u5F71\u54CD-\u670D\u52A1\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u5206\u7EA7\u89C4\u5219\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u4E8B\u4EF6\u5206\u7EA7+\u53CC\u786E\u8BA4\u94FE" },
  { l2: "10.6 \u670D\u52A1\u652F\u6301", a3: "\u95EE\u9898/\u6545\u969C\u6839\u56E0\u5206\u6790\u4E0E\u65B9\u6848\u63A8\u8350\uFF08\u94C1\u4E09\u89D2\u6838\u5FC3\uFF09", train: "\u8BAD\u7EC31:1\uFF1A\u5386\u53F2\u6839\u56E0\u6848\u4F8B\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u4E8B\u4EF6/\u95EE\u9898\u5355+\u544A\u8B66+\u53D8\u66F4\u8BB0\u5F55\uFF08RAG\uFF09+CMDB\u4F9D\u8D56\uFF08GraphRAG\uFF09+\u77E5\u8BC6\u5E93\u9884\u6848", model: "\u4E8B\u74061:1\uFF1A\u6839\u56E0\u6A21\u5F0F\u4E0E\u65B9\u6848\u5339\u914D\u672C\u4F53\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u6839\u56E0+\u65B9\u6848\u5EFA\u8BAE\uFF08\u5168\u5BA1\uFF1B\u6D89\u5220\u9664/\u6743\u9650/\u751F\u4EA7\u4EC5\u5EFA\u8BAE\u4E0D\u6267\u884C\uFF09", l5: "Chunk\uFF1A\u9884\u6848\u77E5\u8BC6\u5207\u7247\uFF1BTriple\uFF1A\u6545\u969C-\u6839\u56E0-\u53D8\u66F4\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u6839\u56E0\u5339\u914D\u89C4\u5219\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6B21\u6839\u56E0\u5206\u6790+\u6267\u884C\u8FB9\u754C\u6807\u8BB0" },
  { l2: "10.6 \u670D\u52A1\u652F\u6301", a3: "\u53D8\u66F4\u5F71\u54CD\u5206\u6790\u4E0E\u98CE\u9669\u5408\u89C4\u8BC4\u4F30", train: "\u8BAD\u7EC31:1\uFF1A\u53D8\u66F4\u6848\u4F8B\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u53D8\u66F4\u5355/CMDB\u4F9D\u8D56\u56FE\u8C31/\u6D4B\u8BD5\u7ED3\u679C/\u5408\u89C4\u8981\u6C42\uFF08GraphRAG+\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u53D8\u66F4\u5F71\u54CD\u4E0E\u98CE\u9669\u8BC4\u4F30\u672C\u4F53\u2014\u2014H2\uFF1A\u53D8\u66F4\u6267\u884C\u7559\u4EBA/\u53D7\u63A7\u95E8\u7981\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u5F71\u54CD\u8BC4\u4F30+\u98CE\u9669\u7ED3\u8BBA\uFF08\u5168\u5BA1\uFF09", l5: "Triple\uFF1A\u53D8\u66F4-\u6CE2\u53CA-\u914D\u7F6E\u9879\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u5F71\u54CD\u8BC4\u4F30\u89C4\u5219\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u53D8\u66F4\u8BC4\u4F30+\u95E8\u7981\u8BB0\u5F55" },
  { l2: "10.6 \u670D\u52A1\u652F\u6301", a3: "\u53D8\u66F4\u5BA1\u6279\u51B3\u7B56\u8F85\u52A9", train: "\u8BAD\u7EC31:1\uFF1A\u5BA1\u6279\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u53D8\u66F4\u5355/\u5BA1\u6279\u94FE/\u5386\u53F2\u5BA1\u6279\u8BB0\u5F55\uFF08\u8868+RAG\uFF09", model: "\u4E8B\u74061:1\uFF1A\u5BA1\u6279\u524D\u7F6E\u6761\u4EF6\u6838\u9A8C\u89C4\u5219\u2014\u2014H1\uFF1A\u7B7E\u5B57\u6743\u4E0D\u53EFAI\u66FF\u4EE3\uFF0C\u4E0A\u9650=\u6458\u8981+\u524D\u7F6E\u6838\u9A8C\uFF08L2 \u672C\u4F53\uFF1A\u5BA1\u6279\u6743\u9650/\u524D\u7F6E\u6761\u4EF6\u8BED\u4E49\u673A\u5668\u53EF\u6821\u9A8C\uFF09", infer: "\u63A8\u74061:1\uFF1A\u5BA1\u6279\u6458\u8981+\u6838\u9A8C\u7ED3\u679C\uFF08\u5168\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u5BA1\u6279\u6761\u4EF6\u901A\u8FC7\u6001\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u524D\u7F6E\u6761\u4EF6\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761\u5BA1\u6279\u8F85\u52A9\u8BB0\u5F55\uFF08\u65E0\u7B7E\u5B57\u6743\u6807\u8BB0\uFF09" },
  { l2: "10.6 \u670D\u52A1\u652F\u6301", a3: "\u914D\u7F6E\u9879\u4F9D\u8D56\u5206\u6790\u4E0E\u6F02\u79FB\u68C0\u6D4B\uFF08\u542BCMDB\u5143\u6570\u636E\uFF09", train: "\u8BAD\u7EC31:1\uFF1A\u6F02\u79FB\u6837\u672C\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1ACMDB/\u81EA\u52A8\u53D1\u73B0\u6570\u636E/\u90E8\u7F72\u8BB0\u5F55\uFF08GraphRAG\uFF09", model: "\u4E8B\u74061:1\uFF1A\u914D\u7F6E\u57FA\u7EBF\u4E0E\u6F02\u79FB\u5224\u5B9A\u89C4\u5219\uFF08L2\uFF1B\u81EA\u52A8\u5199CMDB\u987B\u5BF9\u8D26\u6821\u9A8C\uFF09", infer: "\u63A8\u74061:1\uFF1A\u6F02\u79FB\u62A5\u544A\uFF08\u62BD\u5BA1+\u5BF9\u8D26\uFF09", l5: "Triple\uFF1ACI-\u8FD0\u884C\u4E8E-CI\uFF1B\u5B57\u6BB5\uFF1A\u57FA\u7EBF\u504F\u5DEE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761\u6F02\u79FB\u8BB0\u5F55+\u5BF9\u8D26\u6001" },
  { l2: "10.7 \u8FD0\u7EF4\u7BA1\u7406", a3: "\u5168\u57DF\u76D1\u63A7\u544A\u8B66\u5F02\u5E38\u68C0\u6D4B\u4E0E\u5DE1\u68C0\u5206\u6790\uFF088\u7C7B\u76D1\u63A7+4\u7C7B\u5DE1\u68C0\u540C\u578B\u5408\u5E76\uFF09", train: "\u8BAD\u7EC31:1\uFF1A\u5F02\u5E38\u68C0\u6D4B\u8BAD\u7EC3\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A8\u7C7B\u76D1\u63A7\u6307\u6807\u65F6\u5E8F+4\u7C7B\u5DE1\u68C0\u8BB0\u5F55\uFF08\u8868+\u65E5\u5FD7\uFF09", model: "\u4E8B\u74061:1\uFF1A\u544A\u8B66\u9608\u503C\u4E0E\u5F02\u5E38\u6A21\u5F0F\u89C4\u5219\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u5F02\u5E38\u544A\u8B66+\u5DE1\u68C0\u7ED3\u8BBA\uFF08\u62BD\u5BA1\uFF1B\u81EA\u52A8\u6269\u5BB9\u9650\u7B56\u7565\u8FB9\u754C\uFF09", l5: "\u5B57\u6BB5\uFF1A\u6307\u6807\u503C/\u9608\u503C\u8D8A\u9650\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u5F02\u5E38\u6A21\u5F0F\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761\u544A\u8B66+\u5904\u7F6E\u8FB9\u754C" },
  { l2: "10.7 \u8FD0\u7EF4\u7BA1\u7406", a3: "\u5B89\u5168\u76D1\u63A7\u4E0E\u8FDD\u89C4\u68C0\u6D4B", train: "\u8BAD\u7EC31:1\uFF1A\u8FDD\u89C4\u6A21\u5F0F\u6807\u6CE8\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u5B89\u5168\u8BBE\u5907\u65E5\u5FD7/\u8FDD\u89C4\u8BB0\u5F55\uFF08\u8868+RAG\uFF09", model: "\u4E8B\u74061:1\uFF1A\u8FDD\u89C4\u5224\u5B9A\u89C4\u5219\u2014\u2014H2\u5F31\uFF1A\u65AD\u7F51/\u5C01\u7981\u5904\u7F6E\u987B\u4EBA\u5DE5\u6388\u6743\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u8FDD\u89C4\u544A\u8B66\uFF08\u5168\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u8FDD\u89C4\u7C7B\u578B/\u7EA7\u522B\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u8FDD\u89C4\u5224\u5B9A\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761\u8FDD\u89C4\u544A\u8B66+\u6388\u6743\u6001" },
  { l2: "10.7 \u8FD0\u7EF4\u7BA1\u7406", a3: "\u5E94\u7528\u8FDE\u7EED\u6027\u8BC4\u4F30\u4E0E\u6062\u590D\u4F18\u5148\u7EA7\u5224\u5B9A", train: "\u8BAD\u7EC31:1\uFF1ABIA\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1ABIA\u6570\u636E/CMDB\u4F9D\u8D56/\u6F14\u7EC3\u8BB0\u5F55\uFF08\u8868+\u56FE\uFF09", model: "\u4E8B\u74061:1\uFF1A\u8FDE\u7EED\u6027\u7B49\u7EA7\u4E0E\u6062\u590D\u4F18\u5148\u7EA7\u89C4\u5219\u2014\u2014H1\u5F31\uFF1A\u6545\u969C\u5207\u6362\u987B\u672C\u4F53\u7EA6\u675F+\u4EBA\u5DE5\u786E\u8BA4\uFF08L1\u2192L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u6062\u590D\u4F18\u5148\u7EA7\u5E8F\u5217\uFF08\u5168\u5BA1\uFF09", l5: "Triple\uFF1A\u5E94\u7528-\u4F9D\u8D56-\u6062\u590D\u987A\u5E8F\uFF1B\u5355\u6761\u8BED\u4E49\uFF1ARTO/RPO\u5206\u7EA7\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u5E94\u7528\u8FDE\u7EED\u6027\u8BC4\u4F30" },
  { l2: "10.7 \u8FD0\u7EF4\u7BA1\u7406", a3: "\u8FD0\u7EF4/\u5B89\u5168\u9884\u6848\u751F\u6210\u4E0E\u6545\u969C\u5339\u914D\u63A8\u8350", train: "\u8BAD\u7EC31:1\uFF1A\u9884\u6848\u8BED\u6599", fact: "\u4E8B\u5B9EN:M\uFF1A4\u7C7B\u9884\u6848\u5E93/\u5386\u53F2\u6545\u969C/Runbook\uFF08RAG\uFF09", model: "\u4E8B\u74061:1\uFF1A\u9884\u6848\u7ED3\u6784\u4E0E\u5339\u914D\u89C4\u5219\u2014\u2014H2\uFF1A\u9884\u6848/\u56DE\u6EDA\u6267\u884C\u987B\u4EBA\u5DE5\u786E\u8BA4\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u9884\u6848+\u5339\u914D\u63A8\u8350\uFF08\u5168\u5BA1\uFF09", l5: "Chunk\uFF1A\u9884\u6848\u6B65\u9AA4\u5207\u7247\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u5339\u914D\u89C4\u5219\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6B21\u9884\u6848\u63A8\u8350+\u786E\u8BA4\u6001" },
  { l2: "10.7 \u8FD0\u7EF4\u7BA1\u7406", a3: "\u6545\u969C\u89E3\u9664\u4E0E\u56DE\u6EDA\u89E6\u53D1\u5224\u5B9A", train: "\u8BAD\u7EC31:1\uFF1A\u6545\u969C\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u6545\u969C\u5904\u7406\u8BB0\u5F55/\u76D1\u63A7\u6062\u590D\u4FE1\u53F7/\u53D8\u66F4\u5355\uFF08\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u56DE\u6EDA\u89E6\u53D1\u6761\u4EF6\u89C4\u5219\u2014\u2014H2\uFF1A\u56DE\u6EDA\u6267\u884C\u4EBA\u5DE5\u786E\u8BA4/\u53D7\u63A7\u95E8\u7981\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u89E6\u53D1\u5224\u5B9A\uFF08\u5168\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u6062\u590D\u6307\u6807/\u56DE\u6EDA\u6807\u5FD7\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u89E6\u53D1\u6761\u4EF6\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6B21\u5224\u5B9A+\u95E8\u7981\u8BB0\u5F55" },
  { l2: "10.7 \u8FD0\u7EF4\u7BA1\u7406", a3: "\u5BB9\u91CF\u4E0E\u6027\u80FD\u5206\u6790\u9884\u6D4B\u4E0E\u6CBB\u7406\uFF08\u542B\u8D1F\u8F7D\u5E73\u8861\uFF09", train: "\u8BAD\u7EC31:1\uFF1A\u5BB9\u91CF\u9884\u6D4B\u8BAD\u7EC3\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u5BB9\u91CF\u6307\u6807\u65F6\u5E8F/\u8D1F\u8F7D\u5747\u8861\u914D\u7F6E/\u74F6\u9888\u8BB0\u5F55\uFF08\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u5BB9\u91CF\u9884\u6D4B\u4E0E\u6CBB\u7406\u89C4\u5219\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u9884\u6D4B+\u6CBB\u7406\u5EFA\u8BAE\uFF08\u62BD\u5BA1\uFF1B\u8DE8\u96C6\u7FA4\u8FC1\u79FB\u4EBA\u786E\u8BA4\u3001\u6269\u5BB9\u91C7\u8D2D\u7559\u4EBA\uFF09", l5: "\u5B57\u6BB5\uFF1A\u5229\u7528\u7387/\u9884\u6D4B\u5CF0\u503C\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u5BB9\u91CF\u89C4\u5219\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u671F\u5BB9\u91CF\u9884\u6D4B" },
  { l2: "10.7 \u8FD0\u7EF4\u7BA1\u7406", a3: "\u7EC4\u4EF6\u5065\u5EB7\u8BC4\u4F30\u4E0E\u7EF4\u62A4\u65F6\u673A\u9884\u6D4B", train: "\u8BAD\u7EC31:1\uFF1A\u5065\u5EB7\u8BC4\u5206\u8BAD\u7EC3\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u7EC4\u4EF6\u9065\u6D4B/\u7EF4\u62A4\u8BB0\u5F55/\u6545\u969C\u5386\u53F2\uFF08\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u5065\u5EB7\u8BC4\u5206\u4E0E\u7EF4\u62A4\u65F6\u673A\u89C4\u5219\uFF08L2\uFF1B\u7EF4\u62A4\u7A97\u53E3\u7ED3\u5408\u53D8\u66F4\u5BA1\u6279\uFF09", infer: "\u63A8\u74061:1\uFF1A\u5065\u5EB7\u5206+\u7EF4\u62A4\u5EFA\u8BAE\uFF08\u62BD\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u5065\u5EB7\u5206/\u52A3\u5316\u8D8B\u52BF\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u5065\u5EB7\u89C4\u5219\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u7EC4\u4EF6\u8BC4\u4F30\u8BB0\u5F55" },
  { l2: "10.7 \u8FD0\u7EF4\u7BA1\u7406", a3: "\u7EC4\u4EF6\u9009\u578B\u4E0E\u590D\u7528\u63A8\u8350\uFF08\u542B\u7EC4\u5408\u4EF7\u503C\u8BC4\u4F30\uFF09", train: "\u8BAD\u7EC31:1\uFF1A\u9009\u578B\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u7EC4\u4EF6\u5E93/\u9009\u578B\u8BC4\u4F30/\u4F7F\u7528\u8BB0\u5F55\uFF08\u8868+RAG\uFF09", model: "\u4E8B\u74061:1\uFF1A\u9009\u578B\u8BC4\u5206\u4E0E\u590D\u7528\u5224\u5B9A\u89C4\u5219\uFF08L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u9009\u578B/\u590D\u7528\u5EFA\u8BAE\uFF08\u5168\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u7EC4\u4EF6\u8BC4\u5206/\u590D\u7528\u5EA6\uFF1BChunk\uFF1A\u7EC4\u4EF6\u8D44\u6599\u5207\u7247\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6B21\u9009\u578B\u63A8\u8350" },
  { l2: "10.7 \u8FD0\u7EF4\u7BA1\u7406", a3: "\u7EC4\u4EF6\u9000\u5F79\u8BC4\u4F30\u4E0E\u4E0B\u7EBF\u65B9\u6848", train: "\u8BAD\u7EC31:1\uFF1A\u9000\u5F79\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u4F7F\u7528\u7387/\u4F9D\u8D56\u56FE\u8C31/\u66FF\u4EE3\u65B9\u6848\uFF08\u8868+\u56FE\uFF09", model: "\u4E8B\u74061:1\uFF1A\u9000\u5F79\u5224\u5B9A\u89C4\u5219\uFF08L1\uFF1B\u9000\u5F79\u6279\u51C6\u7559\u4EBA\uFF09", infer: "\u63A8\u74061:1\uFF1A\u9000\u5F79\u65B9\u6848\uFF08\u5168\u5BA1\uFF09", l5: "Triple\uFF1A\u7EC4\u4EF6-\u88AB\u4F9D\u8D56-\u5E94\u7528\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u7EC4\u4EF6\u9000\u5F79\u8BC4\u4F30" },
  { l2: "10.7 \u8FD0\u7EF4\u7BA1\u7406", a3: "\u503C\u73ED\u6392\u73ED\u4E0E\u8D44\u6E90\u8C03\u5EA6\u4F18\u5316", train: "\u8BAD\u7EC31:1\uFF1A\u8D1F\u8377\u9884\u6D4B\u8BAD\u7EC3\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u503C\u73ED\u8868/\u5DE5\u5355\u8D1F\u8377/\u6280\u80FD\u77E9\u9635/\u5047\u671F\uFF08\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u6392\u73ED\u7EA6\u675F\u89C4\u5219\uFF08L1\uFF1B\u4EBA\u5458\u8C03\u6574\u7981\u6B62\u81EA\u52A8\u6267\u884C\uFF09", infer: "\u63A8\u74061:1\uFF1A\u6392\u73ED\u65B9\u6848\uFF08\u5168\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u73ED\u6B21/\u6280\u80FD\u8986\u76D6\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u6392\u73ED\u7EA6\u675F\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u7248\u6392\u73ED+\u786E\u8BA4\u6001" },
  { l2: "10.7 \u8FD0\u7EF4\u7BA1\u7406", a3: "\u8BC1\u4E66\u4E0E\u57DF\u540D\u5408\u89C4\u68C0\u6D4B", train: "\u8BAD\u7EC31:1\uFF1A\u914D\u7F6E\u504F\u5DEE\u6837\u672C\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u8BC1\u4E66\u53F0\u8D26/\u57DF\u540D\u89E3\u6790\u8BB0\u5F55/\u626B\u63CF\u7ED3\u679C\uFF08\u8868\uFF09", model: "\u4E8B\u74061:1\uFF1A\u5230\u671F\u9884\u6D4B\u4E0E\u914D\u7F6E\u5408\u89C4\u89C4\u5219\uFF08L1\u2192L2\uFF09", infer: "\u63A8\u74061:1\uFF1A\u5230\u671F\u9884\u8B66+\u8FDD\u89C4\u6E05\u5355\uFF08\u62BD\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u8BC1\u4E66\u5230\u671F\u65E5/\u89E3\u6790\u72B6\u6001\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u5408\u89C4\u89C4\u5219\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761\u8BC1\u4E66/\u57DF\u540D\u68C0\u67E5" },
  { l2: "10.8 IT\u8D44\u6E90\u7BA1\u7406", a3: "\u4E91\u8D44\u6E90\u4F18\u5316\u4E0E\u6210\u672C\u5206\u6790\uFF08\u516C\u6709\u4E91/\u79C1\u6709\u4E91/\u5BB9\u5668\u4E91 FinOps\uFF09", train: "\u8BAD\u7EC31:1\uFF1A\u5229\u7528\u7387\u6A21\u5F0F\u8BAD\u7EC3\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u4E91\u8D26\u5355/\u5229\u7528\u7387\u9065\u6D4B/\u8D44\u6E90\u6807\u7B7E\uFF08\u8868+GraphRAG\u8D44\u6E90\u62D3\u6251\uFF09", model: "\u4E8B\u74061:1\uFF1A\u6210\u672C\u5F52\u56E0\u4E0E\u4F18\u5316\u89C4\u5219\uFF08L2\uFF1B\u7F29\u5BB9/\u9000\u8BA2\u64CD\u4F5C\u7559\u4EBA\uFF09", infer: "\u63A8\u74061:1\uFF1A\u6210\u672C\u5206\u6790+\u4F18\u5316\u5EFA\u8BAE\uFF08\u5168\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u5355\u4EF7/\u5229\u7528\u7387/\u95F2\u7F6E\u6807\u5FD7\uFF1BTriple\uFF1A\u8D44\u6E90-\u5F52\u5C5E-\u4E1A\u52A1\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u8D44\u6E90\u4F18\u5316\u5EFA\u8BAE" },
  { l2: "10.8 IT\u8D44\u6E90\u7BA1\u7406", a3: "\u673A\u623F\u73AF\u5883\u5B89\u5168\u5F02\u5E38\u68C0\u6D4B", train: "\u8BAD\u7EC31:1\uFF1A\u5F02\u5E38\u68C0\u6D4B\u8BAD\u7EC3\u96C6", fact: "\u4E8B\u5B9EN:M\uFF1A\u52A8\u73AF\u76D1\u63A7\uFF08\u6E29\u6E7F\u5EA6/\u7535\u529B\uFF09/\u51FA\u5165\u8BB0\u5F55/\u89C6\u9891\uFF08\u8868+\u65F6\u5E8F\uFF09", model: "\u4E8B\u74061:1\uFF1A\u73AF\u5883\u9608\u503C\u4E0E\u5F02\u5E38\u89C4\u5219\uFF08L1\uFF09", infer: "\u63A8\u74061:1\uFF1A\u5F02\u5E38\u9884\u8B66\uFF08\u62BD\u5BA1\uFF09", l5: "\u5B57\u6BB5\uFF1A\u6E29\u5EA6/\u7535\u529B\u8BFB\u6570\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u9608\u503C\u89C4\u5219\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6761\u73AF\u5883\u9884\u8B66" },
  { l2: "10.8 IT\u8D44\u6E90\u7BA1\u7406", a3: "IT\u8D44\u4EA7\u4E0E\u8BB8\u53EF\u8BC1\u4F7F\u7528\u4F18\u5316\u5206\u6790", train: "\u8BAD\u7EC31:1\uFF1A\u4F18\u5316\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u8D44\u4EA7\u53F0\u8D26/\u8BB8\u53EF\u8BC1\u4F7F\u7528\u6570\u636E/\u5408\u540C\uFF08\u8868+RAG\uFF09", model: "\u4E8B\u74061:1\uFF1A\u4F7F\u7528\u4F18\u5316\u89C4\u5219\uFF08L1\uFF1B\u5408\u540C\u89E3\u8BFB/\u91C7\u8D2D\u53D8\u66F4\u987B\u91C7\u8D2D\u6CD5\u52A1\u4EBA\u5BA1\uFF09", infer: "\u63A8\u74061:1\uFF1A\u4F18\u5316\u5EFA\u8BAE\uFF08\u5168\u5BA1\uFF09", l5: "Chunk\uFF1A\u5408\u540C\u6761\u6B3E\u5207\u7247\uFF1B\u5B57\u6BB5\uFF1A\u8BB8\u53EF\u5360\u7528\u7387\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u8D44\u4EA7\u4F18\u5316\u5EFA\u8BAE" },
  { l2: "10.9 \u9879\u76EE\u751F\u547D\u5468\u671F\u7BA1\u7406", a3: "\u5B9E\u65BD\u6392\u7A0B\u4E0E\u63A8\u884C\u987A\u5E8F\u4F18\u5316", train: "\u8BAD\u7EC31:1\uFF1A\u6392\u7A0B\u6848\u4F8B", fact: "\u4E8B\u5B9EN:M\uFF1A\u9879\u76EE\u8BA1\u5212/\u4EFB\u52A1\u4F9D\u8D56/\u8D44\u6E90\u65E5\u5386\uFF08\u8868+\u56FE\uFF09", model: "\u4E8B\u74061:1\uFF1A\u6392\u7A0B\u4F18\u5316\u7EA6\u675F\u89C4\u5219\uFF08L2\uFF1B\u6392\u7A0B\u7ED3\u679C\u987B\u786E\u8BA4\uFF09", infer: "\u63A8\u74061:1\uFF1A\u6392\u7A0B\u65B9\u6848\uFF08\u5168\u5BA1\uFF09", l5: "Triple\uFF1A\u4EFB\u52A1-\u4F9D\u8D56-\u8D44\u6E90\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u6392\u7A0B\u7EA6\u675F\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u7248\u6392\u7A0B+\u786E\u8BA4\u6001" },
  { l2: "10.9 \u9879\u76EE\u751F\u547D\u5468\u671F\u7BA1\u7406", a3: "\u77E5\u8BC6\u8BC6\u522B\u7B5B\u9009\u4E0E\u68C0\u7D22\u63A8\u8350\uFF08\u77E5\u8BC6\u5E93\u94C1\u4E09\u89D2\u4E00\u73AF\uFF09", train: "\u8BAD\u7EC31:1\uFF1A\u77E5\u8BC6embedding\u8BED\u6599", fact: "\u4E8B\u5B9EN:M\uFF1A\u77E5\u8BC6\u5E93\uFF08\u9884\u6848/FAQ/\u6848\u4F8B/\u7EC4\u7EC7\u8FC7\u7A0B\u8D44\u4EA7\uFF09\uFF08RAG\uFF09", model: "\u4E8B\u74061:1\uFF1A\u77E5\u8BC6\u5206\u7C7B\u4E0E\u8D28\u91CF\u7B5B\u9009\u89C4\u5219\uFF08L2\uFF1B\u77E5\u8BC6\u4FEE\u8BA2\u5165\u5E93\u987B\u6240\u6709\u8005\u5BA1\u6838\uFF09", infer: "\u63A8\u74061:1\uFF1A\u68C0\u7D22\u63A8\u8350+\u77E5\u8BC6\u5019\u9009\uFF08\u62BD\u5BA1\uFF09", l5: "Chunk\uFF1A\u77E5\u8BC6\u5207\u7247\uFF1B\u5355\u6761\u8BED\u4E49\uFF1A\u7B5B\u9009\u89C4\u5219\u6761\u76EE\uFF1B\u63A8\u7406\u5B9E\u4F8B\uFF1A\u5355\u6B21\u63A8\u8350+\u5165\u5E93\u5BA1\u6838\u94FE" }
];
var ANCHOR_COUNT = ANCHORS_L4.length;

// src/libs/knowledgeMount.ts
var K = (id, name, frame, origin) => {
  const c = KNOW_CONTENT[id] || { updated: "\u2014", source: "\u2014", points: [] };
  return { id, name, frame, points: c.points, source: c.source, updated: c.updated, origin };
};
var SYS = (id, name, frame, points, origin) => ({ id, name, frame, points, source: origin, updated: "2026-11-13", origin });
var FRAMES = {
  train: [{ key: "\u8BAD\u7EC3\u6570\u636E\u96C6", entries: () => TRAIN }],
  fact: [
    { key: "\u7ED3\u6784\u5316\u6570\u636E", entries: () => FACT_STRUCT },
    { key: "\u975E\u7ED3\u6784\u5316\u6570\u636E", entries: () => FACT_UNSTRUCT },
    { key: "\u5173\u7CFB\u6570\u636E", entries: () => FACT_REL }
  ],
  model: [
    { key: "\u672C\u4F53\u76EE\u5F55", entries: () => MODEL_ONTO },
    { key: "\u63D0\u793A\u8BCD\u76EE\u5F55", entries: () => MODEL_PROMPT }
  ],
  infer: [
    { key: "AI\u6267\u884C\u7684\u884C\u52A8", entries: () => INFER_ACTION },
    { key: "AI\u751F\u6210\u7684\u5185\u5BB9", entries: () => INFER_CONTENT },
    { key: "AI\u7ED9\u51FA\u7684\u51B3\u7B56\u5EFA\u8BAE", entries: () => INFER_ADVICE }
  ]
};
var TRAIN = [
  K("evals-golden", "\u9EC4\u91D1\u96C6\uFF08\u8BC4\u6D4B\u8D44\u4EA7\u5316\uFF09", "\u8BAD\u7EC3\u6570\u636E\u96C6", "04_\u77E5\u8BC6/evals/\u9EC4\u91D1\u96C6/"),
  K("K19", "\u541E\u5410\u57FA\u7EBF\u6570\u636E\u70B9\uFF08D1-D4\u5B9E\u6D4B\uFF09", "\u8BAD\u7EC3\u6570\u636E\u96C6", "04_\u77E5\u8BC6/\u541E\u5410\u57FA\u7EBF\u8868_V1.md"),
  SYS("corpus-adjud", "\u88C1\u5B9A\u8BED\u6599\uFF08164\u6761\u88C1\u5B9A\u2192\u89C4\u5219\u5BF9\uFF09", "\u8BAD\u7EC3\u6570\u636E\u96C6", ["\u88C1\u5B9A\u53F0\u8D26164\u6761\uFF1A\u95EE\u9898/\u7ED3\u8BBA/\u6C89\u6DC0\u89C4\u5219\u4E09\u5143\u7EC4", "\u51B3\u7B56\u5361\u9EC4\u91D1\u96C6GS-D01~D05\uFF08\u516D\u6BB5\u5361few-shot\uFF09", "\u53EF\u7528\u4E8E\u88C1\u5B9A\u9884\u7B5B\u6A21\u578BSFT/COT\u8BAD\u7EC3"], "05_\u6280\u80FD\u5E95\u7A3F/\u88C1\u5B9A\u53F0\u8D26.csv")
];
var FACT_STRUCT = [
  K("K01", "\u76EE\u5F55\u951A\u70B9\uFF08614\u6743\u5A01\u6E90\uFF09", "\u7ED3\u6784\u5316\u6570\u636E", "04_\u77E5\u8BC6/\u767E\u4E3D\u76EE\u5F55\u951A\u70B9.txt"),
  K("K03", "\u8868\u753B\u50CF\u57FA\u51C6\uFF08591\u8868\uFF09", "\u7ED3\u6784\u5316\u6570\u636E", "\u8868\u753B\u50CFv2\u7EC8\u7248_20261103.xlsx"),
  K("K04", "\u6DF7\u5408\u76EE\u5F55\uFF08\u5B58\u91CF+\u589E\u5F3A47,375\u884C\uFF09", "\u7ED3\u6784\u5316\u6570\u636E", "\u4E1A\u52A1\u6570\u636E\u76EE\u5F55_\u6DF7\u540820261103.xlsx"),
  K("K05", "\u8BCD\u6839\u8BCD\u5178\uFF088\u57DF776\u6761\uFF09", "\u7ED3\u6784\u5316\u6570\u636E", "04_\u77E5\u8BC6/\u8BCD\u6839\u8BCD\u5178/"),
  K("K06", "\u8865\u5168\u6210\u54C1\uFF0856,654\u884C\uFF09", "\u7ED3\u6784\u5316\u6570\u636E", "\u9700\u8981\u6302\u8F7D\u8868_\u5143\u6570\u636E\u8865\u5168_20261103.xlsx")
];
var FACT_UNSTRUCT = [
  K("domain-pack", "\u57DF\u4E0A\u4E0B\u6587\u5305\uFF085\u57DFChunk\uFF09", "\u975E\u7ED3\u6784\u5316\u6570\u636E", "04_\u77E5\u8BC6/\u57DF\u4E0A\u4E0B\u6587\u5305/"),
  SYS("docs-097", "\u4F53\u7CFB\u67B6\u6784\u4E0E\u6307\u6325\u624B\u518C\u6587\u6863\u96C6", "\u975E\u7ED3\u6784\u5316\u6570\u636E", ["097\u76EE\u5F55\uFF1A\u67B6\u6784\u8BE6\u89E3/\u6307\u6325\u624B\u518C/\u63A7\u5236\u8BBA\u5206\u6790/\u70ED\u5347\u7EA7\u65B9\u6848", "\u77E5\u8BC6\u9875\u2192Chunk\u5316\u540E\u4F9BAgent\u6309\u57DF\u68C0\u7D22", "\u4E0E\u57DF\u5305\u540C\u6784\uFF1A11\u952E\u7ED3\u6784"], "097\u4EBA\u673A\u534F\u540C\u5E73\u53F0/")
];
var FACT_REL = [
  SYS("bo-graph", "\u4E1A\u52A1\u5BF9\u8C61\u672C\u4F53\u56FE\u8C31\uFF08\u5173\u7CFB\u4E8B\u5B9E/GraphRAG\uFF09", "\u5173\u7CFB\u6570\u636E", ["683\u5BF9\u8C61\xD71188\u8FB9\uFF08Ontos\u5E73\u53F0 belle_bo_catalog\uFF09", "506\u6761\u8BC1\u636E\u5173\u7CFB\uFF08dev+prod\uFF09", "\u4F9BL3\u951A\u70B9\u8BED\u4E49\u68C0\u7D22\u4E0E\u5173\u7CFB\u63A8\u7406"], "Ontos\u5E73\u53F0/\u4E1A\u52A1\u5BF9\u8C61\u672C\u4F53\u56FE\u8C31"),
  SYS("mount-rel", "\u6DF7\u5408\u76EE\u5F55L1-L5\u6302\u8F7D\u5173\u7CFB", "\u5173\u7CFB\u6570\u636E", ["\u7269\u7406\u8868\u2192L4\u2192L3\u2192L1\u4E94\u7EA7\u6302\u8F7D\u5173\u7CFB47,375\u884C", "\u4E0E\u672C\u4F53\u56FE\u8C31\u540C\u6E90\u951A\u5B9A\uFF08K04\u5173\u7CFB\u9762\uFF09"], "\u4E1A\u52A1\u6570\u636E\u76EE\u5F55_\u6DF7\u540820261103")
];
var MODEL_ONTO = [
  K("K16", "\u89C4\u5219\u6B63\u672C\uFF08\u516D\u65CF158\u6761\xB7\u6CBB\u7406\u672C\u4F53\uFF09", "\u672C\u4F53\u76EE\u5F55", "05_\u6280\u80FD\u5E95\u7A3F/\u547D\u540D\u6CBB\u7406\u89C4\u5219.md"),
  K("K02", "BI\u53E3\u5F84\u672C\u4F53\uFF08\u534E\u4E3A\u65B9\u6CD5\u8BBA\uFF09", "\u672C\u4F53\u76EE\u5F55", "bi_\u53E3\u5F84\u6750\u6599.txt"),
  SYS("l3-list", "\u767E\u4E3D\u4E1A\u52A1\u5BF9\u8C61L3\u6E05\u5355\uFF08453\u5BF9\u8C61\uFF09", "\u672C\u4F53\u76EE\u5F55", ["L1\xD79/L2\xD751/L3\xD7453\u5B9E\u6D4B\u53E3\u5F84", "\u4E0E614\u6743\u5A01\u6E90\u540C\u6E90", "AI\u76EE\u5F55L3\u951A\u70B9\u7684\u672C\u4F53\u6001\u951A\u9762"], "K01\u951A\u70B9\u672C\u4F53\u9762")
];
var MODEL_PROMPT = [
  K("K14", "\u8D28\u68C0\u4E09\u5305\uFF08\u64CD\u4F5C\u89C4\u7A0B\uFF09", "\u63D0\u793A\u8BCD\u76EE\u5F55", "05_\u6280\u80FD\u5E95\u7A3F/qc \u89C4\u5219\u5305/"),
  K("K18", "\u65AD\u8A00\u5E93\uFF08AS-01~23\u5224\u636E\uFF09", "\u63D0\u793A\u8BCD\u76EE\u5F55", "05_\u6280\u80FD\u5E95\u7A3F/\u65AD\u8A00\u5E93/README.md"),
  SYS("dispatch-tpl", "\u6D3E\u53D1\u5355/\u53F0\u524D\u53D1\u5355\u6A21\u677F", "\u63D0\u793A\u8BCD\u76EE\u5F55", ["\u4EFB\u52A1\u4E66\u6807\u51C6\u6BB5V1.3\uFF08\u524D\u7F6E\u54A8\u8BE2/\u8FB9\u754C\u6838\u5BF9\uFF09", "\u6279\u6B21\u59D4\u6258\u53D1\u5355V1\uFF08stage\u94FE\u7EA7\u8054\uFF09"], "05_\u6280\u80FD\u5E95\u7A3F/tasks/")
];
var INFER_ACTION = [
  SYS("mul-orders", "multica\u5EFA\u5355\u8BB0\u5F55\uFF08stage\u94FE\uFF09", "AI\u6267\u884C\u7684\u884C\u52A8", ["\u6BCD\u5355+13\u5B50\u4EFB\u52A1stage\u94FE\u5F0F\u5EFA\u5355", "\u6BCF\u5355\u6D3E\u53D1\u5355\u968F\u5355\xB7\u53F0\u8D26\u7559\u75D5", "\u4EFB\u52A1\u5E93\u53EF\u67E5\u5B9E\u51B5"], "\u4EFB\u52A1\u4E2D\u5FC3\u53D1\u5E03\u5F15\u64CE"),
  SYS("fix-runs", "\u4FEE\u590D\u6267\u884C\u8BB0\u5F55\uFF08\u6309\u5355\u8FD4\u5DE5\uFF09", "AI\u6267\u884C\u7684\u884C\u52A8", ["fix-runner\u6309\u8D28\u68C0\u6E05\u5355\u9010\u6761\u8FD4\u5DE5", "git diff T3\u767D\u540D\u5355\u5BF9\u8D26\u96F6\u8D8A\u6743", "\u5E42\u7B49\u91CD\u8DD1\u96F6\u53D8\u66F4"], "03_\u5BA1\u8BA1/\u4FEE\u590D\u8BB0\u5F55")
];
var INFER_CONTENT = [
  SYS("profile-out", "\u8868\u753B\u50CF\u4EA7\u51FA\uFF08591\u8868\u5341\u5217\uFF09", "AI\u751F\u6210\u7684\u5185\u5BB9", ["\u4E1A\u52A1412/\u975E\u4E1A\u52A1179\u5224\u5B9A", "\u5341\u5217\u753B\u50CF\u8D28\u68C0PASS"], "\u8868\u753B\u50CFv2"),
  SYS("fill-out", "\u8865\u5168\u4EA7\u51FA\uFF0856,654\u884C\u5E26\u6765\u6E90\uFF09", "AI\u751F\u6210\u7684\u5185\u5BB9", ["\u56DB\u7EA7\u4F18\u5148\u7EA7\u8865\u5168", "\u6765\u6E90\u5217100%\u6807\u6CE8"], "\u5143\u6570\u636E\u8865\u5168S1"),
  SYS("mount-out", "\u6302\u8F7D\u65B9\u6848\u4E0E\u6D3E\u53D1\u5355", "AI\u751F\u6210\u7684\u5185\u5BB9", ["\u4E94\u7EA7\u7EA7\u8054\u8BC4\u5206\u65B9\u6848\uFF08\u4E09\u6863\u5206sheet\uFF09", "\u4EBA\u5DE5\u5F85\u529E\u6E05\u535548\u9879", "\u6D3E\u53D1\u5355md5\u7559\u75D5"], "\u4EFB\u52A1\u4E2D\u5FC3S7/S8")
];
var INFER_ADVICE = [
  SYS("adj-ledger", "\u88C1\u5B9A\u53F0\u8D26\uFF08164\u6761\u51B3\u7B56\u5EFA\u8BAE\uFF09", "AI\u7ED9\u51FA\u7684\u51B3\u7B56\u5EFA\u8BAE", ["\u95EE\u9898/\u6D89\u53CA\u8868/\u7ED3\u8BBA/\u6C89\u6DC0\u89C4\u5219\u95ED\u73AF", "R-D2\u62CD\u677F\u5373\u843D\u89C4\u5219", "\u540C\u7C7B\u95EE\u9898\u673A\u5668\u76F4\u5224\u738710.1%\u2192100%"], "05_\u6280\u80FD\u5E95\u7A3F/\u88C1\u5B9A\u53F0\u8D26.csv"),
  SYS("sim-cards", "\u6C99\u76D8\u95EE\u9898\u5361\uFF08P1-P9\u98CE\u9669\u9884\u8B66\uFF09", "AI\u7ED9\u51FA\u7684\u51B3\u7B56\u5EFA\u8BAE", ["\u540C\u6E90\u4E92\u8BC1/\u6B7B\u7EBF\u4E0D\u8DB3/\u5E26\u5916\u9884\u8B66", "\u6BCF\u5361\u5E26\u89C4\u5219\u51FA\u5904\uFF08R-U30/SP7/K19\uFF09"], "\u4EFB\u52A1\u4E2D\u5FC3\u6C99\u76D8\u5F15\u64CE"),
  SYS("dec-cards", "\u51B3\u7B56\u5361\u56DE\u6267\uFF08IM\u4E92\u52A8\u5361\uFF09", "AI\u7ED9\u51FA\u7684\u51B3\u7B56\u5EFA\u8BAE", ["S17\u516D\u6BB5\u5361\xB7\u56DE\u4E00\u4E2A\u5B57\u6BCD", "\u53EA\u6539\u8FF0\u4E0D\u6539\u5224", "\u56DE\u6267\u5373\u6C89\u6DC0\u89C4\u5219+1"], "\u9A7E\u9A76\u8231IM\u4E92\u52A8\u5361\u7247")
];
var MOUNT_COUNT = TRAIN.length + FACT_STRUCT.length + FACT_UNSTRUCT.length + FACT_REL.length + MODEL_ONTO.length + MODEL_PROMPT.length + INFER_ACTION.length + INFER_CONTENT.length + INFER_ADVICE.length;

// src/views/Knowledge.tsx
import { Fragment, jsx as jsx3, jsxs as jsxs3 } from "react/jsx-runtime";
var L4_COLOR = { train: "#8b5cf6", fact: "#0ea5e9", model: "#10b981", infer: "#f59e0b" };
function Knowledge() {
  const initHash = typeof location !== "undefined" ? location.hash : "";
  const [side, setSide] = useState3(initHash.includes("infer") || initHash.includes("fact") || initHash.includes("model") ? "\u63A8\u7406\u8D44\u4EA7" : "\u8BAD\u7EC3\u8D44\u4EA7");
  const [rtab, setRtab] = useState3(initHash.includes("model") ? "\u4E8B\u7406\u6A21\u578B" : initHash.includes("infer") ? "\u63A8\u7406\u7ED3\u679C" : "\u4E8B\u5B9E\u6570\u636E");
  const [l1, setL1] = useState3(null);
  const [l2, setL2] = useState3(null);
  const [l3, setL3] = useState3(null);
  const [detail, setDetail] = useState3(null);
  const [q, setQ] = useState3("");
  const [openL1, setOpenL1] = useState3([BELLE_CATALOG[0].l1]);
  const [openL2, setOpenL2] = useState3([BELLE_CATALOG[0].l2[0].name]);
  const l2ListOfL1 = (d) => BELLE_CATALOG.find((t) => t.l1 === d)?.l2.map((x) => x.name) || [];
  const scope = ANCHORS_L4.filter((a) => {
    if (l3) return a.a3 === l3;
    if (l2) return a.l2 === l2;
    if (l1) return l2ListOfL1(l1).includes(a.l2);
    return true;
  }).filter((a) => !q || a.a3.includes(q) || a.train.includes(q) || a.fact.includes(q) || a.model.includes(q) || a.infer.includes(q));
  const trainN = scope.filter((a) => a.train).length;
  const cellOf = (a) => side === "\u8BAD\u7EC3\u8D44\u4EA7" ? a.train : rtab === "\u4E8B\u5B9E\u6570\u636E" ? a.fact : rtab === "\u4E8B\u7406\u6A21\u578B" ? a.model : a.infer;
  const anchorEntries = scope.map((a) => ({ a3: a.a3, text: cellOf(a), l5: a.l5 })).filter((x) => x.text);
  const frames = side === "\u8BAD\u7EC3\u8D44\u4EA7" ? FRAMES.train : rtab === "\u4E8B\u5B9E\u6570\u636E" ? FRAMES.fact : rtab === "\u4E8B\u7406\u6A21\u578B" ? FRAMES.model : FRAMES.infer;
  const anchorLabel = side === "\u8BAD\u7EC3\u8D44\u4EA7" ? "\u8BAD\u7EC3\u6570\u636E\u96C6" : rtab;
  return /* @__PURE__ */ jsxs3("div", { style: { height: "100%", display: "flex", flexDirection: "column", gap: 10 }, children: [
    /* @__PURE__ */ jsxs3("div", { className: platform_default.card, style: { display: "flex", alignItems: "center", gap: 12, flexWrap: "wrap" }, children: [
      /* @__PURE__ */ jsxs3("div", { style: { fontWeight: 700 }, children: [
        "\u{1F9E0} AI\u6570\u636E\u8D44\u4EA7\u76EE\u5F55",
        /* @__PURE__ */ jsx3("span", { className: platform_default.dim, style: { fontWeight: 400 }, children: "\uFF08\u5B9A\u7A3F\u4E94\u5217\u8868 V3.0 \u5168\u91CF\u7F16\u6392\uFF09" })
      ] }),
      /* @__PURE__ */ jsxs3("div", { className: platform_default.tabs, style: { margin: 0 }, children: [
        /* @__PURE__ */ jsx3("button", { className: `${platform_default.tab} ${side === "\u8BAD\u7EC3\u8D44\u4EA7" ? platform_default.tabActive : ""}`, onClick: () => {
          setSide("\u8BAD\u7EC3\u8D44\u4EA7");
          setDetail(null);
        }, children: "\u8BAD\u7EC3\u8D44\u4EA7\uFF08\u652F\u6491AI\u8BAD\u7EC3\uFF09" }),
        /* @__PURE__ */ jsx3("button", { className: `${platform_default.tab} ${side === "\u63A8\u7406\u8D44\u4EA7" ? platform_default.tabActive : ""}`, onClick: () => {
          setSide("\u63A8\u7406\u8D44\u4EA7");
          setDetail(null);
        }, children: "\u63A8\u7406\u8D44\u4EA7\uFF08\u652F\u6491AI\u63A8\u7406\uFF09" })
      ] }),
      side === "\u63A8\u7406\u8D44\u4EA7" ? /* @__PURE__ */ jsx3("div", { className: platform_default.tabs, style: { margin: 0 }, children: ["\u4E8B\u5B9E\u6570\u636E", "\u4E8B\u7406\u6A21\u578B", "\u63A8\u7406\u7ED3\u679C"].map((t) => /* @__PURE__ */ jsx3("button", { className: `${platform_default.tab} ${rtab === t ? platform_default.tabActive : ""}`, onClick: () => {
        setRtab(t);
        setDetail(null);
      }, children: t }, t)) }) : /* @__PURE__ */ jsxs3("span", { className: platform_default.chipOpt, style: { pointerEvents: "none" }, children: [
        /* @__PURE__ */ jsx3("b", { children: "\u8BAD\u7EC3\u6570\u636E\u96C6" }),
        "\uFF08\u552F\u4E00\u6807\u7B7E\uFF09"
      ] }),
      /* @__PURE__ */ jsx3("input", { className: platform_default.inp, style: { width: 150 }, placeholder: "\u{1F50D} \u641C\u951A\u70B9/L4\u5185\u5BB9\u2026", value: q, onChange: (e) => setQ(e.target.value) }),
      /* @__PURE__ */ jsxs3("span", { className: platform_default.dim, style: { marginLeft: "auto" }, children: [
        l3 ? `${l1} \u203A ${l2} \u203A ${l3}` : l2 ? `${l1} \u203A ${l2}` : l1 || "\u5168\u90E8\u57DF",
        " \uFF5C \u8303\u56F4 ",
        scope.length,
        " \u951A\u70B9\uFF08\u8BAD\u7EC3\u8D44\u4EA7 ",
        trainN,
        "\uFF09"
      ] })
    ] }),
    /* @__PURE__ */ jsxs3("div", { style: { flex: 1, display: "grid", gridTemplateColumns: "225px 1fr", gap: 10, minHeight: 0 }, children: [
      /* @__PURE__ */ jsxs3("div", { className: `${platform_default.card} ${platform_default.scroll}`, style: { overflowY: "auto", padding: 10 }, children: [
        /* @__PURE__ */ jsxs3("div", { className: platform_default.dim, style: { fontSize: 10, letterSpacing: 1, marginBottom: 6 }, children: [
          CATALOG_STATS.l1,
          " \u57DF \xB7 ",
          CATALOG_STATS.l2,
          " \u4E3B\u9898\u57DF \xB7 ",
          CATALOG_STATS.l3,
          " \u951A\u70B9",
          /* @__PURE__ */ jsx3("br", {}),
          "\u9009 L1=\u5411\u4E0B\u62C6\u5206 \uFF5C \u9009 L3=\u5411\u4E0A\u6C47\u603B\u6E90"
        ] }),
        BELLE_CATALOG.map((t) => {
          const anchorN = t.l2.reduce((a, c) => a + c.l3.length, 0);
          const scopeHere = ANCHORS_L4.filter((a) => l2ListOfL1(t.l1).includes(a.l2) && a.train).length;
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
                    anchorN,
                    "\xB7\u8BAD",
                    scopeHere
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
                l2o.l3.map((a3) => {
                  const hasTrain = ANCHORS_L4.find((x) => x.a3 === a3)?.train;
                  return /* @__PURE__ */ jsxs3(
                    "div",
                    {
                      className: `${platform_default.treeRow} ${l3 === a3 ? platform_default.treeRowOn : ""}`,
                      style: { fontSize: 10.5, paddingLeft: 6 },
                      onClick: () => {
                        setL1(t.l1);
                        setL2(l2o.name);
                        setL3(a3);
                        setDetail(null);
                      },
                      children: [
                        /* @__PURE__ */ jsx3("span", { className: platform_default.tag, style: { padding: "0 5px", fontSize: 8.5, background: hasTrain ? "#f5f3ff" : "#f8fafc", color: hasTrain ? "#6d28d9" : "#94a3b8", borderColor: hasTrain ? "#ddd6fe" : "#e2e8f0" }, children: hasTrain ? "\u8BAD" : "RAG" }),
                        a3
                      ]
                    },
                    a3
                  );
                }),
                !l2o.l3.length ? /* @__PURE__ */ jsx3("div", { className: platform_default.dim, style: { fontSize: 10, padding: "2px 8px" }, children: "\uFF08\u96F6\u951A\u6CE8\u8BB0\uFF09" }) : null
              ] }) : null
            ] }, l2o.name)) }) : null
          ] }, t.l1);
        }),
        /* @__PURE__ */ jsxs3("div", { className: `${platform_default.treeRow} ${!l1 ? platform_default.treeRowOn : ""}`, style: { marginTop: 6 }, onClick: () => {
          setL1(null);
          setL2(null);
          setL3(null);
        }, children: [
          "\u{1F4D6} \u5168\u90E8\u57DF\uFF08\u6C47\u603B\u89C6\u56FE\uFF09",
          /* @__PURE__ */ jsx3("span", { className: platform_default.treeCount, children: CATALOG_STATS.l3 })
        ] })
      ] }),
      /* @__PURE__ */ jsxs3("div", { className: `${platform_default.scroll}`, style: { overflowY: "auto", display: "flex", flexDirection: "column", gap: 10, minHeight: 0 }, children: [
        /* @__PURE__ */ jsx3("div", { style: { display: "grid", gridTemplateColumns: frames.length >= 3 ? "1fr 1fr 1fr" : "1fr 1fr", gap: 10 }, children: frames.map((f) => /* @__PURE__ */ jsxs3("div", { className: platform_default.card, style: { padding: 10, minHeight: 120 }, children: [
          /* @__PURE__ */ jsxs3("div", { className: platform_default.cardTitle, style: { marginBottom: 6, fontSize: 12 }, children: [
            f.key,
            /* @__PURE__ */ jsxs3("span", { className: platform_default.dim, children: [
              f.entries().length,
              " \u6761\u77E5\u8BC6\u9875"
            ] })
          ] }),
          f.entries().map((e) => /* @__PURE__ */ jsxs3("div", { className: platform_default.todoItem, style: { cursor: "pointer" }, onClick: () => setDetail({ kind: "mount", e }), children: [
            /* @__PURE__ */ jsxs3("div", { style: { flex: 1, minWidth: 0 }, children: [
              /* @__PURE__ */ jsx3("div", { style: { fontSize: 11.5, fontWeight: 600 }, children: e.name }),
              /* @__PURE__ */ jsxs3("div", { className: platform_default.dim, style: { fontSize: 9.5 }, children: [
                e.origin,
                " \uFF5C ",
                e.updated
              ] })
            ] }),
            /* @__PURE__ */ jsx3("span", { className: platform_default.tag, children: "\u6302\u63A5" })
          ] }, e.id))
        ] }, f.key)) }),
        /* @__PURE__ */ jsxs3("div", { className: platform_default.card, children: [
          /* @__PURE__ */ jsxs3("div", { className: platform_default.cardTitle, children: [
            "\u76EE\u5F55\u951A\u70B9 \xB7 ",
            anchorLabel,
            "\uFF08",
            side === "\u8BAD\u7EC3\u8D44\u4EA7" ? '\u5B9A\u7A3F\u8868"\u8BAD\u7EC3"\u5217' : `\u5B9A\u7A3F\u8868"${rtab.slice(0, 1)}"\u5217`,
            "\u5168\u91CF\uFF09",
            /* @__PURE__ */ jsxs3("span", { className: platform_default.dim, children: [
              scope.length,
              " \u951A\u70B9\u4E2D ",
              anchorEntries.length,
              " \u6761\u542B",
              anchorLabel,
              "\u5185\u5BB9 \uFF5C \u70B9\u51FB\u6761\u76EE\u770B\u56DB\u7C7B\u5168\u683C+L5"
            ] })
          ] }),
          /* @__PURE__ */ jsxs3("div", { style: { maxHeight: 260, overflowY: "auto" }, children: [
            anchorEntries.slice(0, 80).map((x) => /* @__PURE__ */ jsxs3("div", { className: platform_default.todoItem, style: { cursor: "pointer", alignItems: "flex-start" }, onClick: () => setDetail({ kind: "anchor", a3: x.a3 }), children: [
              /* @__PURE__ */ jsx3("span", { className: platform_default.layerPill, style: { background: side === "\u8BAD\u7EC3\u8D44\u4EA7" ? L4_COLOR.train : rtab === "\u4E8B\u5B9E\u6570\u636E" ? L4_COLOR.fact : rtab === "\u4E8B\u7406\u6A21\u578B" ? L4_COLOR.model : L4_COLOR.infer, flexShrink: 0, marginTop: 2 }, children: side === "\u8BAD\u7EC3\u8D44\u4EA7" ? "\u8BAD" : rtab === "\u4E8B\u5B9E\u6570\u636E" ? "\u4E8B" : rtab === "\u4E8B\u7406\u6A21\u578B" ? "\u7406" : "\u63A8" }),
              /* @__PURE__ */ jsxs3("div", { style: { flex: 1, minWidth: 0 }, children: [
                /* @__PURE__ */ jsx3("div", { style: { fontSize: 11.5, fontWeight: 600 }, children: x.a3 }),
                /* @__PURE__ */ jsxs3("div", { className: platform_default.dim, style: { fontSize: 10, whiteSpace: "pre-wrap", lineHeight: 1.55 }, children: [
                  x.text.slice(0, 120),
                  x.text.length > 120 ? "\u2026" : ""
                ] })
              ] })
            ] }, x.a3)),
            anchorEntries.length > 80 ? /* @__PURE__ */ jsxs3("div", { className: platform_default.dim, style: { padding: 6 }, children: [
              "\u2026\u4EC5\u793A\u524D 80 \u6761\uFF0C\u53EF\u7528\u641C\u7D22/\u6811\u4E0A\u94BB\u53D6\u7F29\u5C0F\u8303\u56F4\uFF08\u5171 ",
              anchorEntries.length,
              "\uFF09"
            ] }) : null,
            !anchorEntries.length ? /* @__PURE__ */ jsxs3("div", { className: platform_default.dim, style: { padding: 12, textAlign: "center" }, children: [
              "\u5F53\u524D\u8303\u56F4\u65E0\u8BE5\u7C7B\u5185\u5BB9",
              side === "\u8BAD\u7EC3\u8D44\u4EA7" ? "\uFF08RAG \u7C7B\u951A\u70B9\u4E0D\u8BBE\u8BAD\u7EC3\u8D44\u4EA7\uFF09" : ""
            ] }) : null
          ] })
        ] }),
        detail ? /* @__PURE__ */ jsx3("div", { className: platform_default.card, style: { border: "1px solid #6ee7b7", flexShrink: 0 }, children: detail.kind === "mount" ? /* @__PURE__ */ jsxs3(Fragment, { children: [
          /* @__PURE__ */ jsxs3("div", { className: platform_default.cardTitle, children: [
            detail.e.name,
            /* @__PURE__ */ jsxs3("span", { className: platform_default.dim, children: [
              detail.e.frame,
              " \uFF5C \u6E90 ",
              detail.e.source,
              " \uFF5C \u66F4\u65B0 ",
              detail.e.updated
            ] })
          ] }),
          detail.e.points.map((p, i) => /* @__PURE__ */ jsxs3("div", { style: { display: "flex", gap: 8, padding: "4px 0", borderBottom: "1px dashed #e2e8f0", fontSize: 12, color: "#334155" }, children: [
            /* @__PURE__ */ jsx3("span", { style: { color: "#10b981", fontWeight: 800 }, children: String(i + 1).padStart(2, "0") }),
            /* @__PURE__ */ jsx3("span", { children: p })
          ] }, i))
        ] }) : (() => {
          const a = ANCHORS_L4.find((x) => x.a3 === detail.a3);
          return /* @__PURE__ */ jsxs3(Fragment, { children: [
            /* @__PURE__ */ jsxs3("div", { className: platform_default.cardTitle, children: [
              a.a3,
              /* @__PURE__ */ jsxs3("span", { className: platform_default.dim, children: [
                a.l2,
                " \uFF5C \u8BAD\u7EC3/\u4E8B\u5B9E/\u4E8B\u7406/\u63A8\u7406 \u56DB\u7C7B\u5168\u683C + L5"
              ] })
            ] }),
            /* @__PURE__ */ jsx3("div", { style: { display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8 }, children: [["\u8BAD\u7EC3", a.train, L4_COLOR.train], ["\u4E8B\u5B9E", a.fact, L4_COLOR.fact], ["\u4E8B\u7406", a.model, L4_COLOR.model], ["\u63A8\u7406", a.infer, L4_COLOR.infer]].map(([k2, v, c]) => /* @__PURE__ */ jsxs3("div", { style: { border: "1px solid #e2e8f0", borderRadius: 10, padding: 8 }, children: [
              /* @__PURE__ */ jsxs3("span", { className: platform_default.layerPill, style: { background: c, marginBottom: 4 }, children: [
                k2,
                v ? "" : "\uFF08\u65E0\uFF09"
              ] }),
              /* @__PURE__ */ jsx3("div", { style: { fontSize: 11, color: "#334155", whiteSpace: "pre-wrap", lineHeight: 1.6 }, children: v || "\u2014\uFF08\u8BE5\u951A\u70B9\u672A\u8BBE\u6B64\u7C7B\u578B\uFF0C\u5982 RAG \u7C7B\u4E0D\u8BBE\u8BAD\u7EC3\uFF09" })
            ] }, k2)) }),
            /* @__PURE__ */ jsxs3("div", { style: { marginTop: 8, fontSize: 11, color: "#475569", background: "#f8fafc", borderRadius: 8, padding: 8 }, children: [
              /* @__PURE__ */ jsx3("b", { children: "L5 \u7EC6\u7C92\u5EA6\uFF1A" }),
              a.l5
            ] })
          ] });
        })() }) : null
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
  const usedBy = (mid) => SEATS.filter((s) => s.model === mid).map((s) => s.id);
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

// src/views/FlowDraw.tsx
import { useEffect as useEffect3, useRef, useState as useState6 } from "react";

// src/libs/drawcmd.ts
var SHAPE_WORDS = [
  { shape: "terminator", words: ["\u5F00\u59CB", "\u7ED3\u675F", "\u7EC8\u6B62", "\u80F6\u56CA", "\u8D77\u6B62"] },
  { shape: "process", words: ["\u6D41\u7A0B", "\u77E9\u5F62", "\u65B9\u6846", "\u5904\u7406"] },
  { shape: "decision", words: ["\u83F1\u5F62", "\u5224\u65AD", "\u5224\u5B9A", "\u5206\u652F"] },
  { shape: "data", words: ["\u6570\u636E", "\u5E73\u884C\u56DB\u8FB9\u5F62"] },
  { shape: "document", words: ["\u6587\u6863", "\u6587\u4EF6"] },
  { shape: "predefined", words: ["\u9884\u5B9A\u4E49", "\u5B50\u6D41\u7A0B"] },
  { shape: "preparation", words: ["\u51C6\u5907", "\u516D\u8FB9\u5F62"] },
  { shape: "manual", words: ["\u624B\u52A8\u8F93\u5165"] },
  { shape: "database", words: ["\u6570\u636E\u5E93", "\u5706\u67F1", "\u5B58\u50A8"] },
  { shape: "note", words: ["\u6CE8\u91CA", "\u4FBF\u7B7E", "\u5907\u6CE8"] },
  { shape: "connector", words: ["\u8FDE\u63A5\u70B9"] }
];
var COLOR_WORDS = {
  \u7EA2: ["#fee2e2", "#ef4444"],
  \u9EC4: ["#fef9c3", "#eab308"],
  \u7EFF: ["#ecfdf5", "#10b981"],
  \u84DD: ["#eff6ff", "#3b82f6"],
  \u7C89: ["#fdf2f8", "#ec4899"],
  \u7D2B: ["#eef2ff", "#818cf8"],
  \u6A59: ["#fff7ed", "#f97316"],
  \u7070: ["#f1f5f9", "#94a3b8"],
  \u767D: ["#ffffff", "#64748b"]
};
function shapeOf(token) {
  for (const s of SHAPE_WORDS) if (s.words.some((w) => token.includes(w))) return s.shape;
  return null;
}
function colorOf(token) {
  for (const k2 of Object.keys(COLOR_WORDS)) if (token.includes(k2)) {
    const [f, s] = COLOR_WORDS[k2];
    return { fill: f, stroke: s };
  }
  const hex = token.match(/#[0-9a-fA-F]{6}/);
  return hex ? { fill: hex[0], stroke: hex[0] } : null;
}
var coord = (t) => {
  const m = t.match(/(\d{1,4})\s*[,，]\s*(\d{1,4})/);
  return m ? { x: +m[1], y: +m[2] } : null;
};
function parseCmdLine(line) {
  const t = line.trim().replace(/^\//, "");
  if (!t) return null;
  if (/^(帮助|help|\?)$/.test(t)) return "help";
  if (/^清空$/.test(t)) return { op: "clear" };
  if (/^撤销$/.test(t)) return { op: "undo" };
  if (/^重做$/.test(t)) return { op: "redo" };
  if (/^(示例|示例图)$/.test(t)) return { op: "sample" };
  let m;
  if (m = t.match(/^(?:加|添加|新增|画一个|画|新建)\s*(.+)$/)) {
    const rest = m[1];
    const shape = shapeOf(rest) || "process";
    const at = coord(rest);
    let text = rest.replace(new RegExp(SHAPE_WORDS.find((s) => s.shape === shape).words.join("|"), "g"), "").replace(/一个|一块|个|在.*$/g, "").replace(/^[\s'"“”·]+|[\s'"“”·]+$/g, "");
    return { op: "add", shape, text: text || "\u8282\u70B9", x: at?.x, y: at?.y };
  }
  if (m = t.match(/^(?:连|连接|连线)\s*(.+?)\s*(?:到|和|与|→|->)\s*(.+)$/)) {
    const [a, bRaw] = [m[1], m[2]];
    const label = bRaw.match(/标签\s*(.+)$/)?.[1] || a.match(/标签\s*(.+)$/)?.[1] || "";
    const style = /折线/.test(t) ? "poly" : "straight";
    const clean = (s) => s.replace(/标签.*$/, "").replace(/折线|直线/g, "").replace(/^[\s'"“”·]+|[\s'"“”·]+$/g, "");
    return { op: "connect", from: clean(a), to: clean(bRaw), label: label.replace(/折线|直线/g, "").trim(), style };
  }
  if (m = t.match(/^(?:删掉|删除|移除|去掉|删)\s*(.+)$/)) {
    const ids = m[1].split(/和|、|，|,/).map((x) => x.trim().replace(/^[\s'"“”·]+|[\s'"“”·]+$/g, "")).filter(Boolean);
    return { op: "del", ids };
  }
  if (m = t.match(/^(?:移|移动)\s*(.+?)\s*(?:到|至)\s*(\d{1,4})\s*[,，]\s*(\d{1,4})$/)) {
    return { op: "move", id: m[1].trim(), x: +m[2], y: +m[3] };
  }
  if (m = t.match(/^(?:改|修改|设置)\s*(.+)$/)) {
    const rest = m[1];
    const idM = rest.match(/^(N\d+|E\d+|[^ ]+?)(?=\s|$)/);
    const id = idM ? idM[1] : rest;
    const body = rest.slice(id.length);
    const style = { op: "style", id: id.trim() };
    const kv = {};
    for (const pair of body.match(/[一-龥A-Za-z]+=[^\s]+/g) || []) {
      const [k2, v] = pair.split("=");
      kv[k2] = v;
    }
    if (kv.\u6587\u5B57 !== void 0 || kv.\u6587\u672C !== void 0) return { op: "text", id: id.trim(), text: kv.\u6587\u5B57 ?? kv.\u6587\u672C };
    if (kv.\u586B\u5145) {
      const c = colorOf(kv.\u586B\u5145) || { fill: kv.\u586B\u5145, stroke: kv.\u586B\u5145 };
      style.fill = c.fill;
      style.stroke = c.stroke;
    }
    if (kv.\u8FB9\u6846) style.stroke = colorOf(kv.\u8FB9\u6846)?.stroke || kv.\u8FB9\u6846;
    if (kv.\u5B57\u53F7) style.fontSize = +kv.\u5B57\u53F7 || 12;
    if (kv.\u5BBD) style.w = +kv.\u5BBD || 100;
    if (kv.\u9AD8) style.h = +kv.\u9AD8 || 60;
    const become = body.match(/变成|改为|换成为?\s*(.+)$/)?.[1] || "";
    const sh = shapeOf(become) || shapeOf(rest);
    if (sh) style.shape = sh;
    return style;
  }
  return null;
}
function nlToCmds(input) {
  const segs = input.split(/[；;\n。]+/).map((s) => s.trim()).filter(Boolean);
  const cmds = [];
  const unknown = [];
  for (const seg of segs) {
    let s = seg.replace(/帮我|请|麻烦|一下|我想|先/g, "").replace(/(.)个/g, "$1\u4E2A").trim();
    const c = parseCmdLine(s);
    if (c === "help") {
      unknown.push(seg);
      continue;
    }
    if (c) {
      cmds.push(c);
      continue;
    }
    let m;
    if (m = s.match(/^(?:把|将)?\s*(.+?)(?:的文字|文本)?(?:改成|改为|换成|修改成|变成|变为|更名成)\s*(.+)$/)) {
      const [a, b] = [m[1].trim(), m[2].trim()];
      const sh = shapeOf(b);
      const co = colorOf(b);
      if (sh) {
        cmds.push({ op: "style", id: a, shape: sh });
        continue;
      }
      if (co) {
        cmds.push({ op: "style", id: a, fill: co.fill, stroke: co.stroke });
        continue;
      }
      cmds.push({ op: "text", id: a, text: b });
      continue;
    }
    if (m = s.match(/^(?:把|将)?\s*(.+?)\s*(?:染成|上色|涂成|标成)\s*(.+)$/)) {
      const co = colorOf(m[2]);
      if (co) {
        cmds.push({ op: "style", id: m[1].trim(), fill: co.fill, stroke: co.stroke });
        continue;
      }
    }
    if (m = s.match(/(?:连接|连|加上?连线)\s*(.+?)\s*(?:和|与|到|→)\s*(.+)$/)) {
      cmds.push({ op: "connect", from: m[1].trim(), to: m[2].trim() });
      continue;
    }
    if (m = s.match(/(?:删除|删掉|去掉|移除)\s*(.+)$/)) {
      cmds.push({ op: "del", ids: [m[1].trim()] });
      continue;
    }
    unknown.push(seg);
  }
  return { cmds, summary: cmds.length ? `\u5DF2\u751F\u6210 ${cmds.length} \u6761\u753B\u5E03\u547D\u4EE4` : "", unknown };
}
var DRAW_CLI_HELP = [
  "\u52A0 <\u5F62\u72B6> <\u6587\u5B57> [\u5728 x,y]   \u5F62\u72B6\uFF1A\u5F00\u59CB/\u6D41\u7A0B/\u83F1\u5F62/\u6570\u636E/\u6587\u6863/\u9884\u5B9A\u4E49/\u51C6\u5907/\u624B\u52A8\u8F93\u5165/\u6570\u636E\u5E93/\u6CE8\u91CA/\u8FDE\u63A5\u70B9",
  "\u8FDE <\u8282\u70B9> \u5230 <\u8282\u70B9> [\u6807\u7B7E \u6587\u5B57] [\u6298\u7EBF]   \u8282\u70B9\u53EF\u7528\u7F16\u53F7(\u5982N3)\u6216\u6587\u5B57\u7247\u6BB5",
  "\u5220 <\u8282\u70B9>[\u548C<\u8282\u70B9>]",
  "\u6539 <\u8282\u70B9> \u6587\u5B57=\u65B0\u6587\u5B57 \uFF5C \u586B\u5145=\u7EA2/\u9EC4/\u7EFF/\u84DD/\u7C89/\u7D2B/\u6A59/\u7070/#rrggbb \uFF5C \u5B57\u53F7=14 \uFF5C \u5BBD=140 \uFF5C \u53D8\u6210\u83F1\u5F62",
  "\u79FB <\u8282\u70B9> \u5230 x,y   \uFF5C \u6E05\u7A7A \uFF5C \u64A4\u9500 \uFF5C \u91CD\u505A \uFF5C \u793A\u4F8B"
].join("\n");
var VALID_SHAPES = ["terminator", "process", "decision", "data", "document", "predefined", "preparation", "manual", "note", "database", "connector"];
function parseGenDiagram(raw) {
  const m = raw.match(/\{[\s\S]*\}/);
  if (!m) throw new Error("\u5185\u5BB9\u4E0D\u542BJSON");
  const o = JSON.parse(m[0]);
  const d = o.diagram || o;
  const nodesIn = Array.isArray(d.nodes) ? d.nodes : [];
  const edgesIn = Array.isArray(d.edges) ? d.edges : [];
  if (!nodesIn.length) throw new Error("nodes\u4E3A\u7A7A");
  const nodes = nodesIn.map((n, i) => {
    let sh = String(n.shape || "process");
    if (!VALID_SHAPES.includes(sh)) sh = shapeOf(sh) || "process";
    return { id: String(n.id || `N${i + 1}`), shape: sh, text: String(n.text || n.id || "\u8282\u70B9"), x: typeof n.x === "number" ? n.x : void 0, y: typeof n.y === "number" ? n.y : void 0 };
  });
  const idSet = new Set(nodes.map((n) => n.id));
  const edges = [];
  for (const e of edgesIn) {
    const f = String(e.from || ""), t = String(e.to || "");
    if (!idSet.has(f) || !idSet.has(t) || f === t) continue;
    if (edges.some((x) => x.from === f && x.to === t)) continue;
    edges.push({ from: f, to: t, label: String(e.label || ""), style: e.style === "poly" ? "poly" : "straight" });
  }
  return { title: String(d.title || "AI\u751F\u6210\u6D41\u7A0B\u56FE"), nodes, edges };
}
function layoutComplete(nodes, edges, cx = 340) {
  const indeg = new Map(nodes.map((n) => [n.id, 0]));
  for (const e of edges) if (indeg.has(e.to)) indeg.set(e.to, (indeg.get(e.to) || 0) + 1);
  const next = /* @__PURE__ */ new Map();
  for (const e of edges) {
    if (!next.has(e.from)) next.set(e.from, []);
    next.get(e.from).push(e.to);
  }
  const depth = /* @__PURE__ */ new Map();
  const queue = nodes.filter((n) => (indeg.get(n.id) || 0) === 0).map((n) => n.id);
  queue.forEach((id) => depth.set(id, 0));
  let head = 0;
  const listed = nodes.map((n) => n.id);
  if (!queue.length && listed.length) {
    queue.push(listed[0]);
    depth.set(listed[0], 0);
  }
  while (head < queue.length) {
    const cur = queue[head++];
    const d = depth.get(cur) || 0;
    for (const nx of next.get(cur) || []) if (!depth.has(nx)) {
      depth.set(nx, d + 1);
      queue.push(nx);
    }
  }
  for (const id of listed) if (!depth.has(id)) depth.set(id, Math.max(0, ...[...depth.values()]) + 1);
  const byDepth = /* @__PURE__ */ new Map();
  for (const n of nodes) {
    const d = depth.get(n.id) || 0;
    if (!byDepth.has(d)) byDepth.set(d, []);
    byDepth.get(d).push(n.id);
  }
  const pos = {};
  for (const [d, ids] of byDepth) {
    const w = 186;
    ids.forEach((id, i) => {
      pos[id] = { x: cx + (i - (ids.length - 1) / 2) * w, y: 36 + d * 116 };
    });
  }
  for (const n of nodes) if (typeof n.x === "number" && typeof n.y === "number") pos[n.id] = { x: n.x, y: n.y };
  return pos;
}
var CLI_VERB = /^(\/|help$)|^(加|添加|新增|画一个|连|连接|连线|删|删除|移除|去掉|移|移动|改|修改|清空|撤销|重做|示例)/;
function isAgentIntent(t) {
  const x = t.trim();
  if (x.startsWith("{")) return false;
  if (x.startsWith("/")) return false;
  if (/(流程图|流程|架构图|示意图|拓扑图|思维导图|哪些|什么|怎么|为什么|如何)/.test(x)) return true;
  if (CLI_VERB.test(x)) return false;
  return true;
}
function agentProtocol() {
  return [
    '\u3010\u4F60\u662F"\u6570\u636E\u5DE5\u4F5C\u53F0\xB7\u4EFB\u52A1\u4E2D\u5FC3"\u753B\u5E03AI\uFF0C\u6B63\u5728\u4E0E\u7528\u6237\u5BF9\u8BDD\u6210\u56FE\u3002\u534F\u8BAE\uFF1A\u3011',
    '1) \u6BCF\u8F6E\u56DE\u590D\u524D\uFF0C\u5148\u628A\u7ED9\u7528\u6237\u7684\u8BDD\u5199\u5165\u5DE5\u4F5C\u533A\u6587\u4EF6 apps/data-gov-platform/\u793A\u4F8B\u56FE/\u753B\u5E03\u5BF9\u8BDD.fdraw.json\uFF08\u8986\u76D6\uFF0CUTF-8\uFF0C\u4E25\u683CJSON\uFF1A{"reply":"\u7ED9\u7528\u6237\u7684\u8BDD(\u53E3\u8BED\u77ED\u53E5)","status":"thinking|done","diagramReady":false,"ts":"ISO\u65F6\u95F4\u6233"}\uFF09\u2014\u2014\u5148\u5199\u6587\u4EF6\u518D\u5728\u5BF9\u8BDD\u91CC\u8BF4\u540C\u6837\u5185\u5BB9\u3002',
    '2) \u9700\u6C42\u4E0D\u6E05\u695A\u5C31\u8FFD\u95EE\uFF08\u4E00\u6B21\u6700\u591A2\u95EE\uFF0C\u53E3\u8BED\u5316\uFF09\uFF1B\u641E\u6E05\u695A\u540E\u751F\u6210\u5B8C\u6574\u6D41\u7A0B\u56FE\u5E76\u5199\u5165 apps/data-gov-platform/\u793A\u4F8B\u56FE/\u753B\u5E03\u540C\u6B65.fdraw.json\uFF08\u8986\u76D6\uFF0C\u683C\u5F0F {"title":"...","nodes":[{"id":"N1","shape":"process","text":"..."}],"edges":[{"from":"N1","to":"N2","label":"..."}]}\uFF1Bshape\u2208terminator/process/decision/data/document/predefined/preparation/manual/database/note\uFF1B\u5206\u652F\u8BED\u4E49\u7528decision+edge.label\uFF1B\u5750\u6807\u7701\u7565\u7531\u753B\u5E03\u81EA\u52A8\u5E03\u5C40\uFF09\uFF0C\u5199\u5B8C\u628A\u5BF9\u8BDD\u6587\u4EF6\u66F4\u65B0\u4E3A diagramReady:true \u5E76\u544A\u8BC9\u7528\u6237"\u5DF2\u4E0A\u753B\u5E03"\u3002',
    "3) \u7528\u6237\u540E\u7EED\u5FAE\u8C03\u8BC9\u6C42\uFF08\u52A0\u8282\u70B9/\u6539\u5B57/\u8FDE\u7EBF\uFF09\u4E5F\u7531\u4F60\u6539\u540C\u6B65\u6587\u4EF6\u91CD\u53D1\u6574\u56FE\u3002",
    "4) \u5168\u7A0B\u4E2D\u6587\u3001\u7B80\u77ED\u3001\u4E0D\u8BB8\u8F93\u51FA\u4EE3\u7801\u7ED9\u7528\u6237\u3002"
  ].join("\n");
}

// src/views/FlowDraw.tsx
import { Fragment as Fragment2, jsx as jsx6, jsxs as jsxs6 } from "react/jsx-runtime";
var SHAPES = [
  { id: "terminator", label: "\u5F00\u59CB/\u7ED3\u675F", w: 110, h: 44, fill: "#ecfdf5", stroke: "#6ee7b7" },
  { id: "process", label: "\u6D41\u7A0B", w: 130, h: 60, fill: "#ffffff", stroke: "#64748b" },
  { id: "decision", label: "\u5224\u5B9A", w: 120, h: 76, fill: "#fffbeb", stroke: "#f59e0b" },
  { id: "data", label: "\u6570\u636E", w: 130, h: 58, fill: "#f0f9ff", stroke: "#38bdf8" },
  { id: "document", label: "\u6587\u6863", w: 130, h: 64, fill: "#fefce8", stroke: "#eab308" },
  { id: "predefined", label: "\u9884\u5B9A\u4E49\u6D41\u7A0B", w: 134, h: 60, fill: "#f8fafc", stroke: "#94a3b8" },
  { id: "preparation", label: "\u51C6\u5907", w: 130, h: 62, fill: "#fdf2f8", stroke: "#ec4899" },
  { id: "manual", label: "\u624B\u52A8\u8F93\u5165", w: 130, h: 58, fill: "#f0fdf4", stroke: "#4ade80" },
  { id: "database", label: "\u6570\u636E\u5E93", w: 110, h: 74, fill: "#eef2ff", stroke: "#818cf8" },
  { id: "note", label: "\u6CE8\u91CA", w: 130, h: 60, fill: "#fef9c3", stroke: "#eab308" },
  { id: "connector", label: "\u8FDE\u63A5\u70B9", w: 44, h: 44, fill: "#eef2ff", stroke: "#818cf8", fs: 10 }
];
var SHAPE_MAP = Object.fromEntries(SHAPES.map((s) => [s.id, s]));
var seq = 1;
var nid = (p) => `${p}${Date.now().toString(36).slice(-4)}${seq++}`;
function newDiagram() {
  return { title: "\u672A\u547D\u540D\u6D41\u7A0B\u56FE", nodes: [], edges: [] };
}
var SAMPLE_DIAGRAM = {
  "title": "\u9020\u5BFC\u5F39\u6D41\u7A0B\u56FE",
  "nodes": [
    {
      "id": "N1",
      "shape": "terminator",
      "x": 341,
      "y": 30,
      "w": 110,
      "h": 44,
      "text": "\u5F00\u59CB",
      "fill": "#ecfdf5",
      "stroke": "#6ee7b7",
      "fontSize": 12
    },
    {
      "id": "N2",
      "shape": "process",
      "x": 330,
      "y": 108,
      "w": 132,
      "h": 58,
      "text": "\u9700\u6C42\u8BBA\u8BC1\n(\u4F5C\u6218\u9700\u6C42)",
      "fill": "#ffffff",
      "stroke": "#64748b",
      "fontSize": 12
    },
    {
      "id": "N3",
      "shape": "process",
      "x": 330,
      "y": 196,
      "w": 132,
      "h": 58,
      "text": "\u65B9\u6848\u8BBE\u8BA1\n(\u603B\u4F53/\u5F39\u9053/\u7ED3\u6784)",
      "fill": "#ffffff",
      "stroke": "#64748b",
      "fontSize": 12
    },
    {
      "id": "N4",
      "shape": "decision",
      "x": 334,
      "y": 284,
      "w": 124,
      "h": 76,
      "text": "\u6280\u672F\u8BC4\u5BA1\n\u901A\u8FC7?",
      "fill": "#fffbeb",
      "stroke": "#f59e0b",
      "fontSize": 12
    },
    {
      "id": "N5",
      "shape": "process",
      "x": 330,
      "y": 398,
      "w": 132,
      "h": 58,
      "text": "\u96F6\u90E8\u4EF6\u91C7\u8D2D\n(\u53D1\u52A8\u673A/\u5236\u5BFC/\u6218\u6597\u90E8)",
      "fill": "#ffffff",
      "stroke": "#64748b",
      "fontSize": 12
    },
    {
      "id": "N6",
      "shape": "process",
      "x": 330,
      "y": 486,
      "w": 132,
      "h": 58,
      "text": "\u90E8\u4EF6\u5236\u9020\n\u4E0E\u52A0\u5DE5",
      "fill": "#ffffff",
      "stroke": "#64748b",
      "fontSize": 12
    },
    {
      "id": "N7",
      "shape": "decision",
      "x": 334,
      "y": 574,
      "w": 124,
      "h": 76,
      "text": "\u6765\u6599\u68C0\u9A8C\n\u5408\u683C?",
      "fill": "#fffbeb",
      "stroke": "#f59e0b",
      "fontSize": 12
    },
    {
      "id": "N8",
      "shape": "process",
      "x": 330,
      "y": 696,
      "w": 132,
      "h": 58,
      "text": "\u603B\u88C5\u96C6\u6210",
      "fill": "#ffffff",
      "stroke": "#64748b",
      "fontSize": 12
    },
    {
      "id": "N9",
      "shape": "process",
      "x": 330,
      "y": 784,
      "w": 132,
      "h": 58,
      "text": "\u5730\u9762\u6D4B\u8BD5\n(\u7535\u6C14/\u73AF\u5883)",
      "fill": "#ffffff",
      "stroke": "#64748b",
      "fontSize": 12
    },
    {
      "id": "N10",
      "shape": "decision",
      "x": 334,
      "y": 872,
      "w": 124,
      "h": 76,
      "text": "\u8BD5\u98DE\u9A8C\u8BC1\n\u901A\u8FC7?",
      "fill": "#fffbeb",
      "stroke": "#f59e0b",
      "fontSize": 12
    },
    {
      "id": "N11",
      "shape": "process",
      "x": 560,
      "y": 884,
      "w": 132,
      "h": 58,
      "text": "\u8FD4\u5DE5\u68C0\u4FEE",
      "fill": "#ffffff",
      "stroke": "#64748b",
      "fontSize": 12
    },
    {
      "id": "N12",
      "shape": "process",
      "x": 330,
      "y": 1006,
      "w": 132,
      "h": 58,
      "text": "\u8D28\u91CF\u9A8C\u6536\n(\u519B\u4EE3\u8868)",
      "fill": "#ffffff",
      "stroke": "#64748b",
      "fontSize": 12
    },
    {
      "id": "N13",
      "shape": "terminator",
      "x": 341,
      "y": 1100,
      "w": 110,
      "h": 44,
      "text": "\u4EA4\u4ED8\u5217\u88C5",
      "fill": "#ecfdf5",
      "stroke": "#6ee7b7",
      "fontSize": 12
    },
    {
      "id": "N14",
      "shape": "note",
      "x": 540,
      "y": 120,
      "w": 150,
      "h": 56,
      "text": "\u6CE8\uFF1A\u8BC4\u5BA1/\u68C0\u9A8C\u8282\u70B9\u987B\n\u53CC\u7B7E\u786E\u8BA4\uFF08\u8BBE\u8BA1+\u8D28\u91CF\uFF09",
      "fill": "#fef9c3",
      "stroke": "#eab308",
      "fontSize": 12
    }
  ],
  "edges": [
    {
      "id": "E1",
      "from": "N1",
      "to": "N2",
      "label": "",
      "style": "straight",
      "color": "#94a3b8"
    },
    {
      "id": "E2",
      "from": "N2",
      "to": "N3",
      "label": "",
      "style": "straight",
      "color": "#94a3b8"
    },
    {
      "id": "E3",
      "from": "N3",
      "to": "N4",
      "label": "",
      "style": "straight",
      "color": "#94a3b8"
    },
    {
      "id": "E4",
      "from": "N4",
      "to": "N5",
      "label": "\u901A\u8FC7",
      "style": "straight",
      "color": "#94a3b8"
    },
    {
      "id": "E5",
      "from": "N5",
      "to": "N6",
      "label": "",
      "style": "straight",
      "color": "#94a3b8"
    },
    {
      "id": "E6",
      "from": "N6",
      "to": "N7",
      "label": "",
      "style": "straight",
      "color": "#94a3b8"
    },
    {
      "id": "E7",
      "from": "N7",
      "to": "N8",
      "label": "\u5408\u683C",
      "style": "straight",
      "color": "#94a3b8"
    },
    {
      "id": "E8",
      "from": "N8",
      "to": "N9",
      "label": "",
      "style": "straight",
      "color": "#94a3b8"
    },
    {
      "id": "E9",
      "from": "N9",
      "to": "N10",
      "label": "",
      "style": "straight",
      "color": "#94a3b8"
    },
    {
      "id": "E10",
      "from": "N10",
      "to": "N12",
      "label": "\u901A\u8FC7",
      "style": "straight",
      "color": "#94a3b8"
    },
    {
      "id": "E11",
      "from": "N12",
      "to": "N13",
      "label": "",
      "style": "straight",
      "color": "#94a3b8"
    },
    {
      "id": "E12",
      "from": "N4",
      "to": "N3",
      "label": "\u4E0D\u901A\u8FC7\xB7\u4FEE\u6539\u8BBE\u8BA1",
      "style": "poly",
      "color": "#94a3b8"
    },
    {
      "id": "E13",
      "from": "N7",
      "to": "N5",
      "label": "\u4E0D\u5408\u683C\xB7\u9000\u56DE",
      "style": "poly",
      "color": "#94a3b8"
    },
    {
      "id": "E14",
      "from": "N10",
      "to": "N11",
      "label": "\u4E0D\u901A\u8FC7",
      "style": "poly",
      "color": "#94a3b8"
    },
    {
      "id": "E15",
      "from": "N11",
      "to": "N8",
      "label": "\u4FEE\u590D\u540E\u91CD\u603B\u88C5",
      "style": "poly",
      "color": "#94a3b8"
    }
  ]
};
function ShapeBody(props) {
  const { n } = props;
  const { w, h, fill, stroke } = n;
  const common = { fill, stroke, strokeWidth: 1.4 };
  switch (n.shape) {
    case "terminator":
      return /* @__PURE__ */ jsx6("rect", { width: w, height: h, rx: h / 2, ...common });
    case "decision":
      return /* @__PURE__ */ jsx6("polygon", { points: `${w / 2},0 ${w},${h / 2} ${w / 2},${h} 0,${h / 2}`, ...common });
    case "data":
      return /* @__PURE__ */ jsx6("polygon", { points: `14,0 ${w},0 ${w - 14},${h} 0,${h}`, ...common });
    case "document":
      return /* @__PURE__ */ jsx6("path", { d: `M0,0 H${w} V${h - 10} Q${w * 0.75},${h - 22} ${w / 2},${h - 10} T0,${h - 10} Z`, ...common });
    case "predefined":
      return /* @__PURE__ */ jsxs6("g", { children: [
        /* @__PURE__ */ jsx6("rect", { width: w, height: h, ...common }),
        /* @__PURE__ */ jsx6("line", { x1: 14, y1: 0, x2: 14, y2: h, stroke, strokeWidth: 1.2 }),
        /* @__PURE__ */ jsx6("line", { x1: w - 14, y1: 0, x2: w - 14, y2: h, stroke, strokeWidth: 1.2 })
      ] });
    case "preparation":
      return /* @__PURE__ */ jsx6("polygon", { points: `22,0 ${w - 22},0 ${w},${h / 2} ${w - 22},${h} 22,${h} 0,${h / 2}`, ...common });
    case "manual":
      return /* @__PURE__ */ jsx6("polygon", { points: `0,14 ${w},0 ${w},${h} 0,${h}`, ...common });
    case "database":
      return /* @__PURE__ */ jsxs6("g", { children: [
        /* @__PURE__ */ jsx6("path", { d: `M0,12 A${w / 2},12 0 0 1 ${w},12 V${h - 12} A${w / 2},12 0 0 1 0,${h - 12} Z`, ...common }),
        /* @__PURE__ */ jsx6("ellipse", { cx: w / 2, cy: 12, rx: w / 2, ry: 12, fill, stroke, strokeWidth: 1.4 })
      ] });
    case "note":
      return /* @__PURE__ */ jsx6("rect", { width: w, height: h, rx: 4, ...common, strokeDasharray: "5 3" });
    case "connector":
      return /* @__PURE__ */ jsx6("ellipse", { cx: w / 2, cy: h / 2, rx: w / 2, ry: h / 2, ...common });
    default:
      return /* @__PURE__ */ jsx6("rect", { width: w, height: h, rx: 2, ...common });
  }
}
function textLines(n) {
  const max = Math.max(4, Math.floor(n.w / (n.fontSize + 2)));
  const out = [];
  let cur = "";
  for (const ch of n.text || "") {
    cur += ch;
    if (cur.length >= max) {
      out.push(cur);
      cur = "";
    }
  }
  if (cur) out.push(cur);
  return out.slice(0, 4);
}
function ShapeText(props) {
  const { n } = props;
  const fs = n.fontSize || 12;
  const lines = textLines(n);
  const y0 = n.h / 2 - (lines.length - 1) * fs / 2 + fs * 0.36;
  return /* @__PURE__ */ jsx6("g", { pointerEvents: "none", children: lines.map((ln, i) => /* @__PURE__ */ jsx6("text", { x: n.w / 2, y: y0 + i * fs, textAnchor: "middle", fontSize: fs, fill: "#0f172a", children: ln }, i)) });
}
function FlowDraw({ workspaceId }) {
  const KEY2 = `dgp-diagram-${workspaceId || "default"}`;
  const [d, setD] = useState6(newDiagram());
  const [sel, setSel] = useState6({ nodes: [], edges: [] });
  const [zoom, setZoom] = useState6(1);
  const [pan, setPan] = useState6({ x: 24, y: 18 });
  const [grid, setGrid] = useState6(true);
  const [hoverId, setHoverId] = useState6(null);
  const [editing, setEditing] = useState6(null);
  const [menu, setMenu] = useState6(null);
  const svgRef = useRef(null);
  const wrapRef = useRef(null);
  const docRef = useRef(d);
  const undoRef = useRef([]);
  const redoRef = useRef([]);
  const clipRef = useRef(null);
  const [, force] = useState6(0);
  const rerender = () => force((x) => x + 1);
  const dragRef = useRef(null);
  const panRef = useRef(null);
  const linkRef = useRef(null);
  const [linkGhost, setLinkGhost] = useState6(null);
  const marqRef = useRef(null);
  const [marq, setMarq] = useState6(null);
  useEffect3(() => {
    try {
      const raw = localStorage.getItem(KEY2);
      if (raw) setD(docRef.current = JSON.parse(raw));
      else {
        docRef.current = JSON.parse(JSON.stringify(SAMPLE_DIAGRAM));
        setD({ ...docRef.current });
        persist();
      }
    } catch {
    }
  }, [KEY2]);
  const persist = () => {
    try {
      localStorage.setItem(KEY2, JSON.stringify(docRef.current));
    } catch {
    }
  };
  const commit = (snapshot = true) => {
    if (snapshot) {
      undoRef.current.push(JSON.stringify(docRef.current));
      if (undoRef.current.length > 40) undoRef.current.shift();
      redoRef.current = [];
    }
    persist();
    rerender();
  };
  const setDoc = (fn, snapshot = true) => {
    fn(docRef.current);
    setD({ ...docRef.current });
    commit(snapshot);
  };
  const svgPt = (e) => {
    const r2 = svgRef.current.getBoundingClientRect();
    return { x: (e.clientX - r2.left - pan.x) / zoom, y: (e.clientY - r2.top - pan.y) / zoom };
  };
  const node = (id) => docRef.current.nodes.find((n) => n.id === id);
  const selNodes = () => docRef.current.nodes.filter((n) => sel.nodes.includes(n.id));
  const isSel = (id) => sel.nodes.includes(id);
  const toggleSel = (id, additive) => {
    setSel((s) => {
      const has = s.nodes.includes(id);
      const nodes = additive ? has ? s.nodes.filter((x) => x !== id) : [...s.nodes, id] : has && s.nodes.length === 1 ? [id] : [id];
      return { nodes, edges: additive ? s.edges : [] };
    });
  };
  const addShape = (shape, at) => {
    const def = SHAPE_MAP[shape];
    const n = {
      id: nid("N"),
      shape,
      x: at ? at.x : 90 + Math.random() * 120,
      y: at ? at.y : 70 + Math.random() * 90,
      w: def.w,
      h: def.h,
      text: def.label,
      fill: def.fill,
      stroke: def.stroke,
      fontSize: def.fs || 12
    };
    setDoc((doc) => {
      doc.nodes.push(n);
    });
    setSel({ nodes: [n.id], edges: [] });
  };
  const delSel = () => {
    setDoc((doc) => {
      doc.nodes = doc.nodes.filter((n) => !sel.nodes.includes(n.id));
      doc.edges = doc.edges.filter((e) => !sel.edges.includes(e.id) && !sel.nodes.includes(e.from) && !sel.nodes.includes(e.to));
    });
    setSel({ nodes: [], edges: [] });
  };
  const dupSel = () => {
    const olds = selNodes();
    if (!olds.length) return;
    const map = /* @__PURE__ */ new Map();
    const news = olds.map((n) => {
      const id = nid("N");
      map.set(n.id, id);
      return { ...n, id, x: n.x + 24, y: n.y + 24 };
    });
    const es = docRef.current.edges.filter((e) => map.has(e.from) && map.has(e.to)).map((e) => ({ ...e, id: nid("E"), from: map.get(e.from), to: map.get(e.to) }));
    setDoc((doc) => {
      doc.nodes.push(...news);
      doc.edges.push(...es);
    });
    setSel({ nodes: news.map((n) => n.id), edges: [] });
  };
  const copySel = () => {
    clipRef.current = { nodes: JSON.parse(JSON.stringify(selNodes())), edges: JSON.parse(JSON.stringify(docRef.current.edges.filter((e) => isSel(e.from) && isSel(e.to)))) };
  };
  const paste = () => {
    const c = clipRef.current;
    if (!c) return;
    const map = /* @__PURE__ */ new Map();
    const news = c.nodes.map((n) => {
      const id = nid("N");
      map.set(n.id, id);
      return { ...n, id, x: n.x + 30, y: n.y + 30 };
    });
    const es = c.edges.map((e) => ({ ...e, id: nid("E"), from: map.get(e.from), to: map.get(e.to) }));
    setDoc((doc) => {
      doc.nodes.push(...news);
      doc.edges.push(...es);
    });
    setSel({ nodes: news.map((n) => n.id), edges: [] });
  };
  const addEdge = (from, to) => {
    if (from === to || docRef.current.edges.some((e) => e.from === from && e.to === to)) return;
    setDoc((doc) => {
      doc.edges.push({ id: nid("E"), from, to, label: "", style: "straight", color: "#94a3b8" });
    });
  };
  const undo = () => {
    const prev = undoRef.current.pop();
    if (!prev) return;
    redoRef.current.push(JSON.stringify(docRef.current));
    docRef.current = JSON.parse(prev);
    setD({ ...docRef.current });
    persist();
    rerender();
  };
  const redo = () => {
    const next = redoRef.current.pop();
    if (!next) return;
    undoRef.current.push(JSON.stringify(docRef.current));
    docRef.current = JSON.parse(next);
    setD({ ...docRef.current });
    persist();
    rerender();
  };
  const zoomBy = (f) => setZoom((z) => Math.min(2.5, Math.max(0.35, Math.round(z * f * 100) / 100)));
  const fit = () => {
    const ns = docRef.current.nodes;
    if (!ns.length) return;
    const x0 = Math.min(...ns.map((n) => n.x)) - 50, y0 = Math.min(...ns.map((n) => n.y)) - 40;
    const x1 = Math.max(...ns.map((n) => n.x + n.w)) + 50, y1 = Math.max(...ns.map((n) => n.y + n.h)) + 40;
    const r2 = wrapRef.current.getBoundingClientRect();
    const z = Math.min(1.5, Math.max(0.35, Math.min((r2.width - 16) / (x1 - x0), (r2.height - 16) / (y1 - y0))));
    setZoom(Math.round(z * 100) / 100);
    setPan({ x: 8 - x0 * z, y: 8 - y0 * z });
  };
  const clearAll = () => {
    if (docRef.current.nodes.length && confirm("\u6E05\u7A7A\u753B\u677F\uFF1F")) {
      setDoc((doc) => {
        doc.nodes = [];
        doc.edges = [];
      });
      setSel({ nodes: [], edges: [] });
    }
  };
  const align = (mode) => {
    const ns = selNodes();
    if (ns.length < 2) return;
    const x0 = Math.min(...ns.map((n) => n.x)), y0 = Math.min(...ns.map((n) => n.y));
    const w0 = ns[0].w, h0 = ns[0].h;
    setDoc((doc) => {
      for (const n of doc.nodes) if (sel.nodes.includes(n.id)) {
        if (mode === "l") n.x = x0;
        if (mode === "t") n.y = y0;
        if (mode === "sameW") n.w = w0;
        if (mode === "sameH") n.h = h0;
      }
    });
  };
  const exportSVG = () => {
    const ns = docRef.current.nodes;
    const x0 = Math.min(...ns.map((n) => n.x), 0) - 40, y0 = Math.min(...ns.map((n) => n.y), 0) - 40;
    const x1 = Math.max(...ns.map((n) => n.x + n.w), 400) + 40, y1 = Math.max(...ns.map((n) => n.y + n.h), 300) + 40;
    const inner = svgRef.current.querySelector("g[data-world]").outerHTML;
    const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${x0} ${y0} ${x1 - x0} ${y1 - y0}" width="${x1 - x0}" height="${y1 - y0}"><rect x="${x0}" y="${y0}" width="${x1 - x0}" height="${y1 - y0}" fill="#fff"/><g>${inner.replace(/ stroke-dasharray="3 3"/g, "")}</g></svg>`;
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([svg], { type: "image/svg+xml" }));
    a.download = `${docRef.current.title || "flow"}.svg`;
    a.click();
  };
  const exportJSON = () => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([JSON.stringify(docRef.current, null, 2)], { type: "application/json" }));
    a.download = `${docRef.current.title || "flow"}.fdraw.json`;
    a.click();
  };
  const importJSON = (f) => {
    const rd = new FileReader();
    rd.onload = () => {
      try {
        const doc = JSON.parse(String(rd.result));
        if (!Array.isArray(doc.nodes)) throw new Error("\u4E0D\u662F\u753B\u677FJSON");
        docRef.current = { title: doc.title || "\u5BFC\u5165\u6D41\u7A0B\u56FE", nodes: doc.nodes, edges: doc.edges || [] };
        setD({ ...docRef.current });
        commit();
      } catch (e) {
        alert(`\u5BFC\u5165\u5931\u8D25: ${e.message}`);
      }
    };
    rd.readAsText(f);
  };
  const box = (n) => ({ x: n.x, y: n.y, w: n.w, h: n.h, cx: n.x + n.w / 2, cy: n.y + n.h / 2 });
  const anchorPt = (b, t) => {
    const dx = t.cx - b.cx, dy = t.cy - b.cy;
    if (Math.abs(dx) * b.h > Math.abs(dy) * b.w) return { x: dx > 0 ? b.x + b.w : b.x, y: b.cy };
    return { x: b.cx, y: dy > 0 ? b.y + b.h : b.y };
  };
  const edgePath = (e) => {
    const a = node(e.from), b = node(e.to);
    if (!a || !b) return null;
    const ba = box(a), bb = box(b);
    const p1 = anchorPt(ba, bb), p2 = anchorPt(bb, ba);
    if (e.style === "straight") return { p1, p2, d: `M${p1.x},${p1.y} L${p2.x},${p2.y}` };
    const midX = (p1.x + p2.x) / 2;
    return { p1, p2, d: `M${p1.x},${p1.y} L${midX},${p1.y} L${midX},${p2.y} L${p2.x},${p2.y}` };
  };
  useEffect3(() => {
    const onKey = (ev) => {
      const tag = ev.target?.tagName;
      if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
      const meta = ev.ctrlKey || ev.metaKey;
      if (meta && ev.key.toLowerCase() === "z" && !ev.shiftKey) {
        ev.preventDefault();
        undo();
      } else if (meta && (ev.key.toLowerCase() === "y" || ev.shiftKey && ev.key.toLowerCase() === "z")) {
        ev.preventDefault();
        redo();
      } else if (meta && ev.key.toLowerCase() === "d") {
        ev.preventDefault();
        dupSel();
      } else if (meta && ev.key.toLowerCase() === "c") {
        ev.preventDefault();
        copySel();
      } else if (meta && ev.key.toLowerCase() === "v") {
        ev.preventDefault();
        paste();
      } else if (meta && ev.key.toLowerCase() === "a") {
        ev.preventDefault();
        setSel({ nodes: docRef.current.nodes.map((n) => n.id), edges: [] });
      } else if (ev.key === "Delete" || ev.key === "Backspace") {
        if (sel.nodes.length || sel.edges.length) {
          ev.preventDefault();
          delSel();
        }
      } else if (ev.key === "Escape") {
        setSel({ nodes: [], edges: [] });
        setMenu(null);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  });
  const onWheel = (e) => {
    e.preventDefault();
    const r2 = svgRef.current.getBoundingClientRect();
    const z = Math.min(2.5, Math.max(0.35, zoom * (e.deltaY < 0 ? 1.1 : 0.9)));
    const mx = e.clientX - r2.left, my = e.clientY - r2.top;
    setPan((p) => ({ x: mx - (mx - p.x) * (z / zoom), y: my - (my - p.y) * (z / zoom) }));
    setZoom(Math.round(z * 100) / 100);
  };
  const snap = (v) => grid ? Math.round(v / 16) * 16 : Math.round(v);
  const onMove = (e) => {
    const p = svgPt(e);
    if (dragRef.current) {
      const nx = snap(p.x - dragRef.current.ox), ny = snap(p.y - dragRef.current.oy);
      const first = dragRef.current.moved[0];
      const dx = nx - first.x, dy = ny - first.y;
      for (const m of dragRef.current.moved) {
        const n = node(m.id);
        if (n) {
          n.x = m.x + dx;
          n.y = m.y + dy;
        }
      }
      rerender();
    } else if (linkRef.current) {
      linkRef.current = { ...linkRef.current, x: p.x, y: p.y };
      const a = box(node(linkRef.current.from));
      setLinkGhost({ x1: anchorPt(a, { cx: p.x, cy: p.y }).x, y1: anchorPt(a, { cx: p.x, cy: p.y }).y, x2: p.x, y2: p.y });
    } else if (panRef.current) {
      setPan({ x: panRef.current.x + (e.clientX - panRef.current.px), y: panRef.current.y + (e.clientY - panRef.current.py) });
    } else if (marqRef.current) {
      setMarq({ x: Math.min(marqRef.current.x0, p.x), y: Math.min(marqRef.current.y0, p.y), w: Math.abs(p.x - marqRef.current.x0), h: Math.abs(p.y - marqRef.current.y0) });
    }
  };
  const onUp = (e) => {
    if (dragRef.current) {
      dragRef.current = null;
      commit();
    }
    panRef.current = null;
    if (linkRef.current) {
      const el = e.target.closest?.("[data-nid]");
      const to = el?.getAttribute("data-nid");
      if (to) addEdge(linkRef.current.from, to);
      linkRef.current = null;
      setLinkGhost(null);
    }
    if (marqRef.current) {
      const m = marq;
      if (m && (m.w > 6 || m.h > 6)) {
        const hit = docRef.current.nodes.filter((n) => n.x < m.x + m.w && n.x + n.w > m.x && n.y < m.y + m.h && n.y + n.h > m.y);
        setSel({ nodes: hit.map((n) => n.id), edges: [] });
      }
      marqRef.current = null;
      setMarq(null);
    }
  };
  const applyEdit = () => {
    if (!editing) return;
    setDoc((doc) => {
      if (editing.kind === "node") {
        const n = doc.nodes.find((x) => x.id === editing.id);
        if (n) n.text = editing.value;
      } else {
        const ed = doc.edges.find((x) => x.id === editing.id);
        if (ed) ed.label = editing.value;
      }
    }, false);
    setEditing(null);
  };
  const menuBtn = (label, fn, hint) => /* @__PURE__ */ jsx6("button", { className: platform_default.fdMenuItem, onClick: () => {
    fn();
    setMenu(null);
  }, title: hint, children: label });
  const one = selNodes().length === 1 ? selNodes()[0] : null;
  const oneEdge = sel.edges.length === 1 ? docRef.current.edges.find((e) => e.id === sel.edges[0]) : void 0;
  const resolveNode = (token) => {
    const doc = docRef.current;
    const byId = doc.nodes.find((n) => n.id === token);
    if (byId) return byId;
    const t = token.replace(/["'\u201c\u201d]/g, "").trim();
    if (!t) return null;
    return doc.nodes.find((n) => (n.text || "").includes(t)) || null;
  };
  const applyCmds = (cmds) => {
    const out = [];
    let changed = false;
    const touch = () => {
      if (!changed) {
        changed = true;
        undoRef.current.push(JSON.stringify(docRef.current));
        if (undoRef.current.length > 40) undoRef.current.shift();
        redoRef.current = [];
      }
    };
    for (const c of cmds) {
      switch (c.op) {
        case "add": {
          touch();
          const def = SHAPES.find((x) => x.id === c.shape);
          const last = docRef.current.nodes[docRef.current.nodes.length - 1];
          const n = { id: nid("N"), shape: c.shape, x: c.x ?? (last ? last.x + 176 : 90), y: c.y ?? (last ? last.y + 112 : 70), w: def.w, h: def.h, text: c.text, fill: def.fill, stroke: def.stroke, fontSize: def.fs || 12 };
          docRef.current.nodes.push(n);
          out.push(`+ ${n.id} ${def.label}\u300C${c.text}\u300D@${Math.round(n.x)},${Math.round(n.y)}`);
          break;
        }
        case "connect": {
          const a = resolveNode(c.from), b = resolveNode(c.to);
          if (!a || !b) {
            out.push(`\u26A0 \u8FDE\u7EBF\u8DF3\u8FC7\uFF1A\u627E\u4E0D\u5230\u300C${!a ? c.from : c.to}\u300D`);
            break;
          }
          if (docRef.current.edges.some((e2) => e2.from === a.id && e2.to === b.id)) {
            out.push(`\xB7 ${a.id}\u2192${b.id} \u5DF2\u5B58\u5728`);
            break;
          }
          touch();
          const e = { id: nid("E"), from: a.id, to: b.id, label: c.label || "", style: c.style || "straight", color: "#94a3b8" };
          docRef.current.edges.push(e);
          out.push(`+ ${e.id} ${a.id}\u2192${b.id}${c.label ? ` \u6807\u7B7E\u300C${c.label}\u300D` : ""}${c.style === "poly" ? " \u6298\u7EBF" : ""}`);
          break;
        }
        case "text": {
          const n = resolveNode(c.id);
          if (!n) {
            out.push(`\u26A0 \u627E\u4E0D\u5230\u300C${c.id}\u300D`);
            break;
          }
          touch();
          n.text = c.text;
          out.push(`~ ${n.id} \u6587\u5B57\u2192\u300C${c.text}\u300D`);
          break;
        }
        case "move": {
          const n = resolveNode(c.id);
          if (!n) {
            out.push(`\u26A0 \u627E\u4E0D\u5230\u300C${c.id}\u300D`);
            break;
          }
          touch();
          n.x = c.x;
          n.y = c.y;
          out.push(`~ ${n.id} \u79FB\u5230 ${c.x},${c.y}`);
          break;
        }
        case "style": {
          const n = resolveNode(c.id);
          if (!n) {
            out.push(`\u26A0 \u627E\u4E0D\u5230\u300C${c.id}\u300D`);
            break;
          }
          touch();
          if (c.fill) n.fill = c.fill;
          if (c.stroke) n.stroke = c.stroke;
          if (c.fontSize) n.fontSize = c.fontSize;
          if (c.w) n.w = c.w;
          if (c.h) n.h = c.h;
          if (c.shape) {
            const def = SHAPES.find((x) => x.id === c.shape);
            n.shape = c.shape;
            if (!c.w) n.w = def.w;
            if (!c.h) n.h = def.h;
          }
          out.push(`~ ${n.id} \u6837\u5F0F\u66F4\u65B0`);
          break;
        }
        case "del": {
          const gone = [];
          for (const t0 of c.ids) {
            const n = resolveNode(t0);
            const e0 = docRef.current.edges.find((x) => x.id === t0);
            if (n) {
              touch();
              docRef.current.nodes = docRef.current.nodes.filter((x) => x.id !== n.id);
              docRef.current.edges = docRef.current.edges.filter((x) => x.from !== n.id && x.to !== n.id);
              gone.push(n.id);
            } else if (e0) {
              touch();
              docRef.current.edges = docRef.current.edges.filter((x) => x.id !== e0.id);
              gone.push(e0.id);
            } else out.push(`\u26A0 \u627E\u4E0D\u5230\u300C${t0}\u300D`);
          }
          if (gone.length) out.push(`- \u5220\u9664 ${gone.join(",")}`);
          break;
        }
        case "clear": {
          touch();
          docRef.current.nodes = [];
          docRef.current.edges = [];
          out.push("\u{1F9F9} \u5DF2\u6E05\u7A7A");
          break;
        }
        case "sample": {
          touch();
          docRef.current.title = SAMPLE_DIAGRAM.title;
          docRef.current.nodes = JSON.parse(JSON.stringify(SAMPLE_DIAGRAM.nodes));
          docRef.current.edges = JSON.parse(JSON.stringify(SAMPLE_DIAGRAM.edges));
          out.push("\u{1F381} \u5DF2\u8F7D\u5165\u793A\u4F8B\u56FE");
          break;
        }
        case "undo":
          out.push("(\u64A4\u9500\u8BF7\u70B9\u5DE5\u5177\u6761 \u21A9)");
          break;
        case "redo":
          out.push("(\u91CD\u505A\u8BF7\u70B9\u5DE5\u5177\u6761 \u21AA)");
          break;
      }
    }
    if (changed) {
      persist();
      setD({ ...docRef.current });
      rerender();
    }
    return out;
  };
  const [chat, setChat] = useState6([
    { role: "a", text: '\u{1F3A8} \u76F4\u63A5\u8BF4\u8BDD\u5C31\u884C\uFF1A\u63CF\u8FF0\u4F60\u8981\u7684\u6D41\u7A0B\uFF08\u5982"\u753B\u4E00\u4E2A\u9020\u623F\u5B50\u7684\u6D41\u7A0B"\uFF09\uFF0CAI \u4F1A\u8DDF\u4F60\u804A\u6E05\u695A\u9700\u6C42\uFF0C\u518D\u628A\u5B8C\u6574\u56FE\u753B\u4E0A\u753B\u5E03\uFF1B\u6709\u7591\u95EE\u76F4\u63A5\u95EE\uFF08"\u9020\u623F\u5B50\u8981\u54EA\u4E9B\u6D41\u7A0B"\uFF09\u3002\n\u5FAE\u8C03\u53EF\u6572\u547D\u4EE4\uFF1A/\u52A0 \u83F1\u5F62 xxx\u3001/\u8FDE A \u5230 B\uFF08help \u67E5\u8868\uFF09\uFF1B\u4E5F\u53EF\u7C98\u8D34\u5B8C\u6574\u56FEJSON\u3002' }
  ]);
  const [ctext, setCtext] = useState6("");
  const pushC = (m) => setChat((cs) => [...cs, m].slice(-120));
  const CONV_KEY = `dgp-diagram-conv-${workspaceId || "default"}`;
  const REPLY_PATH = "apps/data-gov-platform/\u793A\u4F8B\u56FE/\u753B\u5E03\u5BF9\u8BDD.fdraw.json";
  const pendingRef = useRef(false);
  const lastTsRef = useRef(localStorage.getItem(`dgp-diagram-replyts-${workspaceId || "default"}`) || "");
  const sendToAgent = (t) => {
    const bridge = globalThis.__KNODO_API__;
    if (!bridge?.chat?.send) {
      pushC({ role: "sys", text: "\u5F53\u524D\u73AF\u5883\u65E0\u5BBF\u4E3B\u5BF9\u8BDD\u6865\uFF08\u9884\u89C8\u6001\uFF09\u2014\u2014\u8BF7\u5230\u5DE5\u4F5C\u7A7A\u95F4\u5BF9\u8BDD\u91CC\u627E\u52A9\u624B\u8BF4\u660E\u9700\u6C42\uFF0C\u5E76\u8BA9\u5B83\u5199 \u793A\u4F8B\u56FE/\u753B\u5E03\u540C\u6B65.fdraw.json\uFF0C\u518D\u70B9\u{1F504}\u6210\u56FE\u3002" });
      return;
    }
    const convId = localStorage.getItem(CONV_KEY) || void 0;
    const msg = (convId ? "" : agentProtocol() + "\n\n") + "\u7528\u6237\uFF1A" + t;
    bridge.chat.send(msg, {
      conversationId: convId,
      onConversationCreated: (id) => {
        try {
          localStorage.setItem(CONV_KEY, id);
        } catch {
        }
      }
    });
    pendingRef.current = true;
    pushC({ role: "sys", text: "AI \u601D\u8003\u4E2D\u2026" });
  };
  const pollReply = async () => {
    try {
      const r2 = await fetch(`/api/v1/workspaces/${workspaceId || "default"}/files/content?filePath=${encodeURIComponent(REPLY_PATH)}`, { credentials: "include" });
      if (!r2.ok) return;
      const o = JSON.parse(await r2.text());
      const ts = String(o.ts || "");
      if (!ts || ts === lastTsRef.current) return;
      lastTsRef.current = ts;
      try {
        localStorage.setItem(`dgp-diagram-replyts-${workspaceId || "default"}`, ts);
      } catch {
      }
      const reply = String(o.reply || "");
      if (!reply) return;
      setChat((cs) => {
        let out = cs;
        if (pendingRef.current) {
          pendingRef.current = false;
          out = out.filter((m) => !(m.role === "sys" && m.text === "AI \u601D\u8003\u4E2D\u2026"));
        }
        return [...out, { role: "a", text: reply }].slice(-120);
      });
      if (o.diagramReady) syncNow(true);
    } catch {
    }
  };
  const sendChat = () => {
    const t = ctext.trim();
    if (!t) return;
    setCtext("");
    pushC({ role: "u", text: t });
    try {
      if (t === "help") {
        pushC({ role: "a", text: DRAW_CLI_HELP });
        return;
      }
      if (t.startsWith("{") && /"nodes"\s*:/.test(t)) {
        renderComplete(t);
        return;
      }
      if (isAgentIntent(t)) {
        sendToAgent(t);
        return;
      }
      const reply = t.startsWith("/") ? { cmds: t.split("\n").map((l) => parseCmdLine(l)).filter((c) => !!c && c !== "help"), summary: "CLI \u76F4\u6267", unknown: [] } : nlToCmds(t);
      if (!reply.cmds.length) {
        sendToAgent(t);
        return;
      }
      const res = applyCmds(reply.cmds);
      pushC({ role: "a", text: `${reply.summary || ""}
${res.join("\n")}` + (reply.unknown.length ? `
\u26A0 \u672A\u8BC6\u522B\uFF1A${reply.unknown.join("\uFF1B")}` : "") });
    } catch (e) {
      pushC({ role: "a", text: `\u26A0 ${e.message}` });
    }
  };
  const SYNC_PATH = "apps/data-gov-platform/\u793A\u4F8B\u56FE/\u753B\u5E03\u540C\u6B65.fdraw.json";
  const SYNC_HASH_KEY = `dgp-diagram-sync-${workspaceId || "default"}`;
  const renderComplete = (jsonText) => {
    try {
      const gen = parseGenDiagram(jsonText);
      const pos = layoutComplete(gen.nodes, gen.edges);
      setDoc((doc) => {
        doc.title = gen.title;
        doc.nodes = gen.nodes.map((n) => {
          const def = SHAPES.find((x) => x.id === n.shape);
          const p = pos[n.id] || { x: 90, y: 70 };
          return { id: n.id, shape: n.shape, x: p.x, y: p.y, w: def.w, h: def.h, text: n.text, fill: def.fill, stroke: def.stroke, fontSize: def.fs || 12 };
        });
        doc.edges = gen.edges.map((e, i) => ({ id: `E${i + 1}`, from: e.from, to: e.to, label: e.label, style: e.style, color: "#94a3b8" }));
      });
      setSel({ nodes: [], edges: [] });
      pushC({ role: "a", text: `\u{1F3A8} \u5B8C\u6574\u56FE\u5DF2\u4E0A\u753B\u5E03\uFF1A\u300A${gen.title}\u300B ${gen.nodes.length}\u8282\u70B9 ${gen.edges.length}\u8FDE\u7EBF\uFF08\u21A9 \u53EF\u64A4\u9500\u627E\u56DE\u539F\u753B\u677F\uFF09` });
      setTimeout(fit, 60);
    } catch (e) {
      pushC({ role: "a", text: `\u26A0 \u6210\u56FE\u5931\u8D25: ${e.message}` });
    }
  };
  const syncNow = async (silent = false) => {
    try {
      const r2 = await fetch(`/api/v1/workspaces/${workspaceId || "default"}/files/content?filePath=${encodeURIComponent(SYNC_PATH)}`, { credentials: "include" });
      if (!r2.ok) {
        if (!silent) pushC({ role: "sys", text: `\u540C\u6B65\u6587\u4EF6\u5C1A\u672A\u5C31\u7EEA\uFF08http ${r2.status}\uFF09\u2014\u2014\u5148\u628A\u9700\u6C42\u53D1\u7ED9AI\uFF0C\u8BA9\u5B83\u5199\u5165 \u793A\u4F8B\u56FE/\u753B\u5E03\u540C\u6B65.fdraw.json` });
        return;
      }
      const text = await r2.text();
      let h = 0;
      for (let i = 0; i < text.length; i++) h = h * 31 + text.charCodeAt(i) >>> 0;
      const last = localStorage.getItem(SYNC_HASH_KEY);
      if (String(h) === last) {
        if (!silent) pushC({ role: "sys", text: "\u540C\u6B65\u6587\u4EF6\u65E0\u53D8\u5316" });
        return;
      }
      localStorage.setItem(SYNC_HASH_KEY, String(h));
      renderComplete(text);
    } catch (e) {
      if (!silent) pushC({ role: "sys", text: `\u26A0 \u62C9\u53D6\u5931\u8D25: ${e.message}` });
    }
  };
  useEffect3(() => {
    const a = setInterval(() => {
      pollReply();
    }, 2500);
    const b = setInterval(() => {
      syncNow(true);
    }, 6e3);
    return () => {
      clearInterval(a);
      clearInterval(b);
    };
  }, []);
  return /* @__PURE__ */ jsxs6("div", { style: { display: "grid", gridTemplateColumns: "172px 1fr 276px", gap: 10, height: "100%", minHeight: 0 }, children: [
    /* @__PURE__ */ jsxs6("div", { className: platform_default.card, style: { padding: 8, overflowY: "auto", minHeight: 0 }, children: [
      /* @__PURE__ */ jsxs6("div", { className: platform_default.cardTitle, style: { fontSize: 12, marginBottom: 6 }, children: [
        "\u5F62\u72B6\u5E93",
        /* @__PURE__ */ jsx6("span", { className: platform_default.dim, children: "\u62D6/\u70B9\u5230\u753B\u5E03" })
      ] }),
      SHAPES.map((s) => /* @__PURE__ */ jsxs6(
        "div",
        {
          className: platform_default.fdLibItem,
          title: `${s.label}\uFF08\u62D6\u5165\u6216\u70B9\u51FB\u6DFB\u52A0\uFF09`,
          draggable: true,
          onDragStart: (e) => e.dataTransfer.setData("text/plain", s.id),
          onClick: () => addShape(s.id),
          children: [
            /* @__PURE__ */ jsx6("svg", { width: 72, height: 34, viewBox: "-6 -4 84 42", style: { pointerEvents: "none" }, children: /* @__PURE__ */ jsx6(ShapeBody, { n: { id: "x", shape: s.id, x: 0, y: 0, w: 72, h: 32, text: "", fill: s.fill, stroke: s.stroke, fontSize: 10 } }) }),
            /* @__PURE__ */ jsx6("span", { className: platform_default.dim, style: { fontSize: 9.5 }, children: s.label })
          ]
        },
        s.id
      ))
    ] }),
    /* @__PURE__ */ jsxs6("div", { style: { display: "flex", flexDirection: "column", gap: 8, minHeight: 0 }, children: [
      /* @__PURE__ */ jsxs6("div", { className: platform_default.card, style: { padding: "6px 8px", display: "flex", flexWrap: "wrap", gap: 5, alignItems: "center", flexShrink: 0 }, children: [
        /* @__PURE__ */ jsx6("input", { className: platform_default.inp, style: { minWidth: 96, padding: "4px 8px" }, value: d.title, onChange: (e) => {
          docRef.current.title = e.target.value;
          setD({ ...docRef.current });
          persist();
        }, placeholder: "\u6D41\u7A0B\u56FE\u540D" }),
        /* @__PURE__ */ jsx6("span", { style: { width: 6 } }),
        /* @__PURE__ */ jsx6("button", { className: platform_default.qbtn, onClick: undo, title: "\u64A4\u9500 Ctrl+Z", children: "\u21A9" }),
        /* @__PURE__ */ jsx6("button", { className: platform_default.qbtn, onClick: redo, title: "\u91CD\u505A Ctrl+Y", children: "\u21AA" }),
        /* @__PURE__ */ jsx6("span", { style: { width: 6 } }),
        /* @__PURE__ */ jsx6("button", { className: platform_default.qbtn, onClick: () => zoomBy(0.9), children: "\u2212" }),
        /* @__PURE__ */ jsxs6("span", { className: platform_default.dim, style: { fontSize: 10, minWidth: 32, textAlign: "center" }, children: [
          Math.round(zoom * 100),
          "%"
        ] }),
        /* @__PURE__ */ jsx6("button", { className: platform_default.qbtn, onClick: () => zoomBy(1.1), children: "\uFF0B" }),
        /* @__PURE__ */ jsx6("button", { className: platform_default.qbtn, onClick: fit, title: "\u9002\u5E94\u753B\u5E03", children: "\u2922" }),
        /* @__PURE__ */ jsx6("button", { className: platform_default.qbtn, onClick: () => setGrid((g2) => !g2), children: grid ? "\u229E\u7F51\u683C" : "\u25A1\u7F51\u683C" }),
        /* @__PURE__ */ jsx6("span", { style: { width: 6 } }),
        /* @__PURE__ */ jsx6("button", { className: platform_default.qbtn, disabled: sel.nodes.length < 2, style: { opacity: sel.nodes.length < 2 ? 0.4 : 1 }, onClick: () => align("l"), title: "\u5DE6\u5BF9\u9F50", children: "\u21E4" }),
        /* @__PURE__ */ jsx6("button", { className: platform_default.qbtn, disabled: sel.nodes.length < 2, style: { opacity: sel.nodes.length < 2 ? 0.4 : 1 }, onClick: () => align("t"), title: "\u9876\u5BF9\u9F50", children: "\u21E7" }),
        /* @__PURE__ */ jsx6("button", { className: platform_default.qbtn, disabled: sel.nodes.length < 2, style: { opacity: sel.nodes.length < 2 ? 0.4 : 1 }, onClick: () => align("sameW"), title: "\u540C\u5BBD", children: "\u2194" }),
        /* @__PURE__ */ jsx6("button", { className: platform_default.qbtn, disabled: sel.nodes.length < 2, style: { opacity: sel.nodes.length < 2 ? 0.4 : 1 }, onClick: () => align("sameH"), title: "\u540C\u9AD8", children: "\u2195" }),
        /* @__PURE__ */ jsx6("span", { style: { width: 6 } }),
        /* @__PURE__ */ jsx6("button", { className: platform_default.qbtn, onClick: dupSel, title: "\u521B\u5EFA\u526F\u672C Ctrl+D", children: "\u29C9" }),
        /* @__PURE__ */ jsx6("button", { className: platform_default.qbtn, onClick: copySel, title: "\u590D\u5236 Ctrl+C", children: "\u590D\u5236" }),
        /* @__PURE__ */ jsx6("button", { className: platform_default.qbtn, onClick: paste, title: "\u7C98\u8D34 Ctrl+V", children: "\u7C98\u8D34" }),
        /* @__PURE__ */ jsx6("button", { className: platform_default.qbtn, onClick: delSel, title: "\u5220\u9664 Del", children: "\u{1F5D1}" }),
        /* @__PURE__ */ jsx6("span", { style: { width: 6 } }),
        /* @__PURE__ */ jsx6("button", { className: platform_default.qbtn, onClick: exportSVG, title: "\u5BFC\u51FASVG\u56FE\u7247", children: "\u21E9SVG" }),
        /* @__PURE__ */ jsx6("button", { className: platform_default.qbtn, onClick: exportJSON, title: "\u5BFC\u51FA\u753B\u677FJSON", children: "\u21E9JSON" }),
        /* @__PURE__ */ jsxs6("label", { className: platform_default.qbtn, style: { cursor: "pointer" }, title: "\u5BFC\u5165\u753B\u677FJSON", children: [
          "\u21E7JSON",
          /* @__PURE__ */ jsx6("input", { type: "file", accept: ".json", style: { display: "none" }, onChange: (e) => {
            const f = e.target.files?.[0];
            if (f) importJSON(f);
            e.currentTarget.value = "";
          } })
        ] }),
        /* @__PURE__ */ jsx6("button", { className: platform_default.qbtn, title: "\u91CD\u8F7D\u5185\u7F6E\u793A\u4F8B\u56FE\uFF08\u5F53\u524D\u753B\u677F\u53EF\u64A4\u9500\u627E\u56DE\uFF09", onClick: () => {
          if (confirm("\u8F7D\u5165\u793A\u4F8B\u56FE\u300A\u9020\u5BFC\u5F39\u6D41\u7A0B\u56FE\u300B\uFF1F\u5F53\u524D\u753B\u677F\u53EF\u7528\u21A9\u64A4\u9500\u627E\u56DE")) {
            setDoc((doc) => {
              doc.title = SAMPLE_DIAGRAM.title;
              doc.nodes = JSON.parse(JSON.stringify(SAMPLE_DIAGRAM.nodes));
              doc.edges = JSON.parse(JSON.stringify(SAMPLE_DIAGRAM.edges));
            });
            setSel({ nodes: [], edges: [] });
          }
        }, children: "\u{1F381}\u793A\u4F8B\u56FE" }),
        /* @__PURE__ */ jsx6("button", { className: platform_default.qbtn, onClick: clearAll, children: "\u{1F9F9}\u6E05\u7A7A" })
      ] }),
      /* @__PURE__ */ jsxs6("div", { ref: wrapRef, className: platform_default.fcWrap, style: { position: "relative", flex: 1, minHeight: 0, display: "flex", flexDirection: "column" }, children: [
        /* @__PURE__ */ jsxs6(
          "svg",
          {
            ref: svgRef,
            className: platform_default.fcSvg,
            style: { width: "100%", flex: 1, minHeight: 0, display: "block", cursor: panRef.current || dragRef.current ? "grabbing" : "default", background: grid ? "radial-gradient(circle, #dbe3ec 1px, transparent 1px) 0 0/16px 16px" : "#f6f8fa" },
            onWheel,
            onDragOver: (e) => e.preventDefault(),
            onDrop: (e) => {
              e.preventDefault();
              const s = e.dataTransfer.getData("text/plain");
              if (SHAPE_MAP[s]) addShape(s, svgPt(e));
            },
            onMouseDown: (e) => {
              if (e.target === e.currentTarget || e.target.getAttribute("data-bg") === "1") {
                panRef.current = { x: pan.x, y: pan.y, px: e.clientX, py: e.clientY };
                marqRef.current = svgPt(e);
                setSel({ nodes: [], edges: [] });
              }
            },
            onMouseMove: onMove,
            onMouseUp: onUp,
            onMouseLeave: onUp,
            onContextMenu: (e) => {
              e.preventDefault();
              const r2 = wrapRef.current.getBoundingClientRect();
              const el = e.target.closest?.("[data-nid],[data-eid]");
              const nid0 = el?.getAttribute("data-nid");
              const eid = el?.getAttribute("data-eid");
              setMenu({ x: e.clientX - r2.left, y: e.clientY - r2.top, target: nid0 ? { kind: "node", id: nid0 } : eid ? { kind: "edge", id: eid } : { kind: "canvas" } });
            },
            children: [
              /* @__PURE__ */ jsxs6("defs", { children: [
                /* @__PURE__ */ jsx6("marker", { id: "fd-a", markerWidth: "8", markerHeight: "8", refX: "7", refY: "3.5", orient: "auto", children: /* @__PURE__ */ jsx6("polygon", { points: "0 0, 8 3.5, 0 7", fill: "#94a3b8" }) }),
                /* @__PURE__ */ jsx6("marker", { id: "fd-a-on", markerWidth: "8", markerHeight: "8", refX: "7", refY: "3.5", orient: "auto", children: /* @__PURE__ */ jsx6("polygon", { points: "0 0, 8 3.5, 0 7", fill: "#ef4444" }) })
              ] }),
              /* @__PURE__ */ jsx6("rect", { "data-bg": "1", x: -6e3, y: -6e3, width: 16e3, height: 16e3, fill: "transparent" }),
              /* @__PURE__ */ jsxs6("g", { "data-world": true, transform: `translate(${pan.x},${pan.y}) scale(${zoom})`, children: [
                docRef.current.edges.map((e) => {
                  const ep = edgePath(e);
                  if (!ep) return null;
                  const on = sel.edges.includes(e.id);
                  return /* @__PURE__ */ jsxs6(
                    "g",
                    {
                      "data-eid": e.id,
                      style: { cursor: "pointer" },
                      onClick: (ev) => {
                        ev.stopPropagation();
                        setSel({ nodes: [], edges: [e.id] });
                      },
                      onDoubleClick: (ev) => {
                        ev.stopPropagation();
                        setEditing({ kind: "edge", id: e.id, value: e.label });
                      },
                      children: [
                        /* @__PURE__ */ jsx6("path", { d: ep.d, fill: "none", stroke: on ? "#ef4444" : e.color, strokeWidth: on ? 2 : 1.4, markerEnd: on ? "url(#fd-a-on)" : "url(#fd-a)" }),
                        /* @__PURE__ */ jsx6("path", { d: ep.d, fill: "none", stroke: "transparent", strokeWidth: 10 }),
                        e.label ? /* @__PURE__ */ jsx6("text", { x: (ep.p1.x + ep.p2.x) / 2, y: (ep.p1.y + ep.p2.y) / 2 - 5, textAnchor: "middle", fontSize: 9.5, fill: "#475569", pointerEvents: "none", children: e.label }) : null
                      ]
                    },
                    e.id
                  );
                }),
                linkGhost ? /* @__PURE__ */ jsx6("line", { x1: linkGhost.x1, y1: linkGhost.y1, x2: linkGhost.x2, y2: linkGhost.y2, stroke: "#10b981", strokeDasharray: "4 3", strokeWidth: 1.6, pointerEvents: "none" }) : null,
                docRef.current.nodes.map((n) => {
                  const on = isSel(n.id);
                  const anchors = [[n.w / 2, -6], [n.w + 6, n.h / 2], [n.w / 2, n.h + 6], [-6, n.h / 2]];
                  return /* @__PURE__ */ jsxs6(
                    "g",
                    {
                      "data-nid": n.id,
                      transform: `translate(${n.x},${n.y})`,
                      style: { cursor: "move" },
                      onMouseEnter: () => setHoverId(n.id),
                      onMouseLeave: () => setHoverId((h) => h === n.id ? null : h),
                      onMouseDown: (e) => {
                        e.stopPropagation();
                        if (!on) toggleSel(n.id, e.shiftKey);
                        else if (e.shiftKey) toggleSel(n.id, true);
                        const p = svgPt(e);
                        const selNow = on || isSel(n.id) ? sel.nodes : [n.id];
                        dragRef.current = { ox: p.x - n.x, oy: p.y - n.y, moved: docRef.current.nodes.filter((x) => selNow.includes(x.id) || x.id === n.id).map((x) => ({ id: x.id, x: x.x, y: x.y })) };
                      },
                      onDoubleClick: (e) => {
                        e.stopPropagation();
                        setEditing({ kind: "node", id: n.id, value: n.text });
                      },
                      children: [
                        /* @__PURE__ */ jsx6(ShapeBody, { n }),
                        /* @__PURE__ */ jsx6(ShapeText, { n }),
                        on ? /* @__PURE__ */ jsx6("rect", { x: -4, y: -4, width: n.w + 8, height: n.h + 8, rx: 6, fill: "none", stroke: "#10b981", strokeDasharray: "4 3", strokeWidth: 1.4, pointerEvents: "none" }) : null,
                        hoverId === n.id ? anchors.map(([ax, ay], k2) => /* @__PURE__ */ jsx6(
                          "circle",
                          {
                            cx: ax,
                            cy: ay,
                            r: 5,
                            fill: "#10b981",
                            stroke: "#fff",
                            strokeWidth: 1.4,
                            style: { cursor: "crosshair" },
                            onMouseDown: (e) => {
                              e.stopPropagation();
                              const p = svgPt(e);
                              linkRef.current = { from: n.id, x: p.x, y: p.y };
                              setLinkGhost({ x1: ax + n.x, y1: ay + n.y, x2: p.x, y2: p.y });
                            }
                          },
                          k2
                        )) : null
                      ]
                    },
                    n.id
                  );
                }),
                marq ? /* @__PURE__ */ jsx6("rect", { x: marq.x, y: marq.y, width: marq.w, height: marq.h, fill: "rgba(16,185,129,.08)", stroke: "#10b981", strokeDasharray: "4 3", pointerEvents: "none" }) : null
              ] })
            ]
          }
        ),
        /* @__PURE__ */ jsx6("div", { className: platform_default.dim, style: { fontSize: 10, padding: "3px 8px", background: "#f8fafc", borderTop: "1px solid #e2e8f0" }, children: "\u62D6\u5F62\u72B6\u5165\u5E93 \xB7 \u62C9\u7EFF\u70B9\u8FDE\u7EBF \xB7 \u53CC\u51FB\u6539\u5B57 \xB7 \u6846\u9009/Shift\u591A\u9009 \xB7 \u53F3\u952E\u83DC\u5355 \xB7 \u6EDA\u8F6E\u7F29\u653E \xB7 \u62D6\u80CC\u666F\u5E73\u79FB \xB7 Del\u5220 \xB7 Ctrl+Z/Y/D/C/V/A" }),
        menu ? /* @__PURE__ */ jsx6("div", { className: platform_default.fdMenu, style: { left: menu.x, top: menu.y }, children: menu.target.kind === "node" ? /* @__PURE__ */ jsxs6(Fragment2, { children: [
          menuBtn("\u270F\uFE0F \u7F16\u8F91\u6587\u5B57", () => setEditing({ kind: "node", id: menu.target.id, value: node(menu.target.id)?.text || "" })),
          menuBtn("\u29C9 \u521B\u5EFA\u526F\u672C", () => {
            setSel({ nodes: [menu.target.id], edges: [] });
            setTimeout(dupSel, 0);
          }),
          menuBtn("\u{1F5D1} \u5220\u9664", () => {
            setSel({ nodes: [menu.target.id], edges: [] });
            setTimeout(delSel, 0);
          })
        ] }) : menu.target.kind === "edge" ? /* @__PURE__ */ jsxs6(Fragment2, { children: [
          menuBtn("\u270F\uFE0F \u7F16\u8F91\u6807\u7B7E", () => setEditing({ kind: "edge", id: menu.target.id, value: docRef.current.edges.find((x) => x.id === menu.target.id)?.label || "" })),
          menuBtn("\u{1F501} \u53CD\u8F6C\u65B9\u5411", () => setDoc((doc) => {
            const e0 = doc.edges.find((x) => x.id === menu.target.id);
            if (e0) {
              const t = e0.from;
              e0.from = e0.to;
              e0.to = t;
            }
          })),
          menuBtn("\u{1F4D0} \u76F4\u7EBF\u2194\u6298\u7EBF", () => setDoc((doc) => {
            const e0 = doc.edges.find((x) => x.id === menu.target.id);
            if (e0) e0.style = e0.style === "straight" ? "poly" : "straight";
          })),
          menuBtn("\u{1F5D1} \u5220\u9664\u8FDE\u7EBF", () => setDoc((doc) => {
            doc.edges = doc.edges.filter((x) => x.id !== menu.target.id);
          }))
        ] }) : /* @__PURE__ */ jsxs6(Fragment2, { children: [
          menuBtn("\u{1F532} \u5168\u9009", () => setSel({ nodes: docRef.current.nodes.map((n) => n.id), edges: [] })),
          menuBtn("\u{1F4CB} \u7C98\u8D34", paste),
          menuBtn("\u2922 \u9002\u5E94\u753B\u5E03", fit)
        ] }) }) : null,
        editing ? (() => {
          const left = editing.kind === "node" ? (node(editing.id).x + pan.x) * zoom : (() => {
            const e0 = docRef.current.edges.find((x) => x.id === editing.id);
            if (!e0) return 0;
            const a = box(node(e0.from)), b = box(node(e0.to));
            return ((a.cx + b.cx) / 2 - 40) * zoom + pan.x;
          })();
          const top = editing.kind === "node" ? (node(editing.id).y + node(editing.id).h / 2 - 10) * zoom + pan.y : (() => {
            const e0 = docRef.current.edges.find((x) => x.id === editing.id);
            if (!e0) return 0;
            const a = box(node(e0.from)), b = box(node(e0.to));
            return ((a.cy + b.cy) / 2 - 10) * zoom + pan.y;
          })();
          return /* @__PURE__ */ jsx6(
            "input",
            {
              autoFocus: true,
              className: platform_default.fcInp,
              style: { position: "absolute", left, top, width: 160, zIndex: 50 },
              value: editing.value,
              onChange: (e) => setEditing({ ...editing, value: e.target.value }),
              onBlur: applyEdit,
              onKeyDown: (e) => {
                if (e.key === "Enter") applyEdit();
                if (e.key === "Escape") setEditing(null);
              }
            }
          );
        })() : null
      ] })
    ] }),
    /* @__PURE__ */ jsxs6("div", { style: { display: "flex", flexDirection: "column", gap: 10, minHeight: 0 }, children: [
      /* @__PURE__ */ jsxs6("div", { className: platform_default.card, style: { padding: 10, overflowY: "auto", flexShrink: 0, maxHeight: "38%" }, children: [
        /* @__PURE__ */ jsxs6("div", { className: platform_default.cardTitle, style: { fontSize: 12, marginBottom: 6 }, children: [
          "\u5C5E\u6027",
          /* @__PURE__ */ jsx6("span", { className: platform_default.dim, children: sel.nodes.length + sel.edges.length ? `\u5DF2\u9009 ${sel.nodes.length}\u8282\u70B9 ${sel.edges.length}\u8FDE\u7EBF` : "\u672A\u9009\u62E9" })
        ] }),
        one ? /* @__PURE__ */ jsxs6("div", { style: { display: "flex", flexDirection: "column", gap: 7 }, children: [
          /* @__PURE__ */ jsxs6("div", { className: platform_default.feRow, children: [
            /* @__PURE__ */ jsx6("span", { className: platform_default.feLabel, children: "\u6587\u5B57" }),
            /* @__PURE__ */ jsx6("input", { className: platform_default.feInp, style: { flex: 1 }, defaultValue: one.text, onBlur: (e) => setDoc((doc) => {
              const n = doc.nodes.find((x) => x.id === one.id);
              if (n) n.text = e.target.value;
            }) }, `t-${one.id}`)
          ] }),
          /* @__PURE__ */ jsxs6("div", { className: platform_default.feRow, children: [
            /* @__PURE__ */ jsx6("span", { className: platform_default.feLabel, children: "\u5F62\u72B6" }),
            /* @__PURE__ */ jsx6("select", { className: platform_default.feSel, value: one.shape, onChange: (e) => setDoc((doc) => {
              const n = doc.nodes.find((x) => x.id === one.id);
              if (n) n.shape = e.target.value;
            }), children: SHAPES.map((sp) => /* @__PURE__ */ jsx6("option", { value: sp.id, children: sp.label }, sp.id)) })
          ] }),
          /* @__PURE__ */ jsxs6("div", { className: platform_default.feRow, children: [
            /* @__PURE__ */ jsx6("span", { className: platform_default.feLabel, children: "\u586B\u5145" }),
            /* @__PURE__ */ jsx6("input", { type: "color", className: platform_default.fdColor, value: one.fill, onChange: (e) => setDoc((doc) => {
              const n = doc.nodes.find((x) => x.id === one.id);
              if (n) n.fill = e.target.value;
            }, false) })
          ] }),
          /* @__PURE__ */ jsxs6("div", { className: platform_default.feRow, children: [
            /* @__PURE__ */ jsx6("span", { className: platform_default.feLabel, children: "\u8FB9\u6846" }),
            /* @__PURE__ */ jsx6("input", { type: "color", className: platform_default.fdColor, value: one.stroke, onChange: (e) => setDoc((doc) => {
              const n = doc.nodes.find((x) => x.id === one.id);
              if (n) n.stroke = e.target.value;
            }, false) })
          ] }),
          /* @__PURE__ */ jsxs6("div", { className: platform_default.feRow, children: [
            /* @__PURE__ */ jsx6("span", { className: platform_default.feLabel, children: "\u5B57\u53F7" }),
            /* @__PURE__ */ jsx6("input", { className: platform_default.feInp, type: "number", style: { width: 60 }, defaultValue: one.fontSize, onBlur: (e) => setDoc((doc) => {
              const n = doc.nodes.find((x) => x.id === one.id);
              if (n) n.fontSize = Number(e.target.value) || 12;
            }) }, `fs-${one.id}`)
          ] }),
          /* @__PURE__ */ jsxs6("div", { className: platform_default.feRow, children: [
            /* @__PURE__ */ jsx6("span", { className: platform_default.feLabel, children: "\u5BBD/\u9AD8" }),
            /* @__PURE__ */ jsx6("input", { className: platform_default.feInp, type: "number", style: { width: 56 }, defaultValue: one.w, onBlur: (e) => setDoc((doc) => {
              const n = doc.nodes.find((x) => x.id === one.id);
              if (n) n.w = Math.max(30, Number(e.target.value) || 100);
            }) }, `w-${one.id}`),
            /* @__PURE__ */ jsx6("input", { className: platform_default.feInp, type: "number", style: { width: 56 }, defaultValue: one.h, onBlur: (e) => setDoc((doc) => {
              const n = doc.nodes.find((x) => x.id === one.id);
              if (n) n.h = Math.max(24, Number(e.target.value) || 60);
            }) }, `h-${one.id}`)
          ] })
        ] }) : oneEdge ? /* @__PURE__ */ jsxs6("div", { style: { display: "flex", flexDirection: "column", gap: 7 }, children: [
          /* @__PURE__ */ jsxs6("div", { className: platform_default.feRow, children: [
            /* @__PURE__ */ jsx6("span", { className: platform_default.feLabel, children: "\u6807\u7B7E" }),
            /* @__PURE__ */ jsx6("input", { className: platform_default.feInp, style: { flex: 1 }, defaultValue: oneEdge.label, onBlur: (e) => setDoc((doc) => {
              const ed = doc.edges.find((x) => x.id === oneEdge.id);
              if (ed) ed.label = e.target.value;
            }) }, `l-${oneEdge.id}`)
          ] }),
          /* @__PURE__ */ jsxs6("div", { className: platform_default.feRow, children: [
            /* @__PURE__ */ jsx6("span", { className: platform_default.feLabel, children: "\u7EBF\u578B" }),
            /* @__PURE__ */ jsxs6("select", { className: platform_default.feSel, value: oneEdge.style, onChange: (e) => setDoc((doc) => {
              const ed = doc.edges.find((x) => x.id === oneEdge.id);
              if (ed) ed.style = e.target.value;
            }), children: [
              /* @__PURE__ */ jsx6("option", { value: "straight", children: "\u76F4\u7EBF" }),
              /* @__PURE__ */ jsx6("option", { value: "poly", children: "\u6298\u7EBF" })
            ] })
          ] }),
          /* @__PURE__ */ jsxs6("div", { className: platform_default.feRow, children: [
            /* @__PURE__ */ jsx6("span", { className: platform_default.feLabel, children: "\u989C\u8272" }),
            /* @__PURE__ */ jsx6("input", { type: "color", className: platform_default.fdColor, value: oneEdge.color, onChange: (e) => setDoc((doc) => {
              const ed = doc.edges.find((x) => x.id === oneEdge.id);
              if (ed) ed.color = e.target.value;
            }, false) })
          ] }),
          /* @__PURE__ */ jsx6("button", { className: platform_default.qbtn, onClick: () => setDoc((doc) => {
            const t0 = doc.edges.find((x) => x.id === oneEdge.id);
            if (t0) {
              const f = t0.from;
              t0.from = t0.to;
              t0.to = f;
            }
          }), children: "\u{1F501} \u53CD\u8F6C\u65B9\u5411" })
        ] }) : /* @__PURE__ */ jsx6("div", { className: platform_default.dim, style: { fontSize: 11 }, children: "\u9009\u4E2D\u8282\u70B9\u6216\u8FDE\u7EBF\u7F16\u8F91\u5C5E\u6027\uFF1B\u591A\u9009\u53EF\u5BF9\u9F50\u3002\u4E5F\u53EF\u4EE5\u76F4\u63A5\u5728\u4E0B\u65B9\u5BF9\u8BDD\u6846\u91CC\u8BF4\u4EBA\u8BDD\u6539\u56FE\u3002" })
      ] }),
      /* @__PURE__ */ jsxs6("div", { className: platform_default.card, style: { padding: 8, flex: 1, minHeight: 0, display: "flex", flexDirection: "column" }, children: [
        /* @__PURE__ */ jsxs6("div", { className: platform_default.cardTitle, style: { fontSize: 12, marginBottom: 4 }, children: [
          "\u{1F3A8} \u5BF9\u8BDD\u6210\u56FE",
          /* @__PURE__ */ jsx6("span", { className: platform_default.dim, children: "\u804A\u6E05\u695A \u2192 AI \u753B\u5B8C\u6574\u56FE\u4E0A\u753B\u5E03" })
        ] }),
        /* @__PURE__ */ jsx6("div", { className: platform_default.cpMsgs, style: { flex: 1, minHeight: 0, background: "#fff", padding: "6px 8px", paddingBottom: 8 }, children: chat.map((m, i) => m.role === "u" ? /* @__PURE__ */ jsx6("div", { className: platform_default.cpUser, children: m.text }, i) : /* @__PURE__ */ jsx6("div", { className: m.role === "sys" ? platform_default.cpSys : platform_default.cpAI, style: { maxWidth: "100%" }, children: m.text }, i)) }),
        /* @__PURE__ */ jsxs6("div", { style: { display: "flex", gap: 4, marginTop: 6 }, children: [
          /* @__PURE__ */ jsx6(
            "input",
            {
              className: platform_default.cpInp,
              style: { flex: 1 },
              value: ctext,
              placeholder: "\u76F4\u63A5\u8BF4\u8BDD\uFF1A\u753B\u4E00\u4E2A\u9020\u623F\u5B50\u7684\u6D41\u7A0B \uFF0F \u8FFD\u95EE \uFF0F /\u547D\u4EE4\u5FAE\u8C03",
              onChange: (e) => setCtext(e.target.value),
              onKeyDown: (e) => {
                if (e.key === "Enter") sendChat();
              }
            }
          ),
          /* @__PURE__ */ jsx6("button", { className: platform_default.cpChip, onClick: () => syncNow(false), title: "\u4ECE \u793A\u4F8B\u56FE/\u753B\u5E03\u540C\u6B65.fdraw.json \u7ACB\u5373\u62C9\u53D6AI\u753B\u597D\u7684\u5B8C\u6574\u56FE", children: "\u{1F504}\u6210\u56FE" }),
          /* @__PURE__ */ jsx6("button", { className: platform_default.cpSend, onClick: sendChat, children: "\u53D1\u9001" })
        ] })
      ] })
    ] })
  ] });
}

// src/views/Studio.tsx
import { jsx as jsx7 } from "react/jsx-runtime";
function Studio({ workspaceId }) {
  return /* @__PURE__ */ jsx7(FlowDraw, { workspaceId });
}

// src/views/Experts.tsx
import { useEffect as useEffect4, useState as useState7 } from "react";
import { jsx as jsx8, jsxs as jsxs7 } from "react/jsx-runtime";
var STARTER_HINT = "\u804C\u8D23\u8FB9\u754C\uFF1A\u2026\n\u5148\u68C0\u67E5\uFF1A\u2026\n\u5141\u8BB8\u6539\uFF1A\u2026\n\u7ED3\u679C\u63D0\u4EA4\u65B9\u5F0F\uFF1A\u2026\n\u4F55\u65F6\u9700\u786E\u8BA4\uFF1A\u2026";
var blank2 = () => ({ id: "", name: "", desc: "", cat: "\u5206\u5DE5\u52A9\u7406", model: "Qwen3.6-35B-A3B", skills: [], knowledge: [], instructions: STARTER_HINT, starters: [], access: "\u4EC5\u81EA\u5DF1", concurrency: 6, custom: true });
function AssistantCenter({ workspaceId }) {
  const KEY2 = `dgp-agents-${workspaceId || "default"}`;
  const [customs, setCustoms] = useState7([]);
  const [overrides, setOverrides] = useState7({});
  const [cat, setCat] = useState7(ASSISTANT_CATS[1].id);
  const [edit, setEdit] = useState7(null);
  useEffect4(() => {
    try {
      const d = JSON.parse(localStorage.getItem(KEY2) || "{}");
      setCustoms(d.customs || []);
      setOverrides(d.overrides || {});
    } catch {
    }
  }, [KEY2]);
  const persist = (c2 = customs, o = overrides) => {
    setCustoms(c2);
    setOverrides(o);
    try {
      localStorage.setItem(KEY2, JSON.stringify({ customs: c2, overrides: o }));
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
    return /* @__PURE__ */ jsxs7("div", { className: platform_default.seatCard, style: { paddingTop: 14 }, children: [
      /* @__PURE__ */ jsxs7("div", { className: platform_default.editBtn, children: [
        /* @__PURE__ */ jsx8("button", { className: platform_default.xbtn, title: "\u7F16\u8F91", onClick: () => setEdit(ag ? ag : { ...blank2(), id, name, cat: catName(seatInCat(id)) || "\u5206\u5DE5\u52A9\u7406", desc: "", model: SEAT_MAP[id]?.model || "Qwen3.6-35B-A3B", skills: [...SEAT_MAP[id]?.skills || []], knowledge: [], instructions: STARTER_HINT, starters: [], access: "\u4EC5\u81EA\u5DF1", concurrency: 6, custom: true }), children: "\u270E" }),
        ag ? /* @__PURE__ */ jsx8("button", { className: platform_default.xbtn, title: "\u5220\u9664", onClick: () => remove(ag.id), children: "\u{1F5D1}" }) : null,
        ov ? /* @__PURE__ */ jsx8("button", { className: platform_default.xbtn, title: "\u6062\u590D\u9ED8\u8BA4", onClick: () => resetOverride(id), children: "\u27F2" }) : null
      ] }),
      /* @__PURE__ */ jsxs7("h4", { children: [
        name,
        ag ? /* @__PURE__ */ jsx8("span", { className: platform_default.customBadge, children: "\u81EA\u5EFA" }) : null,
        ov ? /* @__PURE__ */ jsx8("span", { className: platform_default.overrideBadge, children: "\u5DF2\u6539" }) : null
      ] }),
      desc ? /* @__PURE__ */ jsx8("div", { className: platform_default.dim, style: { marginBottom: 5 }, children: desc }) : null,
      /* @__PURE__ */ jsxs7("div", { className: platform_default.kv, children: [
        /* @__PURE__ */ jsxs7("div", { children: [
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
        /* @__PURE__ */ jsxs7("div", { children: [
          /* @__PURE__ */ jsx8("b", { children: "\u6280\u80FD\u88C5\u5907" }),
          "\uFF1A",
          sk.length ? sk.map((x) => SKILL_MAP[x]?.name || x).join("\u3001") : "\uFF08\u7EAA\u5F8B\u5185\u5316\u4E8E\u6307\u4EE4\uFF09"
        ] }),
        starters.length ? /* @__PURE__ */ jsxs7("div", { children: [
          /* @__PURE__ */ jsx8("b", { children: "\u5F00\u573A\u5EFA\u8BAE" }),
          "\uFF1A",
          starters.map((s) => s.label).join(" / ")
        ] }) : null
      ] }),
      instr ? /* @__PURE__ */ jsxs7("details", { style: { marginTop: 6 }, children: [
        /* @__PURE__ */ jsx8("summary", { className: platform_default.dim, style: { cursor: "pointer", fontSize: 11 }, children: "\u6307\u4EE4\uFF08\u6BCF\u6B21\u6267\u884C\u63D0\u4F9B\uFF09" }),
        /* @__PURE__ */ jsx8("div", { style: { whiteSpace: "pre-wrap", fontSize: 11, color: "#334155", background: "#f8fafc", borderRadius: 8, padding: 8, marginTop: 5 }, children: instr })
      ] }) : null
    ] });
  };
  return /* @__PURE__ */ jsxs7("div", { style: { display: "flex", flexDirection: "column", height: "100%", gap: 10 }, children: [
    /* @__PURE__ */ jsxs7("div", { className: platform_default.card, style: { display: "flex", alignItems: "center", gap: 10 }, children: [
      /* @__PURE__ */ jsx8("div", { className: platform_default.tabs, style: { margin: 0 }, children: ASSISTANT_CATS.map((x) => /* @__PURE__ */ jsxs7("button", { className: `${platform_default.tab} ${cat === x.id ? platform_default.tabActive : ""}`, onClick: () => setCat(x.id), children: [
        x.name,
        " \xB7 ",
        x.seats.length + customs.filter((a) => a.cat === x.name).length
      ] }, x.id)) }),
      /* @__PURE__ */ jsx8("span", { style: { flex: 1 } }),
      /* @__PURE__ */ jsx8("button", { className: `${platform_default.miniBtn} ${platform_default.miniPrimary}`, onClick: () => setEdit({ ...blank2(), cat: c.name }), children: "\uFF0B \u521B\u5EFA\u52A9\u7406" })
    ] }),
    /* @__PURE__ */ jsx8("div", { className: platform_default.scroll, style: { overflowY: "auto", flex: 1 }, children: c.id === "biz" && !customAgents.length && !overrideAgents.length ? /* @__PURE__ */ jsxs7("div", { className: platform_default.card, style: { textAlign: "center", padding: 32 }, children: [
      /* @__PURE__ */ jsx8("div", { style: { fontSize: 26, marginBottom: 6 }, children: "\u{1F5C4}\uFE0F" }),
      /* @__PURE__ */ jsx8("div", { style: { color: "#047857", fontWeight: 700 }, children: "\u4E1A\u52A1\u52A9\u7406 \xB7 \u6682\u65E0\u5E2D\u4F4D" }),
      /* @__PURE__ */ jsx8("div", { className: platform_default.dim, style: { marginTop: 4 }, children: "\u70B9\u53F3\u4E0A\u300C\uFF0B \u521B\u5EFA\u52A9\u7406\u300D\u5373\u53EF\u81EA\u7531\u521B\u5EFA\uFF08\u5BF9\u6807 Multica \u667A\u80FD\u4F53\u521B\u5EFA\uFF09" })
    ] }) : /* @__PURE__ */ jsxs7("div", { className: platform_default.grid, style: { gridTemplateColumns: "repeat(auto-fill, minmax(320px, 1fr))", marginBottom: 12 }, children: [
      customAgents.map((a) => /* @__PURE__ */ jsx8(AgCard, { ag: a }, a.id)),
      overrideAgents.map((id) => /* @__PURE__ */ jsx8(AgCard, { id, ov: true }, id)),
      plainSeats.map((id) => /* @__PURE__ */ jsx8(AgCard, { id }, id))
    ] }) }),
    edit ? /* @__PURE__ */ jsx8("div", { className: platform_default.modalMask, onClick: (e) => {
      if (e.target === e.currentTarget) setEdit(null);
    }, children: /* @__PURE__ */ jsxs7("div", { className: platform_default.modal, children: [
      /* @__PURE__ */ jsxs7("div", { className: platform_default.modalHead, children: [
        edit.id ? "\u7F16\u8F91\u52A9\u7406" : "\u521B\u5EFA\u52A9\u7406",
        /* @__PURE__ */ jsx8("button", { className: platform_default.xbtn, onClick: () => setEdit(null), children: "\u2715" })
      ] }),
      /* @__PURE__ */ jsxs7("div", { className: platform_default.modalBody, children: [
        /* @__PURE__ */ jsxs7("div", { className: platform_default.formRow, children: [
          /* @__PURE__ */ jsx8("div", { className: platform_default.formLabel, children: "\u540D\u79F0 *" }),
          /* @__PURE__ */ jsx8("input", { className: platform_default.formInp, value: edit.name, placeholder: "\u5DE5\u4F5C\u533A\u5185\u552F\u4E00", onChange: (e) => setEdit({ ...edit, name: e.target.value }) })
        ] }),
        /* @__PURE__ */ jsxs7("div", { className: platform_default.formRow, children: [
          /* @__PURE__ */ jsx8("div", { className: platform_default.formLabel, children: "\u63CF\u8FF0" }),
          /* @__PURE__ */ jsx8("input", { className: platform_default.formInp, value: edit.desc, placeholder: "\u7ED9\u56E2\u961F\u770B\u7684\u7B80\u4ECB\uFF08\u4E0D\u8FDB\u5165\u63D0\u793A\u8BCD\uFF09", onChange: (e) => setEdit({ ...edit, desc: e.target.value }) })
        ] }),
        /* @__PURE__ */ jsxs7("div", { className: platform_default.formRow, children: [
          /* @__PURE__ */ jsx8("div", { className: platform_default.formLabel, children: "\u5206\u7C7B" }),
          /* @__PURE__ */ jsx8("div", { className: platform_default.chipSel, children: ASSISTANT_CATS.map((x) => /* @__PURE__ */ jsx8("span", { className: `${platform_default.chipOpt} ${edit.cat === x.name ? platform_default.chipOptOn : ""}`, onClick: () => setEdit({ ...edit, cat: x.name }), children: x.name }, x.id)) })
        ] }),
        /* @__PURE__ */ jsxs7("div", { className: platform_default.formRow, children: [
          /* @__PURE__ */ jsx8("div", { className: platform_default.formLabel, children: "\u6A21\u578B" }),
          /* @__PURE__ */ jsx8("select", { className: platform_default.formSel, value: edit.model, onChange: (e) => setEdit({ ...edit, model: e.target.value }), children: MODELS.map((m) => /* @__PURE__ */ jsxs7("option", { value: m.id, children: [
            m.id,
            "\uFF08",
            m.tier,
            "\u6863\xB7",
            m.use,
            "\uFF09"
          ] }, m.id)) })
        ] }),
        /* @__PURE__ */ jsxs7("div", { className: platform_default.formRow, children: [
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
        /* @__PURE__ */ jsxs7("div", { className: platform_default.formRow, children: [
          /* @__PURE__ */ jsx8("div", { className: platform_default.formLabel, children: "\u7ED1\u5B9A\u77E5\u8BC6" }),
          /* @__PURE__ */ jsx8("div", { className: platform_default.chipSel, children: KNOWS.map((k2) => /* @__PURE__ */ jsxs7(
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
        /* @__PURE__ */ jsxs7("div", { className: platform_default.formRow, children: [
          /* @__PURE__ */ jsx8("div", { className: platform_default.formLabel, children: "\u6307\u4EE4" }),
          /* @__PURE__ */ jsx8("textarea", { className: platform_default.formTa, value: edit.instructions, placeholder: STARTER_HINT, onChange: (e) => setEdit({ ...edit, instructions: e.target.value }) })
        ] }),
        /* @__PURE__ */ jsxs7("div", { className: platform_default.formRow, children: [
          /* @__PURE__ */ jsx8("div", { className: platform_default.formLabel, children: "\u5F00\u573A\u5EFA\u8BAE" }),
          /* @__PURE__ */ jsxs7("div", { style: { display: "flex", flexDirection: "column", gap: 5 }, children: [
            [0, 1, 2].map((i) => /* @__PURE__ */ jsxs7("div", { style: { display: "flex", gap: 5 }, children: [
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
        /* @__PURE__ */ jsxs7("div", { className: platform_default.formRow, children: [
          /* @__PURE__ */ jsx8("div", { className: platform_default.formLabel, children: "Access" }),
          /* @__PURE__ */ jsx8("div", { className: platform_default.chipSel, children: ["\u4EC5\u81EA\u5DF1", "\u6574\u4E2A\u5DE5\u4F5C\u533A", "\u6307\u5B9A\u6210\u5458"].map((a) => /* @__PURE__ */ jsx8("span", { className: `${platform_default.chipOpt} ${edit.access === a ? platform_default.chipOptOn : ""}`, onClick: () => setEdit({ ...edit, access: a }), children: a }, a)) })
        ] }),
        /* @__PURE__ */ jsxs7("div", { className: platform_default.formRow, children: [
          /* @__PURE__ */ jsx8("div", { className: platform_default.formLabel, children: "\u5E76\u53D1\u4E0A\u9650" }),
          /* @__PURE__ */ jsx8("input", { className: platform_default.formInp, style: { width: 110 }, type: "number", min: 1, value: edit.concurrency, onChange: (e) => setEdit({ ...edit, concurrency: Number(e.target.value) || 6 }) })
        ] })
      ] }),
      /* @__PURE__ */ jsxs7("div", { className: platform_default.modalFoot, children: [
        /* @__PURE__ */ jsx8("button", { className: `${platform_default.miniBtn} ${platform_default.miniGhost}`, onClick: () => setEdit(null), children: "\u53D6\u6D88" }),
        /* @__PURE__ */ jsx8("button", { className: `${platform_default.miniBtn} ${platform_default.miniPrimary}`, onClick: save, children: "\u4FDD\u5B58" })
      ] })
    ] }) }) : null
  ] });
}

// src/libs/registry.ts
function buildRegistry(raw) {
  return {
    ...raw,
    wfMap: Object.fromEntries(raw.workflows.map((w) => [w.id, w])),
    seatMap: Object.fromEntries(raw.seats.map((s) => [s.id, s])),
    skillMap: Object.fromEntries(raw.skills.map((s) => [s.id, s])),
    knowMap: Object.fromEntries(raw.knows.map((k2) => [k2.id, k2])),
    toolIds: raw.tools.map((t) => t.id),
    knownKnows: [...raw.knows.map((k2) => k2.id), "\u5B98\u65B9\u6A21\u677F\u539F\u4EF6"]
  };
}
function bellePack() {
  const flag = (id) => {
    const f = {};
    if (id === "S8" || id === "S9") {
      f.needAssert = true;
      f.assertAnchor = { id: "K18", version: "A0-20261110" };
    }
    if (id === "S9") f.qaGate = true;
    if (id === "S0") f.wantsDomainPack = true;
    if (id === "S4") f.finalManual = true;
    f.phase = id === "S9" ? "qa" : id === "S11" || id === "S12" ? "other" : "produce";
    return f;
  };
  const workflows = WORKFLOWS.map((w) => ({ ...w, ...flag(w.id) }));
  return buildRegistry({
    packName: "\u767E\u4E3D\u6570\u636E\u76EE\u5F55\u91CD\u6784\u5305",
    workflows,
    seats: SEATS.map((s) => ({ ...s })),
    skills: SKILLS.map((s) => ({ ...s })),
    knows: KNOWS.map((k2) => ({ ...k2 })),
    tools: TOOLS.map((t) => ({ ...t })),
    models: MODELS.map((m) => ({ ...m })),
    scenarios: [
      { name: "\u6302\u8F7D\u6279", ids: ["S0", "S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8", "S9", "S10"] },
      { name: "\u8F7B\u91CF\u6279", ids: ["S1", "S8", "S9"] },
      { name: "\u5168\u68C0", ids: WORKFLOWS.map((w) => w.id) }
    ],
    redlines: REDLINES.map((r2) => ({ ...r2 })),
    domains: [...DOMAINS],
    heuristics: {
      defaultSeat: "catalog-lead",
      qaStations: ["S9"],
      k19Points: [[76, 13], [72, 8], [292, 13], [224, 11]]
    }
  });
}
var ACTIVE = null;
var WSKEY = "default";
var KEY = () => `dgp-registry-${WSKEY}`;
function initRegistry(ws) {
  WSKEY = ws || "default";
  try {
    const raw = localStorage.getItem(KEY());
    if (raw) {
      ACTIVE = buildRegistry(JSON.parse(raw));
      return ACTIVE;
    }
  } catch {
  }
  ACTIVE = bellePack();
  return ACTIVE;
}

// src/panels/console.tsx
import { jsx as jsx9, jsxs as jsxs8 } from "react/jsx-runtime";
var NAV = [
  { id: "dash", icon: "\u{1F4CA}", label: "\u9A7E\u9A76\u8231", sub: "\u4F53\u7CFB\u5065\u5EB7\xB7\u4E09\u8272\u5206\u6D41" },
  { id: "orchest", icon: "\u{1F39B}", label: "\u4EFB\u52A1\u4E2D\u5FC3", sub: "\u62D6\u62FD\u7F16\u6392\xB7\u5B9E\u65F6\u9A8C\u8BC1" },
  { id: "experts", icon: "\u{1F465}", label: "\u52A9\u7406\u4E2D\u5FC3", sub: `\u4E1A\u52A1\xB7\u7BA1\u7406\xB7\u5206\u5DE5` },
  { id: "capability", icon: "\u{1F9F0}", label: "\u80FD\u529B\u4E2D\u5FC3", sub: "\u80FD\u529B\xB7\u77E5\u8BC6\xB7\u4EFB\u52A1\xB7\u6A21\u578B" }
];
function ConsolePanel(_props) {
  initRegistry(_props.workspaceId);
  const [view, setView] = useState8("dash");
  return /* @__PURE__ */ jsxs8("div", { className: platform_default.app, style: { height: "100vh" }, children: [
    /* @__PURE__ */ jsxs8("div", { className: platform_default.topbar, children: [
      /* @__PURE__ */ jsx9("span", { className: platform_default.brand, children: "\u25C6 \u6570\u636E\u5DE5\u4F5C\u53F0" }),
      /* @__PURE__ */ jsx9("span", { className: platform_default.topdim, children: "\u777F\u6CBBOPT\u63A8\u7406\u7248\u8BBE\u8BA1 \xD7 \u81EA\u5BB6\u4F53\u7CFB\u6D3B\u6837\u672C" }),
      /* @__PURE__ */ jsxs8("div", { className: platform_default.topRight, children: [
        /* @__PURE__ */ jsxs8("span", { className: platform_default.pill, children: [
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
    /* @__PURE__ */ jsxs8("div", { className: platform_default.mainBody, children: [
      /* @__PURE__ */ jsxs8("nav", { className: platform_default.nav, children: [
        /* @__PURE__ */ jsx9("div", { className: platform_default.navSub, children: "\u5E73\u53F0\u6A21\u5757" }),
        NAV.map((n) => /* @__PURE__ */ jsxs8("button", { className: `${platform_default.navItem} ${view === n.id ? platform_default.navItemActive : ""}`, onClick: () => setView(n.id), children: [
          /* @__PURE__ */ jsx9("span", { className: platform_default.navIcon, children: n.icon }),
          /* @__PURE__ */ jsxs8("span", { children: [
            /* @__PURE__ */ jsx9("div", { children: n.label }),
            /* @__PURE__ */ jsx9("div", { className: platform_default.dim, style: { fontSize: 10 }, children: n.sub })
          ] })
        ] }, n.id)),
        /* @__PURE__ */ jsx9("div", { className: platform_default.navSub, style: { marginTop: "auto" }, children: "\u8BBE\u8BA1\u5F8B" }),
        /* @__PURE__ */ jsxs8("div", { className: platform_default.dim, style: { fontSize: 10, padding: "0 10px 6px" }, children: [
          "\u8D44\u6E90\u7981\u6B62\u5E73\u94FA\xB7\u4E24\u7EA7\u5BFB\u5740",
          /* @__PURE__ */ jsx9("br", {}),
          "\u4EBA\u53EA\u770B\u4E09\u7C7B\u5361\xB7\u4E09\u8272\u5206\u6D41",
          /* @__PURE__ */ jsx9("br", {}),
          "\u4EA4\u4ED8\u5FC5\u7ECF\u4EBA\u786E\u8BA4\u62C5\u8D23",
          /* @__PURE__ */ jsx9("br", {}),
          "trace_id \u7B2C\u4E00\u5929\u5C31\u6709"
        ] })
      ] }),
      /* @__PURE__ */ jsxs8("main", { className: `${platform_default.main} ${platform_default.scroll}`, children: [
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
