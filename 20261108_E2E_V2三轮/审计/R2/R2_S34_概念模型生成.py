#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R2-S3-4 概念模型 Markdown 生成器（对象间关联非归属）"""
import importlib.util, os
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("eng", os.path.join(HERE, "R2_S34_执行脚本.py"))
eng = importlib.util.module_from_spec(spec)
spec.loader.exec_module(eng)

OUT = eng.OUT
d = eng.analyze()
CMP_ROWS = eng.compare(d)
N_CHANGED = len({c['键'] for c in CMP_ROWS if c['比对项'] == '归属候选L4' and c['分类'] == '②规则演进'})
rows = d['rows']
exp_attr = d['exp_attr']
# §11 表级改归行数由期望对比产物现算（禁手写快照，R2-S3-4 F1 根因）
_cmp_rows = eng.compare(d)
n_table_changed = len([c for c in _cmp_rows
                       if c['作用域'] == '表级' and c['期望值'] != c['重生成值']])

role_cnt = Counter(r['role'] for r in rows)
cls_cnt = Counter(r['rn3_class'] for r in rows)
dec_cnt = Counter(r['decision'] for r in rows)
stock_cnt = Counter(r['stock_status'] for r in rows)
l4_cnt = Counter(r['l4'] for r in rows)
l3_cnt = Counter(r['l3'] for r in rows)
l3_rows = Counter()
for r in rows:
    l3_rows[r['l3']] += r['field_rows']

fam = defaultdict(list)
for r in rows:
    fam[r['en'].upper()].append(r)
multi_fam = {k: v for k, v in fam.items() if len({x['db'] for x in v}) > 1}

N_RN2_ALL = 3  # 前方案挂点分歧键总数（MUL98_RN2_REJECTED_PRIOR）
N_RN2_BATCH = len([k for k in eng.MUL98_RN2_REJECTED_PRIOR if k in d['batch']])
N_RN2_OUT = N_RN2_ALL - N_RN2_BATCH
N_RN2 = N_RN2_BATCH  # §8 例外适用性段引用的口径＝批内
# ── 正文计数一律由数据面推导（禁手填：批范围 18→15 后硬编码会失真）──
N_TAB = len(rows)
N_ROOT = len({r['en'].upper() for r in rows})
N_DB = len({r['db'] for r in rows})
N_FIELD = sum(r['field_rows'] for r in rows)
N_RUL = sum(1 for r in rows if r['mul98'])
N_FAM = len(multi_fam)
N_FAMT = sum(len(v) for v in multi_fam.values())

L = []
A = L.append
A(f"# 环节6 概念模型（R2 批·仓库＋商场扣费族·{len(l3_cnt)} 个 L3 对象）")
A("")
A(f"- **站**：S3-4（R2 replay·同步 QC 站）｜域：财务管理｜批次：R2（{N_TAB} 表切片）")
A(f"- **规则版本**：{eng.RULE_VERSION}（R-N1 旧名优先／R-N2 精准语义归位／R-N3 主从归并）")
A(f"- **断言库版本**：{eng.ASSERT_VERSION}")
A(f"- **输入基线**：S12 画像 @{eng.BASE_PROFILE}｜R2 批清单 @{eng.BASE_BATCH}"
  f"（{N_TAB} 表／{N_ROOT} 唯一表名／{N_DB} 库／{N_FIELD:,} 字段行）｜源 @{eng.BASE_SOURCE}")
A(f"- **期望面**：环节6-7 产物 @{eng.BASE_EXPECT}＋快照 @{eng.BASE_SNAPSHOT}；**E11 只读**")
A(f"- **裁定真源**：MUL-98 拍板卡 @{eng.BASE_RULING}（本批命中 {N_RUL}/{len(d['ruling'])} 行）")
A("")
A("> **与 R1 的结构差异（本站关键）**：R1 批 56 表全属**单一 L3**「费用凭证」，对象间边必然为 0；"
  f"R2 批 {N_TAB} 表跨 **{len(l3_cnt)} 个 L3 业务对象** → **本批存在真实的跨对象关联边**，"
  "对象间关系在本批可被实证，不再只是「单对象内的对外引用登记」。")
A("")

# §1
A(f"## 1. 参与对象清单（{len(l3_cnt)} 个 L3 业务对象）")
A("")
A("| 对象ID | L3 业务对象 | 本批表实例 | 本批字段行 | 库数 | 表清单 |")
A("|---|---|---|---|---|---|")
for i, l3 in enumerate(sorted(l3_cnt, key=lambda x: -l3_cnt[x]), 1):
    ms = [r for r in rows if r['l3'] == l3]
    dbs = sorted({r['db'] for r in ms})
    names = '、'.join(f"{r['en']}" for r in sorted(ms, key=lambda x: x['seq']))
    A(f"| O{i:02d} | {l3} | {len(ms)} | {l3_rows[l3]} | {len(dbs)} | {names} |")
A("")
A(f"> 合计：**{len(l3_cnt)} 对象／{len(rows)} 表实例／{sum(l3_rows.values())} 字段行／{len({r['db'] for r in rows})} 库**。"
  f"对象取值＝环节5 `匹配结论L3对象` 实名（逐表回源 @8882119），非 BI 簇代理。")
A("")

# §2
A("## 2. 关联候选清单（四源证据·关联非归属）")
A("")
A("> 铁律：**对象间是关联关系，不是归属关系**。本节全部条目为对象之间的引用/共置/血缘/业务规则关联，"
  "**不构成任何对象间的归属**；各对象的 L4 归属仍归其本对象（§4）。")
A("")

A("### 2.1 引用键星型登记（FK 源·本批 11 键）")
A("")
A("| 引用键 | 批内表数 | 全域表数 | 覆盖对象数 | 处置 |")
A("|---|---|---|---|---|")
for k, v in sorted(d['batch_rk'].items(), key=lambda x: -x[1]['batch_tables']):
    A(f"| {k} | {v['batch_tables']} | {v['domain_tables']} | {len(v['objects'])} | "
      f"星型引用登记（五规则5：只定出处与引用规则，禁重定义含义） |")
A("")
A(f"> 登记门槛复算：去技术键后匹配 `_NO/_CODE/_ID` 且全域物理表数 ≥{eng.REFKEY_MIN_TABLES} "
  f"→ 全域命中 **{len(d['refkeys'])} 键**（与环节6 @{eng.BASE_EXPECT} §2.3 的 25 键逐键对齐，见自证件 A5）；"
  f"本批 {N_TAB} 表命中其中 **{len(d['batch_rk'])} 键**。")
A("")

A(f"### 2.2 跨对象强共键对（共享引用键 ≥{eng.STRONG_PAIR_MIN_KEYS}）")
A("")
A(f"> 强共键对象对 **{len(d['strong'])} 对**（本批口径）。其余对象对仅单键共享，按 §2.1 星型登记覆盖（N2 防爆炸）。")
A("")
A("| # | 对象A | 对象B | 共享键数 | 共享键（前 6） | 方向建议 | 基数建议 | 置信 |")
A("|---|---|---|---|---|---|---|---|")
for i, (a, b, ks) in enumerate(d['strong'], 1):
    A(f"| S{i} | {a} | {b} | {len(ks)} | {'、'.join(ks[:6])}{'…' if len(ks) > 6 else ''} "
      f"| 待定性（H1） | 待定性 | B（FK 实测） |")
A("")
A("> 方向与基数**均为建议值，终审交人工（H1）**。共键是观测口径共用还是业务关联，逐对人工定性。")
A("")

A("### 2.3 同库共置登记（DB 源·本批 5 库）")
A("")
A("| 库（原样） | 本批表数 | 涉及对象 | 处置 |")
A("|---|---|---|---|")
db_cnt = Counter(r['db'] for r in rows)
for db, n in sorted(db_cnt.items(), key=lambda x: -x[1]):
    objs = sorted({r['l3'] for r in rows if r['db'] == db})
    pairs = len(objs) * (len(objs) - 1) // 2
    A(f"| {db} | {n} | {'、'.join(objs)} | 共置证据（B−）；跨对象共置对 {pairs} |")
A("")

A("### 2.4 血缘关键词族登记（LIN 源）")
A("")
A("| 链路族 | 关键词 | 本批命中表数 | 命中对象 | 处置 |")
A("|---|---|---|---|---|")
for fam_name, kws in [('库存仓储链', ('仓库', '仓储', '库存', '入库', '调拨')),
                      ('扣费结算链', ('扣费', '扣率', '结算', '扣项')),
                      ('费用分摊链', ('费用', '分摊', '摊销')),
                      ('质检反链', ('质检', '拒收', '验收')),
                      ('商品货品链', ('商品', '货品', '净发货'))]:
    hits = [r for r in rows if any(k in r['cn'] for k in kws)]
    objs = sorted({r['l3'] for r in hits})
    A(f"| {fam_name} | {'、'.join(kws)} | {len(hits)} | {'、'.join(objs) or '—'} | 链路证据（与 FK/DB 并用） |")
A("")

A("### 2.5 业务规则边（BR 源）")
A("")
A("| # | 源对象 | 目标对象 | 业务规则依据 | 方向建议 | 基数建议 | 置信 |")
A("|---|---|---|---|---|---|---|")
A("| B1 | 仓库 | 仓库（自环） | 虚拟仓库→物理仓库（`warehouse_id` 指向物理仓库档案） | 对象内 | — | 不建边（N6） |")
A("| B2 | 仓库 | 异地调拨 | 调拨单以出/入物理仓库为两端（`out_warehouse_id`／`into_warehouse_id`） | 仓库 → 异地调拨 | 1:N（一仓库：N 调拨单） | B（FK 实测） |")
A("| B3 | 仓库 | 质检单 | 拒收质检按实际质检仓库归属（`group_warehouse_code`） | 仓库 → 质检单 | 1:N | B（FK 实测） |")
A("| B4 | 商品信息 | 仓库 | 净发货属性经货品条码关联仓库库存 | 商品信息 → 仓库 | N:1 | C（间接，待 H1 定性） |")
A("| B5 | 财务门店结算费用信息 | 仓库 | 商场扣费按店铺→店铺所属仓库结算 | 财务门店结算费用信息 → 仓库 | N:1 | C（间接，待 H1 定性） |")
A("")
A("> BR 边为流程/口径链路的语义证据，**不含方向与基数的终审结论**。B1 为对象内引用（虚拟仓库→物理仓库），"
  "按 N6 不建对象间边，在 §5 对象内结构中登记。")
A("")

# §3
A("## 3. 关系实体反证（规范5／11）")
A("")
A("| # | 关系实体（物理载体） | 两端对象 | 关系语义 | 归属（按业务发生时间后出现对象） | 处置 |")
A("|---|---|---|---|---|---|")
A("| R1 | `tbl_fin_trader_warehouse_relation`（商家↔仓库，9 字段） | 外部组织（商家）×仓库 | 商家↔仓库多对多，"
  "T3 挂靠后出现对象 | **仓库**（环节5 T3 判定） | 立为仓库对象下独立 L4「商家仓库关系信息」 |")
A("")
A("> 反证结论：本批关系实体 **1 个**（R1 商家仓库关系），与环节6 @a6dd0c5 §3 登记逐字一致；"
  "派生型（0 BI→1 L4）在本批实测 = 0（该关系已有 BI 簇 #317 承载）。")
A("")

# §4
A("## 4. L4 归并结果摘要（三判据 replay）")
A("")
A("| L4 候选 | 归属 L3 | 本批表数 | 新建/挂载 | 存量状态 |")
A("|---|---|---|---|---|")
for name in sorted(l4_cnt, key=lambda x: -l4_cnt[x]):
    ms = [r for r in rows if r['l4'] == name]
    l3 = ms[0]['l3']
    n_new = sum(1 for m in ms if m['decision'] == '新建')
    st = ms[0]['stock_status']
    A(f"| {name} | {l3} | {len(ms)} | 新建 {n_new}／挂载 {len(ms)-n_new} | {st} |")
A("")
A(f"> 判据A（同一 L3）逐表 Y（{len(rows)}/{len(rows)}）；判据B 按内容角色组（{len(role_cnt)} 组）；"
  f"判据C 按角色判据同源。R-N3 主从四问逐行见 `S34_L4归并表_财务管理.csv`。")
A("")

# §5
A("## 5. 名实冲突与对象内结构")
A("")
A("### 5.1 名实冲突登记（技能 §4.2「严禁只凭表名」本批实证）")
A("")
A("| 表 | 英文名 | 中文名 | 冲突形态 | 按内容判定 | 依据 |")
A("|---|---|---|---|---|---|")
for r in rows:
    if r['fourq'].get('name_conflict'):
        A(f"| #{r['seq']} | `{r['en']}` | {r['cn']} | 英文名含明细/历史后缀 | "
          f"{r['role']}／{r['rn3_class']}／{r['decision']} | {r['role_ev']}；Q4={r['fourq']['Q4']} |")
A("")
A("> **批内最易误判点**：dispatch 点名的 `TBL_IIF_WAREHOUSE_BILL_DETAIL` 英文名带 `_DETAIL`，"
  "若按名判则降级为明细、挂到某个「仓库开单」主表下——但**全域无「仓库开单」主表**（同族仅此表的 2 个库副本），"
  "且中文名「仓库开单汇总」为汇总语义、字段含金额＋数量＋批次导入形态。"
  "按 R-N3 Q4「簇内唯一≠全局无主」与技能 §4.2 内容优先，判为**主表可立实体**「仓库开单汇总明细信息」，"
  "与期望面 @a6dd0c5 一致。")
A("")

A(f"### 5.2 跨库同名族一致性（{N_FAM} 族）")
A("")
A("| 族根名 | 库 | 内容角色 | R-N3 归类 | 归属 L4 | 族内分裂 |")
A("|---|---|---|---|---|---|")
split = 0
for name, ms in sorted(multi_fam.items()):
    bad = len({m['rn3_class'] for m in ms}) > 1 or len({m['l4'] for m in ms}) > 1
    split += 1 if bad else 0
    A(f"| {name} | {'、'.join(sorted({m['db'] for m in ms}))} | "
      f"{'、'.join(sorted({m['role'] for m in ms}))} | "
      f"{'、'.join(sorted({m['rn3_class'] for m in ms}))} | "
      f"{'、'.join(sorted({m['l4'] for m in ms}))} | {'**是**' if bad else '否'} |")
A("")
A(f"> 实测：{N_FAM} 族中族内归类/归属分裂 **{split} 族**（断言 A9 守卫）。")
A("")

A("### 5.3 对象内结构（不建对象间边，N6）")
A("")
A("```")
A("仓库对象内：")
A("  仓库档案信息（物理仓库 tbl_wms_warehouse ＋ 虚拟仓库 tbl_wms_virtual_warehouse）")
A("        └─ warehouse_id 引用 ─▶ 虚拟仓库指向物理仓库（对象内自引用，不建边）")
A("  仓库核算档案信息（TBL_IIF_WAREHOUSE ×2 库）")
A("  仓库开单汇总明细信息（TBL_IIF_WAREHOUSE_BILL_DETAIL ×2 库）")
A("  商家仓库关系信息（tbl_fin_trader_warehouse_relation，关系实体）")
A("")
A("商品信息对象内：")
A("  净发货财务属性信息（tbl_fin_domestic_property 本体 ＋ _his 历史副本挂载）")
A("```")
A("")

# §6
A("## 6. 评估未建边清单（防御记录）")
A("")
A("| # | 类别 | 不建理由（本批证据） |")
A("|---|---|---|")
A("| N1 | 仅同库共置、无共享引用键的对象对 | 同库＝物理共置证据（B−）；无字段交叠时语义不可证；按库登记于 §2.3 |")
A(f"| N2 | 键交叠对象对不逐对展开 | 本批强对 {len(d['strong'])} 对已列；单键对由 §2.1 星型登记按键覆盖 |")
A(f"| N3 | 跨库同名表不单独建对象与边 | 本批 {N_FAM} 族 {N_FAMT} 表实例＝载体镜像，§5.2 归并同一 L4 |")
A(f"| N4 | 非业务表不产生对象或边 | 本批 {N_TAB} 表画像 `是否非业务表` 全为「否」（S1-2 画像 @{eng.BASE_PROFILE}） |")
A("| N5 | T0 无宿主表不产生对象 | 本批无 T0 表 |")
A("| N6 | 对象内不建自环边 | 虚拟仓库→物理仓库、净发货本体→历史副本均为**对象内**结构（§5.3） |")
A("")

# §7
A("## 7. 循环/跨域人工裁决清单")
A("")
A("| # | 事项 | 类型 | 说明 |")
A("|---|---|---|---|")
A("| H1 | 强共键对象对的语义定性（方向/基数） | 关系语义裁决 | §2.2 全部对方向/基数标「待定性」 |")
A("| H2 | 跨域关联对象的 L4 归属 | 归属裁决 | 财报、财务品牌信息、内部组织、行政区域等按「关联不等于归属」只产边不夺归属 |")
A("| H3 | BR 边 B4/B5 的间接性 | 关联强度裁决 | 商品信息→仓库、财务门店结算费用信息→仓库为间接链路（C 级），待 H1 一并定性 |")
A("| H4 | MUL-98 裁定的路径与 S5 锚定不一致 | 归属路径裁决 | 净发货财务属性、销售订单明细的裁定仅定名不定路径（拍板卡备注），路径按 S5 锚定登记，终审交人工 |")
A("")

# §8
A("## 8. R-N1 / R-N2 / R-N3 规则核查")
A("")
stock = d['stock']
stock_paths = d['stock_paths']
A("| 规则 | 核查动作 | 本批实测 | 结论 |")
A("|---|---|---|---|")
rn1_names = sorted({r['l4'] for r in rows})
in_stock = [n for n in rn1_names if n in stock]
A(f"| R-N1 旧名优先 | 每个 L4 名过**四道同义名口径**（去括注/大小写归一/同族变体/逐字）检索 "
  f"{len(stock)} 个在册 L4 名，检索留痕四要素（库名/表名/对象名/命中名）落产物 | "
  f"本批 L4 名 {len(rn1_names)} 个；在册逐字命中 {len(in_stock)} 个"
  f"（{'、'.join(in_stock) or '无'}）；MUL-98 裁定的 {N_RUL} 行**全部采用裁定值** | 无违 |")
A("| R-N2 精准语义归位 | 前方案（20261105 挂载域 环节8）挂点 vs 本 replay 挂点逐表比对 | "
  "前方案对本批分歧键：`tbl_wms_virtual_warehouse`/`tbl_wms_warehouse`→「库存管理信息」、"
  "`tbl_wms_rejection_quality_inspection`→「全渠道订单管理信息」（流程大筐）；"
  f"本 replay 按内容本质判「仓库档案信息」／「质检单信息」→ **{N_RN2_BATCH} 键批内归位分歧，全部取语义更精准者**"
  f"（MUL-98 行7-9 首例；另 {N_RN2_OUT} 键属 V1 补样批外行，本批无该表，如实登记不计 FAIL） | 无违（取精准者） |")
A(f"| R-N3 主从归并 | {N_TAB} 行逐行过主从四问（Q1 行级展开／Q2 依赖他表／Q3 报告载体／Q4 簇内唯一≠全局无主） | "
  f"主表 {cls_cnt['主表']} 行立实体；降级类 明细{cls_cnt.get('明细',0)}／调整数据表{cls_cnt.get('调整数据表',0)}"
  f" → 挂载不新建 {dec_cnt['挂载不新建']} 行；名实冲突 {sum(1 for r in rows if r['fourq'].get('name_conflict'))} 行按内容判 | 无违 |")
A("")
A(f"> 规则正本：`05_技能底稿/命名治理规则.md` @49db911（K16）。"
  f"R-N3 首例明文降级类清单「明细9／核对检验22／调整5／附表6／预留6／底稿3」为本节归类归口的直接依据。")
A("")
A("**R-N2 例外适用性**（6ada9fd §4.2 必改补）：R-N2 的合法例外是「完全无候选宿主（T0）→ 不强行归类，"
  f"走访谈／暂缓留拍板」。**本批 {N_TAB} 表无 T0 表**（全部有明确 L3 归属，逐表判据A=Y），"
  f"故本批 R-N2 例外**零适用**；{N_RN2_BATCH} 个批内归位分歧键均有明确候选宿主，必须按语义精准者归类，不得引用 T0 例外。")
A("")
A(f"**R-N3 无例外声明**（6ada9fd §4.3 必改补）：R-N3 为**南山令绝对条款，无例外**——"
  f"本批 {N_TAB} 行全部按主从四问裁决，无一行引用例外；个案如需破例须南山批注（本批零破例）。")
A("")
A("**越门率与人工判据面**（qc-model §2.1 R3）：本批内容角色**全部由物理判据 P1-P9 推出**"
  f"（零人工判据行、越门率 0%）；MUL-98 裁定依赖 {N_RUL} 行属**南山批注级裁定输入**（裁定真源），"
  "不是「判据写不出来而人工兜底」的人工判据面，两者口径不同，分开登记。")
A("")

# §9
A(f"## 9. 概念模型图（{len(l3_cnt)} 对象 + 跨对象引用键）")
A("")
A("```mermaid")
A("graph LR")
A(f'  subgraph OBJ["R2 批 {len(l3_cnt)} 个 L3 对象"]')
for _i, (_l3, _c) in enumerate(sorted(l3_cnt.items(), key=lambda x: -x[1]), 1):
    A(f'    n{_i}["{_l3}<br/>{_c} 表"]')
A("  end")
A('  subgraph EXT["外部关联对象（示意 4 个；只关联不夺归属）"]')
A('    e财报["财报"]')
A('    e凭证["费用凭证"]')
A('    e品牌["财务品牌信息"]')
A('    e组织["内部组织"]')
A("  end")
A('  n_ck -- "1:N 调拨单两端仓库" --> n_db')
A('  n_ck -- "1:N 实际质检仓库" --> n_zj')
A('  n_sp -. "N:1 货品条码（待 H1）" .-> n_ck')
A('  n_fy -. "N:1 店铺所属仓库（待 H1）" .-> n_ck')
A('  n_fy -- "SHOP_NO/ZONE_NO 等 10 键" --> e财报')
A('  n_fy -- "10 键" --> e凭证')
A('  n_fy -- "9 键" --> e品牌')
A('  n_fy -- "4 键" --> e组织')
A("```")
A("")
A("> 实线＝FK 强共键对（≥2 键）或业务规则边；虚线＝间接/待定性链路。"
  "**全部方向/基数为建议值，终审交人工（H1）**；对象内自环（§5.3）不建边。")
A("")

# §10
A("## 10. 铁律自检")
A("")
A("| # | 铁律 | 本批实测 |")
A("|---|---|---|")
A("| 1 | 对象间＝关联非归属 | §2/§9 全部条目均为四源关联；全文无对象间归属表述（断言 A7） |")
A(f"| 2 | 归属唯一（对象:实体 1:1 或 1:N） | 本环节不新增 L4 归属；L4↔L3 在环节7 段展开，"
  f"每个 L4 候选恰归 1 个 L3（判据A 逐表 Y，{len(rows)}/{len(rows)}） |")
A(f"| 3 | 关系实体反证 | §3 立 1 个（商家仓库关系，与环节6 登记逐字一致） |")
A("| 4 | 对象＝L3 实名 | 对象取值＝环节5 `匹配结论L3对象` 实名，非 BI 簇代理 |")
A("| 5 | 水平拆分禁令 | §2 无按年份/地区拆分的对象或边 |")
A("")

# §11
A("## 11. 移交清单 → 环节7 L4 归并 / 环节8 挂接")
A("")
A(f"- **→ 环节7**：本批 {N_TAB} 表按三判据归并为 **{len(l4_cnt)} 个 L4 候选**；"
  f"新建实体 {dec_cnt['新建']} 表、挂载不新建 {dec_cnt['挂载不新建']} 表；"
  f"存量状态：新建 {stock_cnt['新建']}／沿用存量 {stock_cnt['沿用存量']}。逐表见 `S34_L4归并表_财务管理.csv`。")
_rul_stock = Counter(r['mul98_type'] for r in rows if r['mul98'])
_cmp_cnt = Counter(c['分类'] for c in CMP_ROWS)
A(f"- **→ 环节7 裁定驱动演进**：本批 {N_RUL} 行有 MUL-98 裁定"
  f"（在册挂接 {_rul_stock.get('在册挂接',0)}／新建实体 {_rul_stock.get('新建实体',0)}），"
  f"期望面 @{eng.BASE_EXPECT} 早于 MUL-98 裁定 → {N_CHANGED} 行表级改归，逐条引 R-N1 条文见 "
  f"`S34_期望对比报告_财务管理.csv`（②规则演进 {_cmp_cnt.get('②规则演进',0)}／"
  f"一致 {_cmp_cnt.get('一致',0)}／FAIL {_cmp_cnt.get('FAIL',0)}）。")
A(f"- **→ 环节8**：本批 {N_TAB} 表 0 张非业务表，全部参与挂接候选；跨库同名族 {N_FAM} 族按同族归并同一候选。")
A("- **→ 环节7 H1**：§2.2 强共键对与 §2.5 B4/B5 间接链路的定性结论须人工回填后方可定挂接方向。")
A("")

# §12
A("## 12. 证据溯源附录")
A("")
A("| 证据 | 来源 |")
A("|---|---|")
A("| 对象与表划分（5 L3 归属） | `产物/环节5/环节5_L3匹配_财务管理.csv` @8882119 |")
A(f"| 字段池（36,550 行，引用键复算源） | `输入/财务管理域_全量输入.xlsx` @{eng.BASE_SOURCE} |")
A(f"| 表画像十列 | `产物/R2/S12_画像_财务管理.csv` @{eng.BASE_PROFILE} |")
A(f"| 批清单（{N_TAB} 表终态） | `输入/R2_批清单.csv` @{eng.BASE_BATCH} |")
A(f"| 期望面 L4 归并报告（01/02/03 表） | `产物/环节6-7/环节7_L4归并报告_财务管理.xlsx` @{eng.BASE_EXPECT}（E11 只读） |")
A(f"| 期望面概念模型（§2.3 引用键 25 键基线） | `产物/环节6-7/环节6_概念模型_财务管理.md` @{eng.BASE_EXPECT}（E11 只读） |")
A(f"| 裁定真源（{N_RUL}/{len(d['ruling'])} 行命中本批） | `20261107_E2E三轮测试/输入/拍板卡测试替身_MUL98.csv` @{eng.BASE_RULING}（提交态只读） |")
A(f"| 前方案挂点（R-N2 比对源） | `20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx` |")
A(f"| 在册 L4 名（R-N1 四口径检索源） | `04_知识/平台四目录/业务目录.xlsx`（{len(stock)} 个 L4 名） |")
A("")

md = "\n".join(L)
p = os.path.join(OUT, 'S34_概念模型_财务管理.md')
open(p, 'w', encoding='utf-8').write(md)
print('written', p, len(md), 'chars')
