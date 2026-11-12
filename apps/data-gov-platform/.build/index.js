// src/index.tsx
import { useState as useState6 } from "react";
import { navigateApp } from "@knodo/ui";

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
  navItem: "platform_navItem",
  navItemActive: "platform_navItemActive",
  navSub: "platform_navSub",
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
  scroll: "platform_scroll",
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
  dotC: "platform_dotC",
  triBar: "platform_triBar",
  triLegend: "platform_triLegend",
  fmRow: "platform_fmRow",
  tcWrap: "platform_tcWrap",
  taskItem: "platform_taskItem",
  taskItemActive: "platform_taskItemActive",
  stateBadge: "platform_stateBadge",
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
  confBadge: "platform_confBadge",
  selWarn: "platform_selWarn",
  resGrid: "platform_resGrid",
  groupItem: "platform_groupItem",
  groupItemActive: "platform_groupItemActive",
  seatCard: "platform_seatCard",
  kv: "platform_kv",
  boundary: "platform_boundary",
  domTile: "platform_domTile",
  domTileActive: "platform_domTileActive",
  skillCard: "platform_skillCard",
  fiveEl: "platform_fiveEl",
  kTable: "platform_kTable",
  layerPill: "platform_layerPill",
  tabs: "platform_tabs",
  tab: "platform_tab",
  tabActive: "platform_tabActive",
  inputRow: "platform_inputRow",
  inp: "platform_inp",
  qbtn: "platform_qbtn"
};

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
var SEAT_GROUPS = [
  { id: "G0", name: "\u6CBB\u7406\u4E2D\u67A2\uFF08\u6307\u6325\u7EC4\uFF09", lead: "catalog-lead", desc: "\u4EFB\u52A1\u62C6\u89E3\xB7\u4E13\u5BB6\u5339\u914D\xB7\u6280\u80FD\u88C5\u914D\xB7\u77E5\u8BC6\u6302\u8F7D\xB7\u552F\u4E00\u51B2\u7A81\u88C1\u51B3\u4F4D", seats: ["catalog-lead", "architect", "vice-lead-quality"] },
  { id: "G1", name: "\u5DE5\u5E8F\u6267\u884C\u7EC4", lead: "table-profiler", desc: "S0-S8 \u4EA7\u7EBF\u516D\u9053\u5DE5\u5E8F\u4E13\u5E2D\uFF08\u5224\u65AD+\u4EA4\u4ED8\u7269\uFF09", seats: ["table-profiler", "meta-completer", "object-matcher", "logic-modeler", "mount-matcher", "template-formatter"] },
  { id: "G2", name: "\u8D28\u91CF\u95F8\u95E8\u7EC4", lead: "qc-auditor", desc: "\u72EC\u7ACB\u8D28\u68C0\xB7maker-checker\u4E09\u5F02\uFF08\u5F02\u6A21\u578B/\u5F02\u4E0A\u4E0B\u6587/\u5F02\u5224\u636E\uFF09", seats: ["qc-auditor", "qc-2"] },
  { id: "G3", name: "\u4FEE\u590D\u7EC4", lead: "fix-runner", desc: "\u6309\u8D28\u68C0\u5FC5\u6539\u6E05\u5355\u9010\u6761\u8FD4\u5DE5\xB7\u53EA\u6539\u8981\u6C42\u6539\u7684", seats: ["fix-runner", "fix-runner-2"] },
  { id: "G4", name: "\u673A\u52A8\u7EC4", lead: "flex-executor-2", desc: "\u6280\u80FD\u5305\u4E34\u65F6\u6388\u4E88/\u6536\u56DE\xB7G20\u770B\u677F\u6D3E\u5C97", seats: ["flex-executor-2"] },
  { id: "G5", name: "\u670D\u52A1\u7EC4", lead: "Mika", desc: "\u524D\u53F0\u5206\u62E3\xB7\u65E5\u62A5\xB7\u975E\u751F\u4EA7\u94FE\u670D\u52A1\u57DF", seats: ["Mika"] }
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
var KNOW_LAYERS = [
  { id: "L1", name: "L1 \u7CBE\u5EFA\u5C42", desc: "\u6DF1\u5EA6\u52A0\u5DE5\xB7\u5E26\u7248\u672C\u53F7\u4E0E\u8D28\u68C0\u8BB0\u5F55\xB7\u7ED3\u6784\u5316\u68C0\u7D22", knowIds: ["K01", "K02", "K03", "K05", "K16", "K18", "K19"] },
  { id: "L2", name: "L2 \u805A\u5408\u5C42", desc: "\u805A\u5408\u5F62\u6001\xB7\u5168\u6587\u68C0\u7D22\xB7\u6309\u9700\u6302\u8F7D", knowIds: ["K04", "K06", "K14", "evals-golden"] },
  { id: "L3", name: "L3 \u79C1\u57DF\u5C42", desc: "\u57DF\u6CE8\u5165\u5EFA\u8BBE\xB7\u6DF7\u5408\u68C0\u7D22\xB7\u4E0D\u51FA\u5BA2\u6237\u57DF", knowIds: ["domain-pack"] }
];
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

// src/views/Dashboard.tsx
import { jsx, jsxs } from "react/jsx-runtime";
var stateCount = (s) => TASKS.filter((t) => t.state === s).length;
var STATES = ["\u5F85\u786E\u8BA4", "\u88C5\u914D\u4E2D", "\u6392\u961F", "\u6267\u884C\u4E2D", "\u7B49\u5F85\u6F84\u6E05", "\u91CD\u8BD5\u4E2D", "\u5931\u8D25\u5F85\u63A5\u7BA1", "\u5DF2\u5B8C\u6210\u5F85\u5BA1\u5B9A", "\u5DF2\u4EA4\u4ED8"];
var g = TASKS.reduce((a, t) => a + t.green, 0);
var y = TASKS.reduce((a, t) => a + t.yellow, 0);
var r = TASKS.reduce((a, t) => a + t.red, 0);
var tot = Math.max(1, g + y + r);
function Dashboard() {
  return /* @__PURE__ */ jsxs("div", { className: `${platform_default.dashGrid} ${platform_default.scroll}`, children: [
    /* @__PURE__ */ jsxs("div", { className: platform_default.card, style: { gridColumn: "span 12" }, children: [
      /* @__PURE__ */ jsxs("div", { className: platform_default.cardTitle, children: [
        "\u4F53\u7CFB\u5065\u5EB7 \xB7 1\xD7M\xD7N\xB2\xD7K\xD7C \u8BDA\u5B9E\u516C\u5F0F",
        /* @__PURE__ */ jsx("span", { className: platform_default.dim, children: "\u4E58\u6CD5\u6700\u6B8B\u9177\u7684\u6027\u8D28\uFF1A1000\xD70=0 \u2014\u2014 \u77E5\u8BC6K\u4E0E\u6BD4\u8F83\u5668C\u4E0D\u5728\u5B98\u65B9\u516C\u5F0F\u91CC\uFF0C\u5374\u90FD\u80FD\u8BA9\u5168\u5F0F\u5F52\u96F6\uFF0812E\uFF09" })
      ] }),
      /* @__PURE__ */ jsx("div", { className: platform_default.factors, children: FACTORS.map((f) => /* @__PURE__ */ jsxs("div", { className: `${platform_default.factor} ${f.light === "yellow" || f.light === "red" ? platform_default.redf : ""}`, children: [
        /* @__PURE__ */ jsx("div", { className: platform_default.f, children: f.f }),
        /* @__PURE__ */ jsxs("div", { style: { fontWeight: 600 }, children: [
          f.name,
          " \xB7 ",
          f.value
        ] }),
        /* @__PURE__ */ jsx("div", { className: platform_default.dim, children: f.metric }),
        f.note ? /* @__PURE__ */ jsxs("div", { className: platform_default.dim, style: { color: "#ffc94d" }, children: [
          "\u26A0 ",
          f.note
        ] }) : null,
        /* @__PURE__ */ jsxs("div", { className: platform_default.dim, children: [
          "\u6E05\u96F6\u6761\u4EF6\uFF1A",
          f.zero
        ] })
      ] }, f.f)) })
    ] }),
    /* @__PURE__ */ jsxs("div", { className: platform_default.card, style: { gridColumn: "span 6" }, children: [
      /* @__PURE__ */ jsxs("div", { className: platform_default.cardTitle, children: [
        "\u77E5\u8BC6\u5E93\u5065\u5EB7\u5EA6\u4E09\u6307\u6807",
        /* @__PURE__ */ jsx("span", { className: platform_default.dim, children: "\u6CBB\u7406\u5E73\u53F0\u5148\u6CBB\u7406\u81EA\u5DF1\u7684\u77E5\u8BC6\uFF0812D\uFF09" })
      ] }),
      /* @__PURE__ */ jsx("div", { className: platform_default.healthRow, children: KNOW_HEALTH.map((h) => /* @__PURE__ */ jsxs("div", { className: `${platform_default.health} ${h.pass ? "" : platform_default.bad}`, children: [
        /* @__PURE__ */ jsx("div", { className: platform_default.v, children: h.value }),
        /* @__PURE__ */ jsxs("div", { style: { fontWeight: 600 }, children: [
          h.id,
          " ",
          /* @__PURE__ */ jsxs("span", { className: platform_default.dim, children: [
            "\u8B66\u6212\u7EBF",
            h.line
          ] })
        ] }),
        /* @__PURE__ */ jsx("div", { className: platform_default.dim, children: h.note })
      ] }, h.id)) })
    ] }),
    /* @__PURE__ */ jsxs("div", { className: platform_default.card, style: { gridColumn: "span 6" }, children: [
      /* @__PURE__ */ jsxs("div", { className: platform_default.cardTitle, children: [
        "\u7F6E\u4FE1\u5EA6\u4E09\u6BB5\u5206\u6D41",
        /* @__PURE__ */ jsx("span", { className: platform_default.dim, children: "\u4EBA=\u6BD4\u8F83\u5668\u5E26\u5BBD4\xB11\u8DEF\uFF0C\u53EA\u6536\u4E09\u7C7B\u5361\uFF0812B\uFF09" })
      ] }),
      /* @__PURE__ */ jsxs("div", { className: platform_default.triBar, children: [
        /* @__PURE__ */ jsx("div", { style: { width: `${g / tot * 100}%`, background: "#37e05a" }, children: g }),
        /* @__PURE__ */ jsx("div", { style: { width: `${y / tot * 100}%`, background: "#ffc94d" }, children: y }),
        /* @__PURE__ */ jsx("div", { style: { width: `${r / tot * 100}%`, background: "#ff5d5d" }, children: r })
      ] }),
      /* @__PURE__ */ jsx("div", { className: platform_default.triLegend, children: CONF.bands.map((b) => /* @__PURE__ */ jsxs("span", { children: [
        /* @__PURE__ */ jsx("span", { className: platform_default.dotC, style: { background: b.color } }),
        b.range,
        " ",
        b.action
      ] }, b.id)) }),
      /* @__PURE__ */ jsxs("div", { className: platform_default.dim, style: { marginTop: 6 }, children: [
        "\u4EBA\u53EA\u6536\uFF1A",
        CONF.humanOnly.join(" / "),
        " \uFF5C \u9608\u503C\u6309\u57DF\u914D\u7F6E\uFF08metadata 0.8/0.6 \xB7 \u4E3B\u6570\u636E 0.95/0.75\uFF09"
      ] })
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
        "\u88C1\u5B9A\u4E0E\u6C89\u6DC0",
        /* @__PURE__ */ jsx("span", { className: platform_default.dim, children: "\u88C1\u5B9A\u53F0\u8D26\u2192\u89C4\u5219\u5E93\u2192\u673A\u5668\u76F4\u5224" })
      ] }),
      /* @__PURE__ */ jsxs("div", { className: platform_default.kv, children: [
        /* @__PURE__ */ jsxs("div", { children: [
          /* @__PURE__ */ jsx("b", { children: "\u88C1\u51B3\u541E\u5410" }),
          "\uFF1A",
          ADJ_STATS.hourly,
          "\uFF0816h/41\u88C1\u5B9A\u5B9E\u6D4B\u57FA\u7EBF\uFF09"
        ] }),
        /* @__PURE__ */ jsxs("div", { children: [
          /* @__PURE__ */ jsx("b", { children: "\u5DF2\u6C89\u6DC0\u88C1\u5B9A" }),
          "\uFF1A",
          ADJ_STATS.precipitated,
          " \u6761 \u2192 \u89C4\u5219\u5E93",
          REG_SUM.rules,
          "\u6761"
        ] }),
        /* @__PURE__ */ jsxs("div", { children: [
          /* @__PURE__ */ jsx("b", { children: "\u673A\u5668\u76F4\u5224\u7387" }),
          "\uFF1A",
          ADJ_STATS.machineRate,
          "\uFF089\u9898\u88C1\u5B9A\u540E\uFF09"
        ] }),
        /* @__PURE__ */ jsxs("div", { children: [
          /* @__PURE__ */ jsx("b", { children: "\u770B\u677F\u54E8\u5175" }),
          "\uFF1A",
          ADJ_STATS.goldCard
        ] })
      ] }),
      /* @__PURE__ */ jsx("div", { className: platform_default.cardTitle, style: { marginTop: 10 }, children: "\u5931\u8D25\u5B57\u5178 FM-x.y" }),
      FAIL_DICT.map((f) => /* @__PURE__ */ jsxs("div", { className: platform_default.fmRow, children: [
        /* @__PURE__ */ jsxs("span", { children: [
          f.id,
          " ",
          f.name
        ] }),
        /* @__PURE__ */ jsxs("span", { className: platform_default.dim, children: [
          "\xD7",
          f.count,
          " \uFF5C \u5B88\u95E8\uFF1A",
          f.guard
        ] })
      ] }, f.id))
    ] })
  ] });
}

// src/views/TaskCenter.tsx
import { useState } from "react";
import { jsx as jsx2, jsxs as jsxs2 } from "react/jsx-runtime";
function StopReport({ t }) {
  return /* @__PURE__ */ jsxs2("div", { className: platform_default.stopReport, children: [
    /* @__PURE__ */ jsx2("div", { style: { color: "#ff5d5d", fontWeight: 700, marginBottom: 4 }, children: "\u23F9 \u505C\u6B62\u62A5\u544A\uFF08\u4E09\u8282 \xB7 L2\u505C\u6EDE\u7194\u65AD\uFF09" }),
    /* @__PURE__ */ jsxs2("div", { children: [
      /* @__PURE__ */ jsx2("b", { children: "\u2460 \u4ECD\u5931\u8D25\u9879" }),
      "\uFF1A",
      t.note || "\u2014"
    ] }),
    /* @__PURE__ */ jsxs2("div", { children: [
      /* @__PURE__ */ jsx2("b", { children: "\u2461 \u5DF2\u5C1D\u8BD5\u4FEE\u590D" }),
      "\uFF1ARETRY-3 \u5185\u81EA\u6108\u4E24\u8F6E\uFF08\u8865\u4E2D\u6587\u540D/\u8BCD\u6839\u56DE\u586B\uFF09\uFF0C\u5747\u590D\u7EA2"
    ] }),
    /* @__PURE__ */ jsxs2("div", { children: [
      /* @__PURE__ */ jsx2("b", { children: "\u2462 \u963B\u585E\u70B9\u5224\u65AD" }),
      "\uFF1A\u4E0A\u6E38\u6E90\u6587\u4EF6\u7F3A\u4E2D\u6587\u540D\u5217\uFF0C\u8D85\u51FA\u6267\u884C\u5E2D\u6743\u9650 \u2192 \u8F6C\u4EBA\u5DE5\u63A5\u7BA1\uFF08\u7ED3\u6784\u5316\u4EA4\u63A5\uFF09"
    ] }),
    /* @__PURE__ */ jsx2("div", { className: platform_default.dim, style: { marginTop: 4 }, children: "\u4E09\u7EA2\u7EBF\uFF1A\u4E0D\u5728\u65E0checker\u8F93\u51FA\u65F6\u62A5\u6210\u529F \xB7 \u4E0D\u5F31\u5316\u68C0\u67E5\u6C42\u7EFF\u706F \xB7 \u4E0D\u6539checker\u767D\u540D\u5355" })
  ] });
}
function TaskCenter() {
  const [sel, setSel] = useState(TASKS[0].id);
  const t = TASKS.find((x) => x.id === sel) || TASKS[0];
  const logs = CLI_LOGS[t.id] || [];
  return /* @__PURE__ */ jsxs2("div", { className: platform_default.tcWrap, style: { height: "100%" }, children: [
    /* @__PURE__ */ jsx2("div", { className: `${platform_default.scroll}`, style: { overflowY: "auto", paddingRight: 4 }, children: TASKS.map((x) => /* @__PURE__ */ jsxs2("div", { className: `${platform_default.taskItem} ${x.id === sel ? platform_default.taskItemActive : ""}`, onClick: () => setSel(x.id), children: [
      /* @__PURE__ */ jsxs2("div", { style: { display: "flex", justifyContent: "space-between", gap: 6 }, children: [
        /* @__PURE__ */ jsx2("span", { style: { fontWeight: 600 }, children: x.name }),
        /* @__PURE__ */ jsx2("span", { className: platform_default.stateBadge, style: { background: STATE_COLOR[x.state] }, children: x.state })
      ] }),
      /* @__PURE__ */ jsxs2("div", { className: platform_default.dim, children: [
        x.id,
        " \xB7 ",
        x.domain,
        " \xB7 ",
        x.tables,
        "\u8868 \xB7 trace ",
        x.trace
      ] }),
      /* @__PURE__ */ jsx2("div", { className: platform_default.progressOuter, children: /* @__PURE__ */ jsx2("div", { className: platform_default.progressInner, style: { width: `${x.progress}%` } }) }),
      /* @__PURE__ */ jsxs2("div", { className: platform_default.dim, style: { marginTop: 3 }, children: [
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
    /* @__PURE__ */ jsxs2("div", { className: platform_default.scroll, style: { overflowY: "auto" }, children: [
      /* @__PURE__ */ jsxs2("div", { className: platform_default.card, style: { marginBottom: 10 }, children: [
        /* @__PURE__ */ jsxs2("div", { className: platform_default.cardTitle, children: [
          t.name,
          /* @__PURE__ */ jsxs2("span", { className: platform_default.dim, children: [
            t.id,
            " \xB7 trace_id ",
            t.trace,
            "\uFF08\u4EFB\u52A1\u2192\u8C03\u7528\u2192\u5BA1\u8BA1\u4E09\u7EA7\u8DF3\u8F6C\u952E\uFF09"
          ] })
        ] }),
        /* @__PURE__ */ jsxs2("div", { className: platform_default.row, children: [
          /* @__PURE__ */ jsxs2("span", { className: platform_default.tag, children: [
            t.domain,
            "\u57DF"
          ] }),
          /* @__PURE__ */ jsxs2("span", { className: platform_default.tag, children: [
            t.tables,
            "\u8868"
          ] }),
          /* @__PURE__ */ jsx2("span", { className: platform_default.stateBadge, style: { background: STATE_COLOR[t.state] }, children: t.state }),
          /* @__PURE__ */ jsxs2("span", { className: platform_default.tagC + " " + platform_default.tag, children: [
            "\u8FDB\u5EA6 ",
            t.progress,
            "%"
          ] }),
          /* @__PURE__ */ jsxs2("span", { className: platform_default.dim, children: [
            "\u6B7B\u7EBF ",
            t.deadline
          ] })
        ] }),
        t.note ? /* @__PURE__ */ jsxs2("div", { className: platform_default.dim, style: { marginTop: 6 }, children: [
          "\u26A0 ",
          t.note
        ] }) : null
      ] }),
      /* @__PURE__ */ jsxs2("div", { className: platform_default.card, style: { marginBottom: 10 }, children: [
        /* @__PURE__ */ jsx2("div", { className: platform_default.cardTitle, children: "\u56DB\u5217\u88C5\u914D \xB7 \u6B65\u9AA4\xD7\u4E13\u5BB6\xD7\u6280\u80FD\xD7\u77E5\u8BC6\u6302\u8F7D\uFF0812A\uFF09" }),
        /* @__PURE__ */ jsxs2("table", { className: platform_default.assemblyTbl, children: [
          /* @__PURE__ */ jsx2("thead", { children: /* @__PURE__ */ jsxs2("tr", { children: [
            /* @__PURE__ */ jsx2("th", { children: "\u6B65\u9AA4" }),
            /* @__PURE__ */ jsx2("th", { children: "\u4E13\u5BB6(\u4E3B\u8D23\u5E2D)" }),
            /* @__PURE__ */ jsx2("th", { children: "\u6280\u80FD" }),
            /* @__PURE__ */ jsx2("th", { children: "\u77E5\u8BC6\u6302\u8F7D" }),
            /* @__PURE__ */ jsx2("th", { children: "\u4EA7\u51FA" })
          ] }) }),
          /* @__PURE__ */ jsx2("tbody", { children: t.stations.map((s) => {
            const w = WF_MAP[s];
            const b = w ? { seats: w.seats, skills: w.skills, knowledge: w.knowledge } : null;
            return b ? /* @__PURE__ */ jsxs2("tr", { children: [
              /* @__PURE__ */ jsxs2("td", { children: [
                s,
                " ",
                w.name
              ] }),
              /* @__PURE__ */ jsx2("td", { children: b.seats.map((x) => SEAT_MAP[x]?.name || x).join("\uFF0C") }),
              /* @__PURE__ */ jsx2("td", { children: b.skills.join(",") || "\u2014" }),
              /* @__PURE__ */ jsx2("td", { children: b.knowledge.map((k2) => `${k2.id}@${k2.version}`).join(";") || "\u2014" }),
              /* @__PURE__ */ jsx2("td", { children: w.outputs })
            ] }, s) : null;
          }) })
        ] })
      ] }),
      /* @__PURE__ */ jsxs2("div", { className: platform_default.card, style: { marginBottom: 10 }, children: [
        /* @__PURE__ */ jsxs2("div", { className: platform_default.cardTitle, children: [
          "CLI \u5951\u7EA6\u4E94\u6BB5\u5F0F \xB7 \u8C03\u7528\u6D41\u6C34/\u5BA1\u8BA1\u7EBF",
          /* @__PURE__ */ jsx2("span", { className: platform_default.dim, children: "code / data / meta.trace_id / auth_subject / cli_version" })
        ] }),
        logs.length ? logs.map((l, i) => /* @__PURE__ */ jsxs2("div", { className: platform_default.cliRow, children: [
          /* @__PURE__ */ jsxs2("span", { className: l.code === 0 ? platform_default.code0 : l.code === 2 ? platform_default.code2 : platform_default.code1, children: [
            "[",
            l.time,
            "] exit=",
            l.code
          ] }),
          " ",
          l.cmd,
          " \u2014 ",
          /* @__PURE__ */ jsx2("span", { style: { color: "#9fd8ab" }, children: l.msg }),
          /* @__PURE__ */ jsxs2("div", { className: platform_default.dim, children: [
            "data: ",
            l.data
          ] }),
          /* @__PURE__ */ jsxs2("div", { className: platform_default.dim, children: [
            "meta: trace_id=",
            l.trace,
            " \xB7 ",
            l.dur,
            "ms \xB7 ",
            l.ver,
            " \xB7 ",
            l.who
          ] })
        ] }, i)) : /* @__PURE__ */ jsx2("div", { className: platform_default.dim, children: "\u8BE5\u4EFB\u52A1\u5C1A\u65E0\u8C03\u7528\u6D41\u6C34" })
      ] }),
      t.state === "\u5931\u8D25\u5F85\u63A5\u7BA1" ? /* @__PURE__ */ jsx2(StopReport, { t }) : null
    ] })
  ] });
}

// src/views/Orchest.tsx
import { useRef, useState as useState2 } from "react";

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
    history: []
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
function normStations(st) {
  const order = {};
  WORKFLOWS.forEach((w, i) => order[w.id] = i);
  st.stations.sort((a, b) => (order[a] ?? 99) - (order[b] ?? 99));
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
function progress(st) {
  const sel = st.stations;
  if (!sel.length) return { resource: 0, flow: 0 };
  const dims = ["seats", "skills", "knowledge", "rules", "tier"];
  let filled = 0, total = 0;
  for (const s of sel) {
    const b = st.bind[s] || {};
    for (const d of dims) {
      let need = 1, got = 0;
      if (d === "tier") {
        need = 1;
        got = b.tier ? 1 : 0;
      } else if (d === "rules") {
        need = 1;
        got = (b.rules || []).length;
      } else if (d === "knowledge") {
        need = WF_MAP[s].knowledge.length;
        got = (b.knowledge || []).filter((x) => x.version).length;
      } else if (d === "skills") {
        need = WF_MAP[s].skills.length;
        got = (b.skills || []).length;
      } else {
        need = Math.max(1, WF_MAP[s].seats.length);
        got = (b.seats || []).length;
      }
      if (need <= 0) continue;
      total += need;
      filled += Math.min(got, need);
    }
  }
  const flow = sel.filter((s) => (st.bind[s]?.seats || []).length && (st.bind[s]?.rules || []).length).length / sel.length;
  return { resource: Math.round(filled / Math.max(total, 1) * 100), flow: Math.round(flow * 100) };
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
var RE = {
  task: /^(建任务|新建任务|新任务)/,
  taskName: /^(?:建任务|新建任务|新任务)\s+(\S+)/,
  nTable: /(\d+)\s*表/,
  nTable2: /表数\s*(\d+)/,
  nBare: /\s(\d{2,5})(?:\s|$)/,
  domain: /域\s*([一-龥]{2,6})/,
  add: /^(?:加工序|加|选工序)\s*(.+)$/,
  del: /^(?:减工序|减)\s*(.+)$/,
  seat: /^换席位\s*(S\d{1,2})\s*[=＝]\s*([\w,\-]+)$/,
  skill: /^绑技能\s*(S\d{1,2})\s*[=＝]\s*([\w,\-]+)$/,
  know: /^绑知识\s*(S\d{1,2})\s*[=＝]\s*(.+)$/,
  tables: /^设表数\s*(\d+)$/,
  shards: /^设分片\s*(\d+)$/,
  dbs: /^设跨库\s*(\d+)$/,
  deadline: /^设死线\s*(\d{4}-\d{2}-\d{2})$/,
  domainSet: /^设域\s*([一-龥]{2,4})$/,
  redlineN: /^确认红线\s*(\d)$/,
  scenario: /^场景\s*(挂载批|轻量批|全检)$/,
  inherit: /^沿袭\s*(\S+)$/
};
var QUICK = ["\u5EFA\u4EFB\u52A1 \u7B2C3.0\u6279 300\u8868 \u57DF \u8DE8\u57DF", "\u52A0\u5DE5\u5E8F \u5168\u90E8", "\u573A\u666F \u6302\u8F7D\u6279", "\u573A\u666F \u8F7B\u91CF\u6279", "\u786E\u8BA4\u7EA2\u7EBF", "\u8BBE\u5206\u7247 3", "\u8BBE\u6B7B\u7EBF 2026-11-20", "\u8DD1\u6C99\u76D8", "\u67E5\u7F3A\u53E3", "\u751F\u6210\u6D3E\u53D1\u5355"];
function cmd(st, text, ws) {
  const t = text.trim();
  if (RE.task.test(t)) {
    Object.assign(st, newState());
    const m2 = t.match(RE.taskName);
    st.task = m2 ? m2[1] : "\u672A\u547D\u540D\u4EFB\u52A1";
    const mt = t.match(RE.nTable) || t.match(RE.nTable2) || t.match(RE.nBare);
    if (mt) st.params.tables = parseInt(mt[1], 10);
    const md = t.match(RE.domain);
    if (md && DOMAINS.includes(md[1])) st.params.domain = md[1];
    else for (const d of DOMAINS) if (t.includes(d)) {
      st.params.domain = d;
      break;
    }
    return `\u2705 \u4EFB\u52A1[${st.task}]\u5DF2\u5EFA(\u8868${st.params.tables}/\u57DF${st.params.domain || "\u672A\u8BBE"})\u3002\u4E0B\u4E00\u6B65: \`\u52A0\u5DE5\u5E8F \u5168\u90E8\` \u6216 \`\u573A\u666F \u6302\u8F7D\u6279\``;
  }
  if (/^(重置|清空)$/.test(t)) {
    Object.assign(st, newState());
    return "\u{1F504} \u5DF2\u91CD\u7F6E";
  }
  let m;
  if (m = t.match(RE.add)) {
    const ids = m[1].includes("\u5168\u90E8") ? WORKFLOWS.map((w) => w.id) : m[1].match(/S\d{1,2}/g) || [];
    const add = ids.filter((s) => WF_MAP[s] && !st.stations.includes(s));
    st.stations.push(...add);
    for (const s of add) st.bind[s] = stationBind(s);
    normStations(st);
    return add.length ? `\u2705 \u5DF2\u52A0 ${add.length} \u9053: ${add.join(",")}\uFF08\u9ED8\u8BA4\u4E94\u4EF6\u5957\u5DF2\u5E26\u5165\uFF09` : "\u26A0 \u65E0\u53EF\u52A0\u5DE5\u5E8F(\u7F16\u53F7 S0-S12)";
  }
  if (m = t.match(RE.del)) {
    const ids = m[1].match(/S\d{1,2}/g) || [];
    st.stations = st.stations.filter((s) => !ids.includes(s));
    ids.forEach((s) => delete st.bind[s]);
    return `\u2705 \u5DF2\u51CF: ${ids.join(",")}`;
  }
  if (m = t.match(RE.seat)) {
    const sid = m[1], seats = m[2].split(/[,，]/).filter(Boolean);
    const bad = seats.filter((x) => !SEAT_MAP[x]);
    if (bad.length) return `\u26A0 \u5E2D\u4F4D\u4E0D\u5728\u518C: ${bad.join(",")}\u3002\u5728\u518C: ${Object.keys(SEAT_MAP).join(",")}`;
    if (!st.bind[sid]) return `\u26A0 ${sid} \u672A\u9009,\u5148 \`\u52A0\u5DE5\u5E8F ${sid}\``;
    st.bind[sid].seats = seats;
    const models = tierModels(st.bind[sid]);
    let note = `\u2705 ${sid} \u5E2D\u4F4D=${seats.join(",")}(\u6A21\u578B:${models.join(",") || "?"})`;
    if (new Set(models).size < models.length) note += " \u26A0 \u540C\u6E90\u7EC4\u5408!S6/S9 \u4F1A\u89E6\u53D1 V5 \u5F02\u6E90\u95E8";
    return note;
  }
  if (m = t.match(RE.skill)) {
    const sid = m[1], sk = m[2].split(/[,，]/).filter(Boolean);
    const bad = sk.filter((x) => !SKILL_MAP[x]);
    if (bad.length) return `\u26A0 \u6280\u80FD\u4E0D\u5728\u518C: ${bad.join(",")}`;
    if (!st.bind[sid]) return `\u26A0 ${sid} \u672A\u9009`;
    st.bind[sid].skills = sk;
    return `\u2705 ${sid} \u6280\u80FD=${sk.join(",")}`;
  }
  if (m = t.match(RE.know)) {
    const sid = m[1];
    if (!st.bind[sid]) return `\u26A0 ${sid} \u672A\u9009`;
    const kn = [];
    for (const part of m[2].split(/[,，]/)) {
      if (!part) continue;
      const [kid, ver] = part.split("@");
      kn.push({ id: kid.trim(), version: (ver || KNOW_MAP[kid.trim()]?.version || "").trim() });
    }
    st.bind[sid].knowledge = kn;
    return `\u2705 ${sid} \u77E5\u8BC6=${kn.map((x) => `${x.id}@${x.version}`).join(";")}`;
  }
  const setNum = [[RE.tables, "tables", "int"], [RE.shards, "shards", "int"], [RE.dbs, "dbs", "int"], [RE.deadline, "deadline", "str"]];
  for (const [re, key, cast] of setNum) {
    if (m = t.match(re)) {
      st.params[key] = cast === "int" ? parseInt(m[1], 10) : m[1];
      return `\u2705 ${String(key)}=${m[1]}`;
    }
  }
  if (m = t.match(RE.domainSet)) {
    if (!DOMAINS.includes(m[1])) return `\u26A0 \u57DF\u53EF\u9009: ${DOMAINS.join(",")}`;
    st.params.domain = m[1];
    return `\u2705 \u57DF=${m[1]}(\u57DF\u5305\u5C06\u968F\u53D1\u5E03\u81EA\u52A8\u6302\u8F7D)`;
  }
  if (t === "\u786E\u8BA4\u7EA2\u7EBF") {
    for (let i = 1; i <= 5; i++) st.redlines[String(i)] = true;
    return "\u2705 \u4E94\u7EA2\u7EBF\u5DF2\u5168\u90E8\u786E\u8BA4(\u96F6\u5199\u5E93/\u95F8\u95E8\u5F02\u6E90/T5\u4EBA\u5DE5/\u65AD\u8A00\u4E0D\u7A7A\u8F6C/\u62CD\u677F\u843D\u89C4\u5219)";
  }
  if (m = t.match(RE.redlineN)) {
    st.redlines[m[1]] = true;
    const n = [1, 2, 3, 4, 5].filter((i) => st.redlines[String(i)]).length;
    return `\u2705 \u7EA2\u7EBF${m[1]}\u5DF2\u786E\u8BA4(${n}/5)`;
  }
  if (t === "\u67E5\u72B6\u6001" || t === "\u72B6\u6001") {
    const v = validate(st), est = estimateWindow(st), p = st.params;
    return `\u{1F4CB} ${st.task || "(\u672A\u5EFA\u4EFB\u52A1)"}\uFF5C\u5DE5\u5E8F${st.stations.length}\u9053:${st.stations.join(",")}
\u53C2\u6570: \u8868${p.tables}/\u5E93${p.dbs}/\u5206\u7247${p.shards}/\u57DF${p.domain}/\u6B7B\u7EBF${p.deadline}
\u9A8C\u8BC1: ${v.percent}%(${v.passed}/8)\uFF5CK19\u4F30\u7A97${est.total_h}h`;
  }
  if (t === "\u67E5\u7F3A\u53E3" || t === "\u7F3A\u53E3") {
    const bad = validate(st).gates.filter((g2) => !g2.pass);
    return bad.length ? bad.map((g2) => `\u274C${g2.id} ${g2.name}: ${g2.detail}`).join("\n") : "\u5168\u7EFF \u2705";
  }
  if (t === "\u8DD1\u9A8C\u8BC1" || t === "\u9A8C\u8BC1") {
    const v = validate(st);
    return `\u9A8C\u8BC1 ${v.percent}% (${v.passed}/8)
` + v.gates.map((g2) => `${g2.pass ? "\u2705" : "\u274C"} ${g2.id} ${g2.name}: ${g2.detail}`).join("\n");
  }
  if (m = t.match(RE.scenario)) {
    const sc = m[1];
    if (!st.task) st.task = "\u573A\u666F\u4EFB\u52A1";
    st.stations = [...SCENARIOS[sc]];
    st.bind = {};
    for (const s of st.stations) st.bind[s] = stationBind(s);
    return `\u2705 \u573A\u666F[${sc}]\u5DF2\u5957\u7528(\u66FF\u6362\u5DE5\u5E8F\u96C6): ${st.stations.length}\u7AD9(${st.stations.join(",")})
\u6309\u9700\u6539\u53C2\u6570\u540E \`\u786E\u8BA4\u7EA2\u7EBF\` \u2192 \`\u8DD1\u6C99\u76D8\``;
  }
  if (m = t.match(RE.inherit)) {
    const rec = loadLedgers(ws).find((r2) => (r2.manifest.task || "").includes(m[1]));
    if (!rec) return `\u26A0 \u672C\u673A\u53F0\u8D26\u4E2D\u627E\u4E0D\u5230\u542B[${m[1]}]\u7684\u53D1\u5E03\u8BB0\u5F55(${loadLedgers(ws).length}\u6761\u5728\u6863)`;
    const mf = rec.manifest;
    Object.assign(st, newState());
    st.task = `${mf.task}\xB7\u6CBF\u88AD`;
    st.stations = [...mf.stations];
    st.bind = JSON.parse(JSON.stringify(mf.bind));
    st.params = { ...mf.params };
    const v = validate(st);
    return `\u2705 \u5DF2\u6CBF\u88AD[${mf.task}]\u7EC8\u6001\u7F16\u6392: ${st.stations.length}\u7AD9(\u6D3E\u53D1\u5355md5 ${rec.manifestMd5})
\u5F53\u524D\u9A8C\u8BC1 ${v.percent}%\u2014\u2014\u7EA2\u7EBF\u9700\u672C\u8F6E\u91CD\u65B0\u786E\u8BA4: \`\u786E\u8BA4\u7EA2\u7EBF\``;
  }
  if (t === "\u8D44\u6E90\u91CD\u7F16\u6392" || t === "\u91CD\u7F16\u6392" || t === "\u81EA\u52A8\u8865\u5168") {
    const [, diffs] = autoRebind(st);
    return "\u267B \u8D44\u6E90\u91CD\u7F16\u6392:\n" + (diffs.length ? diffs.join("\n") : "\u65E0\u5DEE\u5F02(\u5DF2\u9F50)") + "\n(\u53EA\u8865\u7A7A\u7F3A/\u7EA0\u7EA2\u7EBF,\u4E0D\u8986\u76D6\u4EBA\u5DE5\u8BBE\u5B9A;\u53D1\u5E03\u65F6\u4F1A\u518D\u6267\u884C\u4E00\u6B21)";
  }
  const near = ["\u5EFA\u4EFB\u52A1", "\u52A0\u5DE5\u5E8F", "\u573A\u666F", "\u6CBF\u88AD", "\u6362\u5E2D\u4F4D", "\u7ED1\u6280\u80FD", "\u7ED1\u77E5\u8BC6", "\u8BBE\u8868\u6570", "\u8BBE\u57DF", "\u8BBE\u5206\u7247", "\u8BBE\u6B7B\u7EBF", "\u67E5\u7F3A\u53E3", "\u8DD1\u6C99\u76D8", "\u751F\u6210\u6D3E\u53D1\u5355", "\u786E\u8BA4\u7EA2\u7EBF", "\u53D1\u5E03"].filter((k2) => t && (k2.includes(t.slice(0, 2)) || t.includes(k2.slice(0, 2))));
  return `\u26A0 \u672A\u8BC6\u522B\u6307\u4EE4\u3002\u8BD5\u8BD5: ${near.slice(0, 4).join(" / ") || "\u5EFA\u4EFB\u52A1 \u6D4B\u8BD5 300\u8868 \u57DF \u8DE8\u57DF"}
\u70B9\u51FB\u4E0B\u65B9\u5FEB\u6377\u6307\u4EE4\u6216\u8F93\u5165 \`\u5E2E\u52A9\``;
}

// src/views/Orchest.tsx
import { jsx as jsx3, jsxs as jsxs3 } from "react/jsx-runtime";
var LANES = [
  { label: "L1 \u4EBA", nodes: ["\u5357\u5C71\uFF08\u62CD\u677F\u8005\uFF09\xB7 \u53EA\u6536\u4E09\u7C7B\u5361"] },
  { label: "L2 \u603B\u7F16\u6392", nodes: ["catalog-lead \xB7 \u552F\u4E00\u51B2\u7A81\u88C1\u51B3\u4F4D \xB7 \u96F6\u4E1A\u52A1\u4EA4\u4ED8\u7269"] },
  { label: "L3 \u7EC4\u957F", nodes: SEAT_GROUPS.map((g2) => `${g2.lead}\xB7${g2.name.replace(/（.*）/, "")}`) },
  { label: "L4 \u7EC4\u5458", nodes: Object.keys(SEAT_MAP) }
];
function confOf(st, sid) {
  const b = st.bind[sid];
  if (!b || !b.seats.length) return { c: "yellow", label: "\u672A\u914D" };
  const models = b.seats.map((x) => SEAT_MAP[x]?.model).filter(Boolean);
  const dual = WF_MAP[sid]?.dual;
  if (dual && (new Set(models).size < models.length || models.length < 2)) return { c: "red", label: "<0.6 \u62E6\u622A" };
  if (!b.rules.length) return { c: "yellow", label: "0.6-0.8 \u590D\u6838" };
  return { c: "green", label: ">0.8 \u81EA\u52A8" };
}
function Orchest() {
  const stRef = useRef(newState());
  const [ver, setVer] = useState2(0);
  const [input, setInput] = useState2("");
  const [sim, setSim] = useState2(null);
  const [selSkill, setSelSkill] = useState2([]);
  const bump = () => setVer((v2) => v2 + 1);
  const st = stRef.current;
  const v = validate(st);
  const pg = progress(st);
  const est = estimateWindow(st);
  const run = (text) => {
    const t = text.trim();
    if (!t) return;
    let reply;
    if (t === "\u8DD1\u6C99\u76D8") {
      const s = simulate(st);
      setSim(s);
      reply = `\u6C99\u76D8:${s.events.length}\u4E8B\u4EF6 \u4F30\u7A97${s.window.total_h}h K19\u5E26${s.baseline.low_h}~${s.baseline.high_h}h ` + (s.problems.length ? `
${s.problems.map((p) => `${p.level === "red" ? "\u{1F534}" : "\u{1F7E1}"}${p.id} ${p.title}`).join("\n")}` : "\u65E0\u9884\u6D4B\u95EE\u9898");
    } else reply = cmd(st, t, "platform");
    st.history = [...st.history.slice(-30), { q: t, a: reply }];
    bump();
  };
  const toggleSkill = (id) => {
    setSelSkill((xs) => xs.includes(id) ? xs.filter((x) => x !== id) : [...xs, id]);
  };
  return /* @__PURE__ */ jsxs3("div", { className: platform_default.orcGrid, style: { height: "100%" }, children: [
    /* @__PURE__ */ jsxs3("div", { className: platform_default.scroll, style: { overflowY: "auto", paddingRight: 2 }, children: [
      /* @__PURE__ */ jsxs3("div", { className: platform_default.card, style: { marginBottom: 10 }, children: [
        /* @__PURE__ */ jsxs3("div", { className: platform_default.cardTitle, children: [
          "\u56DB\u5C42\u88C1\u51B3\u6CF3\u9053",
          /* @__PURE__ */ jsx3("span", { className: platform_default.dim, children: "\u4E0A\u62A5\u7EBF\u4EC5\u8D8A\u9608\u70B9\u4EAE\uFF0812B \u6BD4\u8F83\u5668\u7EA7\u8054\uFF09" })
        ] }),
        LANES.map((l, i) => /* @__PURE__ */ jsxs3("div", { className: platform_default.laneRow, children: [
          /* @__PURE__ */ jsx3("div", { className: platform_default.laneLabel, children: l.label }),
          /* @__PURE__ */ jsx3("div", { className: platform_default.laneBody, children: l.nodes.map((n) => {
            const used = i === 3 && st.stations.some((s) => (st.bind[s]?.seats || []).includes(n));
            return /* @__PURE__ */ jsx3("div", { className: `${platform_default.laneNode} ${used ? platform_default.laneNodeHot : ""}`, children: n }, n);
          }) })
        ] }, i))
      ] }),
      /* @__PURE__ */ jsxs3("div", { className: platform_default.card, style: { marginBottom: 10 }, children: [
        /* @__PURE__ */ jsxs3("div", { className: platform_default.cardTitle, children: [
          "\u5DE5\u5E8F\u94FE \xD7 \u7F6E\u4FE1\u5EA6\u4E09\u8272",
          /* @__PURE__ */ jsxs3("span", { className: platform_default.dim, children: [
            "\u8D44\u6E90",
            pg.resource,
            "% \xB7 \u6D41\u7A0B",
            pg.flow,
            "% \xB7 K19\u4F30\u7A97",
            est.total_h,
            "h"
          ] })
        ] }),
        /* @__PURE__ */ jsx3("div", { className: platform_default.laneBody, children: WORKFLOWS.map((w) => {
          const on = st.stations.includes(w.id);
          const cf = confOf(st, w.id);
          const color = cf.c === "green" ? "#37e05a" : cf.c === "yellow" ? "#ffc94d" : "#ff5d5d";
          return /* @__PURE__ */ jsxs3("div", { className: `${platform_default.laneNode} ${on ? platform_default.laneNodeHot : ""}`, style: { opacity: on ? 1 : 0.55 }, children: [
            /* @__PURE__ */ jsx3("span", { className: platform_default.confBadge, style: { background: on ? color : "#2c3a32" }, children: w.id }),
            " ",
            w.name,
            on ? ` \xB7 ${(st.bind[w.id]?.seats || []).join(",") || "\u672A\u914D\u5E2D"}` : ""
          ] }, w.id);
        }) }),
        /* @__PURE__ */ jsx3("div", { className: platform_default.triLegend, style: { marginTop: 8 }, children: CONF.bands.map((b) => /* @__PURE__ */ jsxs3("span", { children: [
          /* @__PURE__ */ jsx3("span", { className: platform_default.dotC, style: { background: b.color } }),
          b.range,
          " ",
          b.action
        ] }, b.id)) })
      ] }),
      /* @__PURE__ */ jsxs3("div", { className: platform_default.card, style: { marginBottom: 10 }, children: [
        /* @__PURE__ */ jsxs3("div", { className: platform_default.cardTitle, children: [
          "\u7F16\u6392\u6307\u4EE4\u53F0\uFF08\u8F85\u52A9\u8F93\u5165\uFF09",
          /* @__PURE__ */ jsxs3("span", { className: platform_default.dim, children: [
            "\u9A8C\u8BC1 ",
            v.percent,
            "%\uFF08",
            v.passed,
            "/8\u95E8\uFF09"
          ] })
        ] }),
        /* @__PURE__ */ jsx3("div", { className: platform_default.quick, style: { display: "flex", flexWrap: "wrap", gap: 5, marginBottom: 8 }, children: QUICK.map((q) => /* @__PURE__ */ jsx3("button", { className: platform_default.qbtn, onClick: () => run(q), children: q }, q)) }),
        /* @__PURE__ */ jsxs3("div", { className: platform_default.inputRow, children: [
          /* @__PURE__ */ jsx3(
            "input",
            {
              className: platform_default.inp,
              style: { flex: 1 },
              value: input,
              placeholder: "\u5982: \u5EFA\u4EFB\u52A1 \u7B2C3.0\u6279 300\u8868 \u57DF \u8DE8\u57DF \uFF5C \u52A0\u5DE5\u5E8F \u5168\u90E8 \uFF5C \u6362\u5E2D\u4F4D S6=qc-auditor,Mika",
              onChange: (e) => setInput(e.target.value),
              onKeyDown: (e) => {
                if (e.key === "Enter") {
                  run(input);
                  setInput("");
                }
              }
            }
          ),
          /* @__PURE__ */ jsx3("button", { className: platform_default.qbtn, onClick: () => {
            run(input);
            setInput("");
          }, children: "\u6267\u884C" })
        ] }),
        /* @__PURE__ */ jsx3("div", { style: { maxHeight: 150, overflowY: "auto" }, className: platform_default.scroll, children: st.history.slice(-6).map((m, i) => /* @__PURE__ */ jsxs3("div", { className: platform_default.dim, style: { padding: "3px 0", whiteSpace: "pre-wrap" }, children: [
          /* @__PURE__ */ jsxs3("b", { style: { color: "#9fd8ab" }, children: [
            "\u25B8 ",
            m.q
          ] }),
          " \u2192 ",
          m.a.split("\n")[0]
        ] }, i)) })
      ] }),
      sim ? /* @__PURE__ */ jsxs3("div", { className: platform_default.card, children: [
        /* @__PURE__ */ jsxs3("div", { className: platform_default.cardTitle, children: [
          "\u6C99\u76D8\u9884\u6F14",
          /* @__PURE__ */ jsxs3("span", { className: platform_default.dim, children: [
            "\u4F30\u7A97",
            sim.window.total_h,
            "h \xB7 \u8F6E\u6B21",
            sim.window.rounds,
            " \xB7 \u5E76\u884C",
            sim.window.parallel,
            "\u5E2D \xB7 K19\u5B9E\u6D4B\u5E26",
            sim.baseline.low_h,
            "~",
            sim.baseline.high_h,
            "h"
          ] })
        ] }),
        sim.problems.length ? sim.problems.map((p) => /* @__PURE__ */ jsxs3("div", { style: { fontSize: 12, padding: "3px 0" }, children: [
          p.level === "red" ? "\u{1F534}" : "\u{1F7E1}",
          " ",
          p.id,
          " ",
          p.title,
          " ",
          /* @__PURE__ */ jsxs3("span", { className: platform_default.dim, children: [
            "\u2190",
            p.ref,
            " \u2192",
            p.advice
          ] })
        ] }, p.id)) : /* @__PURE__ */ jsx3("div", { className: platform_default.dim, children: "\u2705 \u65E0\u9884\u6D4B\u95EE\u9898" })
      ] }) : null
    ] }),
    /* @__PURE__ */ jsxs3("div", { className: platform_default.scroll, style: { overflowY: "auto" }, children: [
      /* @__PURE__ */ jsxs3("div", { className: platform_default.card, style: { marginBottom: 10 }, children: [
        /* @__PURE__ */ jsx3("div", { className: platform_default.cardTitle, children: "\u516B\u9053\u9A8C\u8BC1\u95E8" }),
        v.gates.map((g2) => /* @__PURE__ */ jsxs3("div", { style: { fontSize: 11.5, padding: "4px 0", borderBottom: "1px dashed #1c2b23" }, children: [
          g2.pass ? "\u2705" : "\u274C",
          " ",
          /* @__PURE__ */ jsxs3("b", { children: [
            g2.id,
            " ",
            g2.name
          ] }),
          " ",
          /* @__PURE__ */ jsx3("span", { className: platform_default.dim, children: g2.detail })
        ] }, g2.id))
      ] }),
      /* @__PURE__ */ jsxs3("div", { className: platform_default.card, children: [
        /* @__PURE__ */ jsxs3("div", { className: platform_default.cardTitle, children: [
          "\u6280\u80FD\u9009\u62E9\u5668",
          /* @__PURE__ */ jsx3("span", { className: platform_default.dim, children: "\u7EA2\u7EBF\uFF1A\u6BCF\u4EFB\u52A11-3\u4E2A\u6700\u4F18" })
        ] }),
        /* @__PURE__ */ jsx3("div", { className: platform_default.laneBody, children: ["table-profile", "metadata-completion", "business-object-identification", "l4-merge", "catalog-mount", "bdc-template-filling"].map((s) => /* @__PURE__ */ jsxs3("div", { className: `${platform_default.laneNode} ${selSkill.includes(s) ? platform_default.laneNodeHot : ""}`, style: { cursor: "pointer" }, onClick: () => toggleSkill(s), children: [
          selSkill.includes(s) ? "\u2713 " : "",
          s
        ] }, s)) }),
        selSkill.length >= 4 ? /* @__PURE__ */ jsxs3("div", { className: platform_default.selWarn, children: [
          "\u26A0 \u5DF2\u9009",
          selSkill.length,
          "\u4E2A\u6280\u80FD\uFF1ASkillsBench \u5B9E\u6D4B\u589E\u76CA\u4ECE +19pp \u8170\u65A9\u81F3 +10pp\uFF08\u22654\u4E2A\u589E\u76CA\u7EA6\u51CF\u534A\uFF09\u2014\u2014\u5EFA\u8BAE\u6536\u655B\u5230 1-3 \u4E2A\uFF0812C \u603B\u91CF\u7EA2\u7EBF\uFF09"
        ] }) : /* @__PURE__ */ jsxs3("div", { className: platform_default.dim, style: { marginTop: 6 }, children: [
          "\u5DF2\u9009 ",
          selSkill.length,
          "/3 \u63A8\u8350 \xB7 ",
          REG_COUNTS.skills,
          " \u6280\u80FD\u6309 11 \u57DF\u5165\u53E3\u4E24\u7EA7\u5BFB\u5740\uFF08\u89C1\u6280\u80FD\u5E02\u573A\uFF09"
        ] })
      ] })
    ] })
  ] });
}

// src/views/Experts.tsx
import { useState as useState3 } from "react";
import { jsx as jsx4, jsxs as jsxs4 } from "react/jsx-runtime";
function Experts() {
  const [g2, setG] = useState3(SEAT_GROUPS[0].id);
  const group = SEAT_GROUPS.find((x) => x.id === g2) || SEAT_GROUPS[0];
  return /* @__PURE__ */ jsxs4("div", { className: platform_default.resGrid, style: { height: "100%" }, children: [
    /* @__PURE__ */ jsxs4("div", { className: platform_default.scroll, style: { overflowY: "auto" }, children: [
      SEAT_GROUPS.map((x) => /* @__PURE__ */ jsxs4("div", { className: `${platform_default.groupItem} ${x.id === g2 ? platform_default.groupItemActive : ""}`, onClick: () => setG(x.id), children: [
        /* @__PURE__ */ jsx4("div", { style: { fontWeight: 600 }, children: x.name }),
        /* @__PURE__ */ jsxs4("div", { className: platform_default.dim, children: [
          x.seats.length,
          "\u5E2D \xB7 \u7EC4\u957F ",
          x.lead
        ] })
      ] }, x.id)),
      /* @__PURE__ */ jsx4("div", { className: platform_default.dim, style: { padding: "8px 2px" }, children: "\u4E24\u7EA7\u5BFB\u5740\uFF1A\u7EC4\u2192\u5E2D\u4F4D\u5361\uFF08\u7981\u6B62\u5E73\u94FA\uFF0C12B\uFF09" })
    ] }),
    /* @__PURE__ */ jsxs4("div", { className: platform_default.scroll, style: { overflowY: "auto" }, children: [
      /* @__PURE__ */ jsx4("div", { className: platform_default.card, style: { marginBottom: 8 }, children: /* @__PURE__ */ jsxs4("div", { className: platform_default.cardTitle, children: [
        group.name,
        /* @__PURE__ */ jsx4("span", { className: platform_default.dim, children: group.desc })
      ] }) }),
      /* @__PURE__ */ jsx4("div", { className: platform_default.grid, style: { gridTemplateColumns: "repeat(auto-fill, minmax(300px, 1fr))" }, children: group.seats.map((sid) => {
        const s = SEAT_MAP[sid];
        if (!s) return null;
        return /* @__PURE__ */ jsxs4("div", { className: platform_default.seatCard, children: [
          /* @__PURE__ */ jsxs4("h4", { children: [
            s.name,
            " ",
            /* @__PURE__ */ jsx4("span", { className: platform_default.dim, style: { fontSize: 11 }, children: sid })
          ] }),
          /* @__PURE__ */ jsxs4("div", { className: platform_default.kv, children: [
            /* @__PURE__ */ jsxs4("div", { children: [
              /* @__PURE__ */ jsx4("b", { children: "\u89D2\u8272" }),
              "\uFF1A",
              s.role,
              " \uFF5C ",
              /* @__PURE__ */ jsx4("b", { children: "\u6A21\u578B\u6863" }),
              "\uFF1A",
              s.tier,
              "\uFF08",
              s.model,
              "\uFF09"
            ] }),
            /* @__PURE__ */ jsxs4("div", { children: [
              /* @__PURE__ */ jsx4("b", { children: "\u6280\u80FD\u88C5\u5907" }),
              "\uFF1A",
              s.skills.length ? s.skills.map((x) => SKILL_MAP[x]?.name || x).join("\u3001") : "\uFF08\u7EAA\u5F8B\u5185\u5316\u4E8E\u6307\u4EE4\uFF09"
            ] }),
            /* @__PURE__ */ jsxs4("div", { children: [
              /* @__PURE__ */ jsx4("b", { children: "\u5EA6\u91CF\u53E3\u5F84" }),
              "\uFF1A",
              s.role === "\u8D28\u68C0" ? "FAIL\u9003\u9038\u7387/\u62BD\u68C0\u226525%" : s.role === "\u6307\u6325" ? "\u88C1\u51B3\u541E\u5410/\u6D3E\u53D1\u67E5\u91CD\u56DB\u5143\u7EC4" : "\u4EA4\u4ED8\u81EA\u8BC1\u5168\u7EFF\u7387"
            ] })
          ] }),
          /* @__PURE__ */ jsxs4("div", { className: platform_default.boundary, children: [
            "\u804C\u8D23\u8FB9\u754C\uFF1A",
            s.role === "\u8D28\u68C0" ? "\u53EA\u9A8C\u8D27\u4E0D\u751F\u4EA7\uFF08\u4E0D\u9002\u7528\uFF1A\u6539\u4EA7\u7269\u2192\u4FEE\u590D\u7EC4\uFF09" : s.role === "\u4FEE\u590D" ? "\u53EA\u6539\u8981\u6C42\u6539\u7684\uFF08\u4E0D\u9002\u7528\uFF1A\u5224\u5B9A\u2192\u8D28\u68C0\u7EC4\uFF09" : s.role === "\u6307\u6325" ? "\u53EA\u8C03\u5EA6\u4E0D\u4EB2\u81EA\u6539\u4EA7\u7269\uFF08\u4E0D\u9002\u7528\uFF1A\u6267\u884C\u2192\u5DE5\u5E8F\u7EC4\uFF09" : "\u6309\u6D3E\u53D1\u4EE4\u6267\u884C\uFF08\u4E0D\u9002\u7528\uFF1A\u8C03\u5EA6\u2192\u6307\u6325\u7EC4\uFF09"
          ] })
        ] }, sid);
      }) })
    ] })
  ] });
}

// src/views/SkillMarket.tsx
import { useState as useState4 } from "react";
import { jsx as jsx5, jsxs as jsxs5 } from "react/jsx-runtime";
var FIVE_EL = (id) => {
  const s = SKILL_MAP[id];
  return [
    ["\u89E6\u53D1\u8BCD\u8DEF\u7531", `description=\u529F\u80FD\u5B9A\u4E49+\u89E6\u53D1\u573A\u666F+\u8D1F\u89E6\u53D1(NOT for ...) \u4E09\u6BB5\u5F0F \u22641024\u5B57\u7B26\uFF1B\u89E6\u53D1\u76EE\u6807\u91CF\u5316\uFF1A10-20\u6761\u5E94\u89E6\u53D1\u67E5\u8BE2\u81EA\u52A8\u52A0\u8F7D\u7387\u226590%`],
    ["\u4E09\u5C42token\u7ECF\u6D4E", `L1 metadata(50-100tok)\u542F\u52A8\u5373\u8F7D \u2192 L2 SKILL.md\u6B63\u6587(<5000tok)\u6FC0\u6D3B\u624D\u8F7D \u2192 L3 references\u6309\u9700\u5BFC\u822A`],
    ["\u4F9D\u8D56\u58F0\u660E", `frontmatter: source/version/owner + compatibility + \u81EA\u68C0\u547D\u4EE4(doctor\u4E09\u4EF6\u5957)\uFF1B\u8DEF\u5F84\u7528{baseDir}`],
    ["\u7248\u672C\u517C\u5BB9", `\u7248\u672C\u53F7+\u6539\u524D\u5907\u4EFD\uFF1B\u5347\u7EA7\u56DE\u5F52\u57FA\u7EBF=\u8001\u7248\u672C\u800C\u975E"\u6CA1\u6280\u80FD"\uFF1B\u5FEB\u7167\u56DE\u6EDA snapshots/`],
    ["\u6743\u9650\u8FB9\u754C", `\u7981\u5C16\u62EC\u53F7\u9632\u6CE8\u5165\uFF1B\u5165\u5E93\u56DB\u9053\u95E8=\u9759\u6001\u68C0\u67E5\u2192\u8BED\u4E49\u5BA1\u2192\u6C99\u7BB1\u8DD1\u2192\u6743\u9650\u5B9A\u7EA7(T1-T4\u4FE1\u4EFB\u5C42\u7EA7)`]
  ];
};
function SkillMarket() {
  const [d, setD] = useState4("D0");
  const dom = SKILL_DOMAINS.find((x) => x.id === d) || SKILL_DOMAINS[0];
  return /* @__PURE__ */ jsxs5("div", { style: { height: "100%", display: "flex", flexDirection: "column", gap: 10 }, children: [
    /* @__PURE__ */ jsxs5("div", { className: platform_default.card, children: [
      /* @__PURE__ */ jsxs5("div", { className: platform_default.cardTitle, children: [
        "11 \u5206\u57DF\u8DEF\u7531\u5165\u53E3",
        /* @__PURE__ */ jsx5("span", { className: platform_default.dim, children: '\u4E24\u7EA7\u5BFB\u5740\uFF1A\u628A"18\u4E2A\u6280\u80FD\u7684\u9009\u62E9\u9898"\u964D\u4E3A"11\u4E2A\u5305+\u80FD\u529B\u5361"\uFF0812C\uFF09' })
      ] }),
      /* @__PURE__ */ jsx5("div", { className: platform_default.row, children: SKILL_DOMAINS.map((x) => /* @__PURE__ */ jsxs5("div", { className: `${platform_default.domTile} ${x.id === d ? platform_default.domTileActive : ""}`, onClick: () => setD(x.id), style: { minWidth: 130 }, children: [
        /* @__PURE__ */ jsxs5("div", { style: { fontWeight: 600 }, children: [
          x.id,
          " ",
          x.name
        ] }),
        /* @__PURE__ */ jsx5("div", { className: platform_default.dim, children: x.skills.length ? `${x.skills.length}\u5F20\u80FD\u529B\u5361` : x.note })
      ] }, x.id)) })
    ] }),
    /* @__PURE__ */ jsx5("div", { className: platform_default.scroll, style: { overflowY: "auto", flex: 1 }, children: /* @__PURE__ */ jsxs5("div", { className: platform_default.grid, style: { gridTemplateColumns: "repeat(auto-fill, minmax(340px, 1fr))" }, children: [
      dom.skills.map((id) => {
        const s = SKILL_MAP[id];
        if (!s) return null;
        return /* @__PURE__ */ jsxs5("div", { className: platform_default.skillCard, children: [
          /* @__PURE__ */ jsxs5("h4", { style: { color: "#37e05a", fontSize: 13 }, children: [
            s.name,
            " ",
            /* @__PURE__ */ jsx5("span", { className: platform_default.dim, style: { fontSize: 11 }, children: id })
          ] }),
          /* @__PURE__ */ jsxs5("div", { className: platform_default.kv, children: [
            /* @__PURE__ */ jsxs5("div", { children: [
              /* @__PURE__ */ jsx5("b", { children: "\u7AD9\u70B9" }),
              "\uFF1A",
              s.station.join("/"),
              " \uFF5C ",
              /* @__PURE__ */ jsx5("b", { children: "\u8F93\u51FA\u5951\u7EA6" }),
              "\uFF1A",
              s.out
            ] }),
            /* @__PURE__ */ jsxs5("div", { children: [
              /* @__PURE__ */ jsx5("b", { children: "\u5F62\u6001" }),
              "\uFF1A",
              /* @__PURE__ */ jsx5("span", { className: platform_default.tag, children: FORM_OF[id] || "SKILL\u5305" }),
              " ",
              /* @__PURE__ */ jsx5("span", { className: `${platform_default.tag} ${platform_default.tagC}`, children: "\u81EA\u5EFA\u3014\u4E8B\u5B9E\u3015" })
            ] })
          ] }),
          /* @__PURE__ */ jsx5("div", { className: platform_default.fiveEl, children: FIVE_EL(id).map(([k2, v]) => /* @__PURE__ */ jsxs5("div", { style: { padding: "1px 0" }, children: [
            /* @__PURE__ */ jsx5("b", { style: { color: "#9fd8ab" }, children: k2 }),
            "\uFF1A",
            v
          ] }, k2)) })
        ] }, id);
      }),
      !dom.skills.length ? /* @__PURE__ */ jsx5("div", { className: platform_default.card, children: /* @__PURE__ */ jsx5("div", { className: platform_default.dim, children: "\u672C\u57DF\u9884\u7559\u2014\u2014\u5BF9\u6807 OPT \u5168\u57DF\u80FD\u529B\u9762\uFF0C\u6309\u75DB\u57DF\u6E10\u8FDB\u5F00\u901A\uFF0812A \u88C1\u51B33\uFF1A\u5148 meta/quality/mount \u4E09\u6761\uFF09" }) }) : null
    ] }) })
  ] });
}

// src/views/Knowledge.tsx
import { useState as useState5 } from "react";
import { jsx as jsx6, jsxs as jsxs6 } from "react/jsx-runtime";
function Knowledge() {
  const [l, setL] = useState5("L1");
  const layer = KNOW_LAYERS.find((x) => x.id === l) || KNOW_LAYERS[0];
  const [sel, setSel] = useState5("K16");
  const [tab, setTab] = useState5("\u76EE\u5F55");
  const k2 = sel ? KNOW_MAP[sel] : null;
  return /* @__PURE__ */ jsxs6("div", { style: { height: "100%", display: "flex", flexDirection: "column", gap: 10 }, children: [
    /* @__PURE__ */ jsxs6("div", { className: platform_default.card, children: [
      /* @__PURE__ */ jsxs6("div", { className: platform_default.cardTitle, children: [
        "\u77E5\u8BC6\u5E93\u4E09\u5C42 \xB7 \u5065\u5EB7\u5EA6\u4E09\u6307\u6807",
        /* @__PURE__ */ jsx6("span", { className: platform_default.dim, children: "\u8986\u76D6\u2248\u7CBE\u5EFA+\u805A\u5408\uFF0C\u79C1\u57DF\u53E6\u8BA1\uFF1B\u6CBB\u7406\u5E73\u53F0\u5148\u6CBB\u7406\u81EA\u5DF1\u7684\u77E5\u8BC6\uFF0812D\uFF09" })
      ] }),
      /* @__PURE__ */ jsxs6("div", { className: platform_default.row, style: { marginBottom: 8 }, children: [
        KNOW_LAYERS.map((x) => /* @__PURE__ */ jsxs6("div", { className: `${platform_default.domTile} ${x.id === l ? platform_default.domTileActive : ""}`, onClick: () => setL(x.id), style: { minWidth: 180 }, children: [
          /* @__PURE__ */ jsxs6("div", { style: { fontWeight: 600 }, children: [
            x.name,
            " ",
            /* @__PURE__ */ jsxs6("span", { className: platform_default.dim, children: [
              x.knowIds.length,
              "\u5E93"
            ] })
          ] }),
          /* @__PURE__ */ jsx6("div", { className: platform_default.dim, children: x.desc })
        ] }, x.id)),
        KNOW_HEALTH.map((h) => /* @__PURE__ */ jsxs6("div", { className: platform_default.health, style: { minWidth: 130 }, children: [
          /* @__PURE__ */ jsx6("div", { className: platform_default.v, children: h.value }),
          /* @__PURE__ */ jsxs6("div", { className: platform_default.dim, children: [
            h.id,
            "\uFF08\u8B66\u6212",
            h.line,
            "\uFF09"
          ] })
        ] }, h.id))
      ] })
    ] }),
    /* @__PURE__ */ jsxs6("div", { className: `${platform_default.card} ${platform_default.scroll}`, style: { flex: 1, overflow: "auto" }, children: [
      /* @__PURE__ */ jsxs6("table", { className: platform_default.kTable, children: [
        /* @__PURE__ */ jsx6("thead", { children: /* @__PURE__ */ jsxs6("tr", { children: [
          /* @__PURE__ */ jsx6("th", { children: "\u5E93" }),
          /* @__PURE__ */ jsx6("th", { children: "\u5C42\u7EA7" }),
          /* @__PURE__ */ jsx6("th", { children: "\u7248\u672C\uFF08\u653E\u884C\u7248\uFF09" }),
          /* @__PURE__ */ jsx6("th", { children: "\u6D3B\u6027" }),
          /* @__PURE__ */ jsx6("th", { children: "\u65F6\u6548\u7387" }),
          /* @__PURE__ */ jsx6("th", { children: "\u7A7A\u5E93" }),
          /* @__PURE__ */ jsx6("th", { children: "Owner" })
        ] }) }),
        /* @__PURE__ */ jsx6("tbody", { children: layer.knowIds.map((id) => {
          const k3 = KNOW_MAP[id];
          return /* @__PURE__ */ jsxs6("tr", { style: { cursor: "pointer", background: sel === id ? "#14261c" : void 0 }, onClick: () => setSel(id), children: [
            /* @__PURE__ */ jsxs6("td", { children: [
              /* @__PURE__ */ jsx6("b", { style: { color: "#9fd8ab" }, children: id }),
              " ",
              k3?.name
            ] }),
            /* @__PURE__ */ jsx6("td", { children: /* @__PURE__ */ jsx6("span", { className: platform_default.layerPill, style: { background: layer.id === "L1" ? "#37e05a" : layer.id === "L2" ? "#4dd7ff" : "#b48cff", color: "#04140a" }, children: layer.id }) }),
            /* @__PURE__ */ jsx6("td", { children: k3?.version }),
            /* @__PURE__ */ jsx6("td", { style: { color: "#37e05a" }, children: "\u2713 \u8FD190\u5929\u6709\u5F15\u7528" }),
            /* @__PURE__ */ jsx6("td", { style: { color: "#37e05a" }, children: "0\u843D\u540E" }),
            /* @__PURE__ */ jsx6("td", { style: { color: "#37e05a" }, children: "\u2014" }),
            /* @__PURE__ */ jsx6("td", { className: platform_default.dim, children: layer.id === "L3" ? "\u5BA2\u6237+FDE" : "\u5E73\u53F0\u77E5\u8BC6\u5DE5\u7A0B" })
          ] }, id);
        }) })
      ] }),
      k2 ? /* @__PURE__ */ jsxs6("div", { style: { marginTop: 12 }, children: [
        /* @__PURE__ */ jsxs6("div", { className: platform_default.tabs, children: [
          ["\u76EE\u5F55", "\u5F15\u7528\u5173\u7CFB", "\u4EFB\u52A1\u8DB3\u8FF9"].map((t) => /* @__PURE__ */ jsx6("button", { className: `${platform_default.tab} ${tab === t ? platform_default.tabActive : ""}`, onClick: () => setTab(t), children: t }, t)),
          /* @__PURE__ */ jsxs6("span", { className: platform_default.dim, style: { marginLeft: 8, alignSelf: "center" }, children: [
            k2.id,
            " ",
            k2.name,
            " \xB7 ",
            k2.scale
          ] })
        ] }),
        /* @__PURE__ */ jsxs6("div", { className: platform_default.kv, children: [
          tab === "\u76EE\u5F55" ? /* @__PURE__ */ jsxs6("div", { children: [
            "\u7AE0\u8282\u7EA7\u5BFC\u822A\uFF08",
            k2.scale,
            "\uFF09\u2014\u2014\u7ED3\u6784\u5316\u68C0\u7D22+RAG\uFF1BDCMM\u7248\u672C\u8BD5\u7EB8\u4F4D\uFF1A\u951A\u5B9A\u6807\u51C6\u7248\u672C\u53F7+\u751F\u6548\u65E5\u671F+\u8DDD\u73B0\u884C\u7248\u5DEE\u8DDD"
          ] }) : null,
          tab === "\u5F15\u7528\u5173\u7CFB" ? /* @__PURE__ */ jsxs6("div", { children: [
            "\u88AB\u5F15\u7528\u4E13\u5BB6\uFF1A",
            k2.id === "K16" ? "logic-modeler/object-matcher/mount-matcher\uFF08\u5224\u5B9A\u9762\u5168\u5E2D\uFF09" : "\u6309\u57DF\u5206\u5E2D",
            "\uFF1B\u88AB\u5F15\u7528\u6280\u80FD\uFF1A",
            k2.id === "K18" ? "bdc-template-filling/bdc-official-rules-digest" : "\u6309\u7AD9\u70B9",
            "\u2014\u2014\u53CC\u5411\u94FE\u63A5"
          ] }) : null,
          tab === "\u4EFB\u52A1\u8DB3\u8FF9" ? /* @__PURE__ */ jsx6("div", { children: "\u51FA\u73B0\u5728\u4EFB\u52A1\uFF1A2.1-2.9\u6279\u5168\u90E8\u6302\u8F7D\u6279 \xB7 \u5143\u6570\u636E\u8865\u5168\u4E13\u9879 \xB7 \u6CBF\u88AD\u901A\u9053\u590D\u7528\u6E05\u5355\uFF08\u4EFB\u52A1\u7EA7\u4E09\u5143\u5F15\u7528\u95ED\u73AF\uFF0C12D\uFF09" }) : null
        ] })
      ] }) : null
    ] })
  ] });
}

// src/index.tsx
import { jsx as jsx7, jsxs as jsxs7 } from "react/jsx-runtime";
var NAV = [
  { id: "dash", icon: "\u{1F4CA}", label: "\u9A7E\u9A76\u8231", sub: "\u4F53\u7CFB\u5065\u5EB7\xB7\u4E09\u8272\u5206\u6D41" },
  { id: "tasks", icon: "\u{1F4CB}", label: "\u4EFB\u52A1\u4E2D\u5FC3", sub: "13\u6001\xB7CLI\u5BA1\u8BA1\u7EBF" },
  { id: "orchest", icon: "\u{1F39B}", label: "\u7F16\u6392\u5DE5\u4F5C\u53F0", sub: "\u6CF3\u9053\xB7\u9A8C\u8BC1\xB7\u6C99\u76D8" },
  { id: "experts", icon: "\u{1F465}", label: "\u4E13\u5BB6\u5E2D", sub: `${REG_SUM.seats}\u5E2D\xB7\u516D\u7EC4` },
  { id: "skills", icon: "\u{1F9E9}", label: "\u6280\u80FD\u5E02\u573A", sub: "11\u57DF\u5165\u53E3\xB7\u80FD\u529B\u5361" },
  { id: "knowledge", icon: "\u{1F4DA}", label: "\u77E5\u8BC6\u5E93", sub: "\u4E09\u5C42\xB7\u5065\u5EB7\u5EA6" }
];
function App({ routeBase, workspaceId }) {
  const [view, setView] = useState6("dash");
  const go = (id) => {
    setView(id);
    if (routeBase) {
      try {
        navigateApp(routeBase, `/${id}`);
      } catch {
      }
    }
  };
  return /* @__PURE__ */ jsxs7("div", { className: platform_default.app, children: [
    /* @__PURE__ */ jsxs7("div", { className: platform_default.topbar, children: [
      /* @__PURE__ */ jsx7("span", { className: platform_default.brand, children: "\u25C6 \u6570\u636E\u6CBB\u7406\u7F16\u6392\u5E73\u53F0" }),
      /* @__PURE__ */ jsx7("span", { className: platform_default.topdim, children: "\u777F\u6CBBOPT\u63A8\u7406\u7248\u8BBE\u8BA1 \xD7 \u81EA\u5BB6\u4F53\u7CFB\u6D3B\u6837\u672C" }),
      /* @__PURE__ */ jsxs7("div", { className: platform_default.topRight, children: [
        /* @__PURE__ */ jsxs7("span", { className: platform_default.pill, children: [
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
        /* @__PURE__ */ jsx7("span", { className: platform_default.pill, children: "\u89C4\u5219\u951A K16@commit \xB7 \u65AD\u8A00\u951A K18@A0" }),
        workspaceId ? /* @__PURE__ */ jsx7("span", { className: platform_default.topdim, children: "\u7A7A\u95F4\u5DF2\u7ED1\u5B9A" }) : null
      ] })
    ] }),
    /* @__PURE__ */ jsxs7("div", { className: platform_default.mainBody, children: [
      /* @__PURE__ */ jsxs7("nav", { className: platform_default.nav, children: [
        /* @__PURE__ */ jsx7("div", { className: platform_default.navSub, children: "\u5E73\u53F0\u6A21\u5757" }),
        NAV.map((n) => /* @__PURE__ */ jsxs7("button", { className: `${platform_default.navItem} ${view === n.id ? platform_default.navItemActive : ""}`, onClick: () => go(n.id), children: [
          /* @__PURE__ */ jsx7("span", { children: n.icon }),
          /* @__PURE__ */ jsxs7("span", { children: [
            /* @__PURE__ */ jsx7("div", { children: n.label }),
            /* @__PURE__ */ jsx7("div", { className: platform_default.dim, style: { fontSize: 10 }, children: n.sub })
          ] })
        ] }, n.id)),
        /* @__PURE__ */ jsx7("div", { className: platform_default.navSub, style: { marginTop: "auto" }, children: "\u8BBE\u8BA1\u5F8B" }),
        /* @__PURE__ */ jsxs7("div", { className: platform_default.dim, style: { fontSize: 10, padding: "0 10px 6px" }, children: [
          "\u8D44\u6E90\u7981\u6B62\u5E73\u94FA\xB7\u4E24\u7EA7\u5BFB\u5740",
          /* @__PURE__ */ jsx7("br", {}),
          "\u4EBA\u53EA\u770B\u4E09\u7C7B\u5361\xB7\u4E09\u8272\u5206\u6D41",
          /* @__PURE__ */ jsx7("br", {}),
          "\u4EA4\u4ED8\u5FC5\u7ECF\u4EBA\u786E\u8BA4\u62C5\u8D23",
          /* @__PURE__ */ jsx7("br", {}),
          "trace_id \u7B2C\u4E00\u5929\u5C31\u6709"
        ] })
      ] }),
      /* @__PURE__ */ jsxs7("main", { className: `${platform_default.main} ${platform_default.scroll}`, children: [
        view === "dash" ? /* @__PURE__ */ jsx7(Dashboard, {}) : null,
        view === "tasks" ? /* @__PURE__ */ jsx7(TaskCenter, {}) : null,
        view === "orchest" ? /* @__PURE__ */ jsx7(Orchest, {}) : null,
        view === "experts" ? /* @__PURE__ */ jsx7(Experts, {}) : null,
        view === "skills" ? /* @__PURE__ */ jsx7(SkillMarket, {}) : null,
        view === "knowledge" ? /* @__PURE__ */ jsx7(Knowledge, {}) : null
      ] })
    ] })
  ] });
}
export {
  App as default
};
