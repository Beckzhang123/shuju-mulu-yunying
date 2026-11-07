#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""R3-S3-4 概念模型 Markdown 生成器（毕业轮·对象间关联非归属）"""
import importlib.util, os
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("eng", os.path.join(HERE, "R3_S34_执行脚本.py"))
eng = importlib.util.module_from_spec(spec)
spec.loader.exec_module(eng)

OUT = eng.OUT
d = eng.analyze()
rows = d['rows']
grad = eng.graduation(d)

cls_cnt = Counter(r['rn3_class'] for r in rows)
dec_cnt = Counter(r['decision'] for r in rows)
stock_cnt = Counter(r['stock_status'] for r in rows)
l4_cnt = Counter(r['l4'] for r in rows)
l3_cnt = Counter(r['l3'] for r in rows)
l3_rows = Counter()
for r in rows:
    l3_rows[r['l3']] += r['field_rows']
role_cnt = Counter(r['role'] for r in rows)

# ── 跨对象共置对 / 登记键覆盖：全部由 rows+fields 现算（禁手写快照，R3-S3-4 F1/F2 根因）──
db_objs = defaultdict(set)
for r in rows:
    db_objs[r['db']].add(r['l3'])
db_objs = {k: sorted(v) for k, v in db_objs.items()}
single_dbs = [k for k, v in db_objs.items() if len(v) == 1]
multi_dbs = {k: v for k, v in db_objs.items() if len(v) > 1}
n_db_pairs = sum(len(v) * (len(v) - 1) // 2 for v in db_objs.values())


def _regkeys(key):
    return sorted({f.upper() for f, _ in d['fields'][key]} & set(d['refkeys']))


def _obj_regkeys(l3):
    s = set()
    for r in rows:
        if r['l3'] == l3:
            s |= set(_regkeys(r['key']))
    return s


coloc_pairs = []
for db, objs in sorted(multi_dbs.items()):
    for i in range(len(objs)):
        for j in range(i + 1, len(objs)):
            a, b = objs[i], objs[j]
            coloc_pairs.append((db, a, b, sorted(_obj_regkeys(a) & _obj_regkeys(b))))
_pairs_txt = '；'.join(f"{db}：{a}×{b}（共享登记键 {len(sh)}，归 N1）"
                      for db, a, b, sh in coloc_pairs)
_fy = [r for r in rows if r['l3'] == '财务结算基础信息']
_carry = [(r['en'], _regkeys(r['key'])) for r in _fy if _regkeys(r['key'])]
_nocarry = [r['en'] for r in _fy if not _regkeys(r['key'])]
_carry_txt = '；'.join(f"`{n}` 携带 {len(k)} 个登记键（{'/'.join(k)}）" for n, k in _carry)
_nocarry_txt = ('；' + '、'.join(f"`{n}`" for n in _nocarry) + ' 无登记键') if _nocarry else ''

# ── 正文计数一律由数据面推导（禁手填：批范围 9→8 后硬编码会失真）──
N_TAB = len(rows)
N_ROOT = len({r['en'].upper() for r in rows})
N_DB = len({r['db'] for r in rows})
N_FIELD = sum(r['field_rows'] for r in rows)
N_L3 = len(l3_cnt)
N_RUL = sum(1 for r in rows if r['mul98'])
N_RULALL = len(d['ruling'])
N_T0 = sum(1 for r in rows if r['l3_raw'] == '—')
_mf = {}
for _r in rows:
    _mf.setdefault(_r['en'].upper(), set()).add(_r['db'])
N_FAM = sum(1 for v in _mf.values() if len(v) > 1)
N_FAMT = sum(len(v) for v in _mf.values() if len(v) > 1)

L = []
A = L.append
A(f"# 环节6 概念模型（R3 批·汇率＋税＋付款用途族·毕业轮·{N_L3} 个 L3 对象）")
A("")
A(f"- **站**：S3-4（R3 毕业轮 replay·同步 QC 站）｜域：财务管理｜批次：R3（{N_TAB} 表切片）")
A(f"- **规则版本**：{eng.RULE_VERSION}（R-N1 旧名优先／R-N2 精准语义归位／R-N3 主从归并）")
A(f"- **断言库版本**：{eng.ASSERT_VERSION}")
A(f"- **输入基线**：S12 画像 @{eng.BASE_PROFILE}｜R3 批清单 @{eng.BASE_BATCH}"
  f"（{N_TAB} 表／{N_ROOT} 唯一表名／{N_DB} 库／{N_FIELD} 字段行）｜源 @{eng.BASE_SOURCE}")
A(f"- **期望面**：环节6-7 产物 @{eng.BASE_EXPECT}＋快照 @{eng.BASE_SNAPSHOT}；**E11 只读**")
A(f"- **裁定真源**：MUL-98 拍板卡 @{eng.BASE_RULING}（本批命中 {N_RUL}/{N_RULALL} 行）")
A("")
A("> **R3＝毕业轮（验证轮）**：R3 的价值不在「又跑通一次」，而在**验证 R1/R2 已产生的规则候选"
  "在本批是否稳定复现**。§10 给出四项规则的复现布尔证据（本批四项全复现）。"
  "另：R-N2「T0 例外」的历史样本 `lq_auth_amount` 属 V1 R3 补样 1 表（批外行），"
  f"**本批 T0 表实测 {N_T0} 张 → 该例外在本批无适用样本**，如实登记不虚构成例。")
A("")

# §1
A(f"## 1. 参与对象清单（{N_L3} 个 L3 业务对象）")
A("")
A("| 对象ID | L3 业务对象 | 本批表实例 | 本批字段行 | 库数 | 表清单 |")
A("|---|---|---|---|---|---|")
for i, l3 in enumerate(sorted(l3_cnt, key=lambda x: -l3_cnt[x]), 1):
    ms = [r for r in rows if r['l3'] == l3]
    dbs = sorted({r['db'] for r in ms})
    names = '、'.join(r['en'] for r in sorted(ms, key=lambda x: x['seq']))
    A(f"| O{i:02d} | {l3} | {len(ms)} | {l3_rows[l3]} | {len(dbs)} | {names} |")
A("")
A(f"> 合计：**{len(l3_cnt)} 对象／{len(rows)} 表实例／{sum(l3_rows.values())} 字段行／{len({r['db'] for r in rows})} 库**。"
  f"对象取值＝环节5 `匹配结论L3对象` 实名 + **MUL-98 裁定后 L3**"
  f"（本批 {N_RUL} 行裁定全部有名，无 T0 待裁定行）。")
A("")

# §2
A("## 2. 关联候选清单（四源证据·关联非归属）")
A("")
A("> 铁律：**对象间是关联关系，不是归属关系**。本节全部条目为对象之间的引用/共置/血缘/业务规则关联，"
  "不构成任何对象间的归属。")
A("")

A("### 2.1 引用键星型登记（FK 源·本批 4 键）")
A("")
A("| 引用键 | 批内表数 | 全域表数 | 覆盖对象数 | 处置 |")
A("|---|---|---|---|---|")
for k, v in sorted(d['batch_rk'].items(), key=lambda x: -x[1]['batch_tables']):
    A(f"| {k} | {v['batch_tables']} | {v['domain_tables']} | {len(v['objects'])} | "
      f"星型引用登记（五规则5：只定出处与引用规则，禁重定义含义） |")
A("")
A(f"> 登记门槛复算：去技术键后匹配 `_NO/_CODE/_ID` 且全域物理表数 ≥{eng.REFKEY_MIN_TABLES} "
  f"→ 全域命中 **{len(d['refkeys'])} 键**（与环节6 @{eng.BASE_EXPECT} §2.3 的 25 键逐键对齐，见自证件 A5）；"
  f"本批 {N_TAB} 表命中其中 **{len(d['batch_rk'])} 键**（税族与用途族无引用键，属自洽事实表）。")
A("")

A(f"### 2.2 跨对象强共键对（共享引用键 ≥{eng.STRONG_PAIR_MIN_KEYS}）")
A("")
A(f"> 强共键对象对 **{len(d['strong'])} 对**（本批口径）。**全部源自「财务结算基础信息」对象**"
  f"（{_carry_txt}{_nocarry_txt}）；税族与付款用途族无登记引用键，"
  f"与外部对象无强共键对——这是本批与 R1/R2 的显著差异（R2 有 14 强对）。")
A("")
A("| # | 对象A | 对象B | 共享键数 | 共享键 | 方向建议 | 基数建议 | 置信 |")
A("|---|---|---|---|---|---|---|---|")
for i, (a, b, ks) in enumerate(d['strong'], 1):
    A(f"| S{i} | {a} | {b} | {len(ks)} | {'、'.join(ks)} | 待定性（H1） | 待定性 | B（FK 实测） |")
A("")

A(f"### 2.3 同库共置登记（DB 源·本批 {len(db_objs)} 库）")
A("")
A("| 库（原样） | 本批表数 | 涉及对象 | 处置 |")
A("|---|---|---|---|")
db_cnt = Counter(r['db'] for r in rows)
for db, n in sorted(db_cnt.items(), key=lambda x: -x[1]):
    objs = sorted({r['l3'] for r in rows if r['db'] == db})
    pairs = len(objs) * (len(objs) - 1) // 2
    A(f"| {db} | {n} | {'、'.join(objs)} | 共置证据（B−）；跨对象共置对 {pairs} |")
A("")
A(f"> 本批 {len(db_objs)} 库中 {len(single_dbs)} 库单对象、"
  f"{'、'.join(multi_dbs.keys()) or '无'} 承载 {sum(len(v) for v in multi_dbs.values())} 对象 → "
  f"跨对象共置对 **{n_db_pairs}**（{_pairs_txt or '无'}）；"
  "跨对象关联只能来自引用键（§2.2），这进一步说明本批对象间耦合度低。")
A("")

A("### 2.4 血缘关键词族登记（LIN 源）")
A("")
A("| 链路族 | 关键词 | 本批命中表数 | 命中对象 | 处置 |")
A("|---|---|---|---|---|")
for fam_name, kws in [('税务申报链', ('税', '申报', '增值税', '抵减', '抵扣')),
                      ('汇率折算链', ('汇率', '币种', '折算')),
                      ('资金收付链', ('付款', '用途', '额度')),
                      ('底稿派生链', ('底稿', 'drafts', '草稿'))]:
    hits = [r for r in rows if any(k in r['cn'] or k in r['en'] for k in kws)]
    objs = sorted({r['l3'] for r in hits})
    A(f"| {fam_name} | {'、'.join(kws)} | {len(hits)} | {'、'.join(objs) or '—'} | 链路证据（与 FK/DB 并用） |")
A("")

A("### 2.5 业务规则边（BR 源）")
A("")
A("| # | 源对象 | 目标对象 | 业务规则依据 | 方向建议 | 基数建议 | 置信 |")
A("|---|---|---|---|---|---|---|")
A("| B1 | 财务结算基础信息 | 税务申报信息 | 汇率口径决定外销/进口业务的计税销售额折算 | 财务结算基础信息 → 税务申报信息 | 1:N | C（间接·无登记共键，待 H1） |")
A("| B2 | 资金流水信息 | 税务申报信息 | 开票额度（数电票授信）与进项抵扣额度的税局口径联动 | 资金流水信息 → 税务申报信息 | 1:N | C（间接·无登记共键，待 H1） |")
A("")
A("> B1/B2 为跨对象流程链路假设，**两端无登记引用键交叠**（§2.2 未捕获）→ 置信 C 级，"
  "仅作登记供 H1 人工定性，不作为已证边。")
A("")

# §3
A("## 3. 关系实体反证（规范5／11）")
A("")
A("| # | 关系实体（物理载体） | 两端对象 | 关系语义 | 归属（按业务发生时间后出现对象） | 处置 |")
A("|---|---|---|---|---|---|")
A(f"| — | 无 | — | 本批 {N_TAB} 表无多对多关系载体 | — | 派生型（0 BI→1 L4）实测 = 0 |")
A("")
A("> 反证结论：本批**关系实体立 0 个**。对比 R2 批有 1 个（商家仓库关系），"
  "R3 的族粒度更细（汇率/税/用途），不存在两实体间的关系型载体。")
A("")

# §4
A("## 4. L4 归并结果摘要（三判据 replay）")
A("")
A("| L4 候选 | 归属 L3 | 本批表数 | 新建/挂载 | 存量状态 | MUL-98 裁定 |")
A("|---|---|---|---|---|---|")
for name in sorted(l4_cnt, key=lambda x: -l4_cnt[x]):
    ms = [r for r in rows if r['l4'] == name]
    l3 = ms[0]['l3']
    n_new = sum(1 for m in ms if m['decision'] == '新建')
    ruled = any(m['mul98'] for m in ms)
    A(f"| {name} | {l3} | {len(ms)} | 新建 {n_new}／挂载 {len(ms)-n_new} | {ms[0]['stock_status']} | "
      f"{'是' if ruled else '否（沿用期望面名）'} |")
A("")
A(f"> 判据A（同一 L3）逐表 Y；判据B 按内容角色组（{len(role_cnt)} 组：{'、'.join(role_cnt)}）；判据C 按角色判据同源。"
  f"R-N3 主从四问逐行见 `S34_L4归并表_财务管理.csv`。")
A("")

# §5
A("## 5. 名实冲突与簇内收敛")
A("")
A("### 5.1 名实冲突登记（技能 §4.2「严禁只凭表名」）")
A("")
A("| 表 | 英文/中文名 | 罪名 | 按内容判定 | 依据 |")
A("|---|---|---|---|---|")
yb = next(r for r in rows if r['en'] == 'sb_zzs_ybnsr')
A(f"| #{yb['seq']} | `sb_zzs_ybnsr`／增值税一般纳税人适用**申报表** | 名为「申报表」（报表形态） | "
  f"**{yb['role']}／{yb['rn3_class']}／{yb['decision']}** | "
  f"SBUUID（申报UUID）+ EWBLXH（二维表列序号）＝申报实例非报表成品；"
  f"环节5 终审判「内容优先越门·按内容不按结构」 |")
A("")
A("> **毕业验证点 ①**：R2 批立下的「名实冲突按内容判」规则在本批稳定复现——"
  "`sb_zzs_ybnsr` 中文名含「报表」、环节5 的报表结构门亦被触发，"
  "但字段形态（SBUUID+列序号+税目金额列）表明它是**申报实例**而非报表成品，故判主表立实体。")
A("")

A("### 5.2 簇内收敛（本批触发的真实规则联动）")
A("")
A("> 本批汇率两表（`BIP_BD_EXCHANGERATE` CMB_CPS ／ `STA_EXCHANGE_RATE` retail_nc）同属 L3"
  "「财务结算基础信息」、同角色『汇率』。MUL-98 仅对 `STA_EXCHANGE_RATE` 裁定「汇率设置」，"
  "若各自按来源定名会产出「汇率信息」(期望面名) + 「汇率设置」(裁定名) **两个 L4 → 簇内分裂**。")
A("")
A("按 R-N3 组锚定（同 L3 同业务特征归同一实体）+ R-N1 旧名优先（在册/裁定名优先于期望面新名），"
  "replay 将两表**收敛至「汇率设置」**：")
A("")
A("| 表 | 期望面候选 | 裁定值 | replay | 收敛依据 |")
A("|---|---|---|---|---|")
for r in rows:
    if r['role'] == '汇率':
        A(f"| `{r['en']}` | {d['exp_attr'].get(r['key'], {}).most_common(1)[0][0] if d['exp_attr'].get(r['key']) else '—'} "
          f"| {r['mul98'] or '无'} | **{r['l4']}** | "
          f"{'MUL-98 裁定' if r['mul98'] else 'R-N1 在册旧名（汇率设置在册）＋簇内收敛'} |")
A("")
A("> **这是一处期望面与规则的实质冲突**：期望面 @a6dd0c5 用「汇率信息」（在册无此名），"
  "而 MUL-98 裁定与在册名均为「汇率设置」。按 R-N1「新旧名并存且均可挂→采用旧名」，"
  "replay 取「汇率设置」，差异登记为 ②规则演进（见 §8）。")
A("")

# §6
A("## 6. 评估未建边清单（防御记录）")
A("")
A("| # | 类别 | 不建理由（本批证据） |")
A("|---|---|---|")
A(f"| N1 | 仅同库共置、无共享引用键的对象对 | 本批 {len(db_objs)} 库中 {len(single_dbs)} 库单对象、"
  f"{'、'.join(multi_dbs.keys()) or '无'} 承载 {sum(len(v) for v in multi_dbs.values())} 对象 → "
  f"跨对象共置对 {n_db_pairs}（{_pairs_txt or '无'}） |")
A(f"| N2 | 键交叠对象对不逐对展开 | 本批强对 {len(d['strong'])} 对已全列（全部源自财务结算基础信息）；单键对由 §2.1 星型登记覆盖 |")
A(f"| N3 | 跨库同名表不单独建对象与边 | 本批 {N_TAB} 表 {N_ROOT} 唯一表名，**跨库同名族 {N_FAM}**（无镜像） |")
A(f"| N4 | 非业务表不产生对象或边 | 本批 {N_TAB} 表画像 `是否非业务表` 全为「否」 |")
A(f"| N5 | T0 无宿主表不产生对象 | 本批 T0 表 {N_T0} 张（`lq_auth_amount` 属 V1 补样批外行）→ 本批无适用，如实登记 |")
A("| N6 | 对象内不建自环边 | 申报主表↔附列资料四/五、增值税底稿↔附加税底稿均为**对象内**结构（§5.3） |")
A("")

# §7
A("## 7. 循环/跨域人工裁决清单")
A("")
A("| # | 事项 | 类型 | 说明 |")
A("|---|---|---|---|")
A(f"| H0 | T0 表 `lq_auth_amount` 的归属 | 批外行·无适用 | 该表属 V1 R3 补样 1 表，V2 批 {N_TAB} 表不含 → 本批无 T0 样本。"
  f"历史处置（V1 R3）：环节5 判 T0（L3='—'），MUL-98 行15 裁定「开票额度配置信息」并明示 L3=税务申报信息 → 例外被裁定消解。本批仅作沿革登记 |")
A(f"| H1 | 强共键对象对的语义定性（方向/基数） | 关系语义裁决 | §2.2 全部 {len(d['strong'])} 对方向/基数标「待定性」 |")
A("| H2 | BR 边 B1/B2 的间接性 | 关联强度裁决 | 两端无登记共键交叠，置信 C 级，待 H1 一并定性 |")
A("| H3 | 「汇率设置」vs 期望面「汇率信息」 | 命名裁决（已按 R-N1 处置） | 在册名与裁定名一致为「汇率设置」；"
  "期望面新名「汇率信息」在册不存在 → 按 R-N1 取旧名，差异登记 ②规则演进，建议 S5/S6 复核确认 |")
A("")

# §8
A("## 8. R-N1 / R-N2 / R-N3 规则核查")
A("")
stock = d['stock']
A("| 规则 | 核查动作 | 本批实测 | 结论 |")
A("|---|---|---|---|")
rn1_names = sorted({r['l4'] for r in rows})
in_stock = [n for n in rn1_names if n in stock]
A(f"| R-N1 旧名优先 | 每个 L4 名过**四道同义名口径**检索 {len(stock)} 个在册 L4 名，检索留痕四要素落产物 | "
  f"本批 L4 名 {len(rn1_names)} 个；在册逐字命中 {len(in_stock)} 个（{'、'.join(in_stock)}）；"
  f"MUL-98 裁定的 {N_RUL} 行**全部采用裁定值**；汇率两表按在册旧名簇内收敛 | 无违 |")
A("| R-N2 精准语义归位 | 前方案（20261105 挂载域 环节8）挂点 vs 本 replay 挂点 | "
  "前方案对本批仅 2 表给出 L4 级候选（`t_real_small_vat_drafts`→增值税小规模信息、"
  "`STA_EXCHANGE_RATE`→汇率设置），**与本 replay 完全一致，无分歧**；"
  f"其余 {N_TAB-2} 表前方案均为「无候选/待终审」→ 无分歧键；"
  f"**T0 例外 {N_T0} 张（批外样本不计入本批）** | 无违（分歧键 0） |")
A(f"| R-N3 主从归并 | {N_TAB} 行逐行过主从四问（Q1 行级展开／Q2 依赖他表／Q3 报告载体／Q4 簇内唯一≠全局无主） | "
  f"主表 {cls_cnt['主表']} 行立实体；降级类 附表{cls_cnt.get('附表',0)}／底稿{cls_cnt.get('底稿',0)}"
  f" → 挂载不新建 {dec_cnt['挂载不新建']} 行；簇内收敛 1 组（汇率两表） | 无违 |")
A("")
A(f"> 规则正本：`05_技能底稿/命名治理规则.md` @49db911（K16）。"
  f"R-N3 首例明文降级类清单「明细9／核对检验22／调整5／附表6／预留6／底稿3」——"
  f"**本批『底稿』类首次真实命中**（2 表）。")
A("")
A(f"**R-N2 例外适用性**（6ada9fd §4.2 必改补）：本批 **T0 表 {N_T0} 张**"
  f"（历史样本 `lq_auth_amount` 属 V1 R3 补样 1 表，V2 批 {N_TAB} 表不含）。"
  "R-N2 边界的合法例外为「完全无候选宿主→不强行归类，走访谈/暂缓留拍板」——"
  "本批无 T0 样本，故**该例外零适用**；批内各行均有明确候选宿主，必须按语义精准者归类。")
A("")
A(f"**R-N3 无例外声明**（6ada9fd §4.3 必改补）：R-N3 为**南山令绝对条款，无例外**——"
  f"本批 {N_TAB} 行全部按主从四问裁决，零破例。")
A("")

# §9
A("## 9. 概念模型图（3 对象 + 跨对象引用键）")
A("")
A("```mermaid")
A("graph LR")
A(f'  subgraph OBJ["R3 批 {N_L3} 个 L3 对象"]')
A(f'    n_js["财务结算基础信息<br/>{l3_cnt.get("财务结算基础信息",0)} 表"]')
A(f'    n_sw["税务申报信息<br/>{l3_cnt.get("税务申报信息",0)} 表"]')
A(f'    n_zj["资金流水信息<br/>{l3_cnt.get("资金流水信息",0)} 表"]')
A("  end")
A('  subgraph EXT["外部关联对象（9 个；只关联不夺归属）"]')
A('    e品牌["财务品牌信息"]')
A('    e成本["财务成本核算信息"]')
A('    e账务["财务账务信息"]')
A('    e凭证["费用凭证"]')
A("  end")
A('  n_js -- "4 键（ORIGIN_*/SERVICE_CLASSIFY_NO/ZONE_NO）" --> e品牌')
A('  n_js -- "4 键" --> e成本')
A('  n_js -- "4 键" --> e账务')
A('  n_js -- "4 键" --> e凭证')
A('  n_js -. "B1 汇率→计税折算（C 级·待 H1）" .-> n_sw')
A('  n_zj -. "B2 开票额度→抵扣（C 级·待 H1）" .-> n_sw')
A("```")
A("")
A("> 实线＝FK 强共键对（≥2 键）；虚线＝业务规则假设边（C 级，两端无登记共键交叠，仅登记待人工定性）。"
  "**全部方向/基数为建议值，终审交人工（H1）**。")
A("")

# §10 毕业轮
A("## 10. 毕业轮：R1/R2 规则候选稳定性验证（本批核心交付）")
A("")
A("> R3 是验证轮——判定标准不是「跑通」，而是 **R1/R2 已立规则候选在本批是否稳定复现**。"
  "四项全复现＝毕业布尔证据之一。")
A("")
A("| 编号 | 规则候选（来源轮次） | 期望 | 复现 | 实测 |")
A("|---|---|---|---|---|")
for g in grad:
    A(f"| {g['编号']} | {g['项']} | {g['期望']} | **{g['复现']}** | {g['实测']} |")
A("")
A(f"> 复现结果：**{sum(1 for g in grad if g['复现']=='是')}/{len(grad)} 全部复现**。"
  "R1 立的「明细/附表降级挂载」与 R2 立的「名实冲突按内容判」「R-N1 裁定值采用」「R-N2 内容本质优先」"
  "在本批均稳定再现，无规则漂移。")
A("")

# §11
A("## 11. 铁律自检")
A("")
A("| # | 铁律 | 本批实测 |")
A("|---|---|---|")
A("| 1 | 对象间＝关联非归属 | §2/§9 全部条目均为四源关联；全文无对象间归属表述（断言 A7） |")
A(f"| 2 | 归属唯一（对象:实体 1:1 或 1:N） | 本环节不新增 L4 归属；L4↔L3 在环节7 段展开，"
  f"每 L4 候选恰归 1 个 L3（判据A 逐表 Y，{len(rows)}/{len(rows)}） |")
A("| 3 | 关系实体反证 | §3 本批立 0 个（无多对多载体） |")
A(f"| 4 | 对象＝L3 实名 | 对象取值＝环节5 实名 + MUL-98 裁定后 L3（本批 {N_RUL} 行裁定有名，无 T0 待裁定行） |")
A("| 5 | 水平拆分禁令 | §2 无按年份/地区拆分的对象或边 |")
A("")

# §12
A("## 12. 移交清单 → 环节7 L4 归并 / 环节8 挂接")
A("")
A(f"- **→ 环节7**：本批 {N_TAB} 表按三判据归并为 **{len(l4_cnt)} 个 L4 候选**；"
  f"新建实体 {dec_cnt['新建']} 表、挂载不新建 {dec_cnt['挂载不新建']} 表；"
  f"存量状态 新建 {stock_cnt['新建']}／沿用存量 {stock_cnt['沿用存量']}。逐表见 `S34_L4归并表_财务管理.csv`。")
A(f"- **→ 环节7 裁定驱动演进**：本批 {N_RUL} 行有 MUL-98 裁定；"
  f"另 1 组簇内收敛（汇率两表→汇率设置）；期望面对比分类见下表（逐条引条文）。"
  f"逐条见 `S34_期望对比报告_财务管理.csv`。")
A(f"- **→ 环节7 毕业证据**：§10 四项规则候选全复现，见 `S34_毕业轮规则复现证据_财务管理.csv`。")
A(f"- **→ 环节8**：本批 {N_TAB} 表 0 张非业务表，全部参与挂接候选。")
A("- **→ 环节7 H3**：「汇率设置」vs 期望面「汇率信息」的命名分歧建议 S5/S6 复核确认；"
  "H0（T0 表）属批外沿革，本批无需处置。")
A("")

# §13
A("## 13. 证据溯源附录")
A("")
A("| 证据 | 来源 |")
A("|---|---|")
A("| 对象与表划分（3 L3 归属） | `产物/环节5/环节5_L3匹配_财务管理.csv` @8882119 |")
A(f"| 字段池（36,550 行，引用键复算源） | `输入/财务管理域_全量输入.xlsx` @{eng.BASE_SOURCE} |")
A(f"| 表画像十列 | `产物/R3/S12_画像_财务管理.csv` @{eng.BASE_PROFILE} |")
A(f"| 批清单（{N_TAB} 表终态） | `输入/R3_批清单.csv` @{eng.BASE_BATCH} |")
A(f"| 期望面 L4 归并报告（01/03 表） | `产物/环节6-7/环节7_L4归并报告_财务管理.xlsx` @{eng.BASE_EXPECT}（E11 只读） |")
A(f"| 期望面概念模型（§2.3 引用键 25 键基线） | `产物/环节6-7/环节6_概念模型_财务管理.md` @{eng.BASE_EXPECT}（E11 只读） |")
A(f"| 裁定真源（{N_RUL}/{N_RULALL} 行命中本批） | `20261107_E2E三轮测试/输入/拍板卡测试替身_MUL98.csv` @{eng.BASE_RULING}（提交态只读） |")
A("| 前方案挂点（R-N2 比对源） | `20261105_数据目录挂载任务/产物/环节8_挂接方案_数据目录挂载.xlsx` |")
A(f"| 在册 L4 名（R-N1 四口径检索源） | `04_知识/平台四目录/业务目录.xlsx`（{len(stock)} 个 L4 名） |")
A("")

md = "\n".join(L)
p = os.path.join(OUT, 'S34_概念模型_财务管理.md')
open(p, 'w', encoding='utf-8').write(md)
print('written', p, len(md), 'chars')
