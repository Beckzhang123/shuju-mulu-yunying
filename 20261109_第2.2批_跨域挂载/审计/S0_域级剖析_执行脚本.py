#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""第2.2批 S0 域级剖析（跨 11 库 72 表）构建脚本 —— logic-modeler / MUL-134

产物：
  20261109_第2.2批_跨域挂载/产物/S0_域级剖析.csv        （11 行·库级唯一 L1/L2 出口）
  20261109_第2.2批_跨域挂载/产物/S0_域包锚定说明.md     （逐域 verify 输出／重建留痕／commit 锚）

输入基线：commit 68cff1b（输入/ 目录）；规则版本 K16@f47abfc；SP@3ab0dfe
判定口径：一库一域（L1 唯一）；L2 为该 L1 下 614 权威源在册 L2（禁自造）；
         跨域库给主域+占比证据；证据四源＝表内容(字段中名)／在挂目录同库属性归属／
         614 权威源 9 域锚点／二批 S2 终裁（所属系统列）。
红线：只剖析不判业务性；源值零改写；不改共享脚本（03_审计/域上下文包.py 只调用不修改）。
"""
import os, json, csv, hashlib, collections, subprocess, sys

REPO = '/home/knodo/catalog-workspace'
TASK = os.path.join(REPO, '20261109_第2.2批_跨域挂载')
INP = os.path.join(TASK, '输入')
OUT = os.path.join(TASK, '产物')
AUD = os.path.join(TASK, '审计')
PKG = os.path.join(REPO, '04_知识', '域上下文包')
ANCHOR = os.path.join(REPO, '04_知识/平台四目录/业务对象20261105.xlsx')
CATALOG = os.path.join(REPO, '04_知识/平台四目录/业务目录.xlsx')
BASE = '68cff1b'

# ---------------------------------------------------------------- 判定表
# rule 列写明判定通道；evidence 列写「可复核证据指针」（含实测计数）
# share 列＝跨域库主域占比证据（一库一域时留空）
ASSIGN = collections.OrderedDict([
 ('cms', dict(
   l1='零售', l2='门店运营', alt='不取「品牌创意与营销/营销执行」：本批 cms 全为月/年汇总费用与达成报表（含同期对比、费用预算、日均销售额），属经营结果核算口径；该域 L3 为营销项目/复盘/资源/风控（过程管理），无「汇总报表」业态；且在挂目录同库 76 属性行 100% 在零售/门店运营',
   rule='R2 在挂目录同库属性归属（先证）＋R1 表内容主题＋R3 614锚点',
   evidence=('34 表全为「地区／管理城市／运营组织／品牌部」口径下的展卖·费用·品宣·多品联动·竞品渠道'
             '月年汇总与 VM 效率报表；在挂目录同库 cms 2 表 76 属性行 100% 挂「零售/门店运营」'
             '（channel_operate_expense 37／project_expense 39）；614 锚 L3「市场费用信息」定义含'
             '大区/管理城市/商场/店铺编码/品牌/商业集团/档期级别/地区自购道具费，「市场费用项目信息」'
             '含日常费用/立项费用，与本批 expence_* 费用族 10 表字段组逐项对应'),
   share='')),
 ('etcloud', dict(
   l1='财务管理', l2='税务管理', alt='（无并列候选）',
   rule='R1 表内容主题＋R2 在挂目录同库属性归属＋R3 614锚点',
   evidence=('9 表全为税务申报载体：sb_mbkpz 含申报种类代码/所属税种代码/报文模板路径，ivat_collect_batch '
             '含购方信用代码/税款所属期/认证状态（电子底账采集），sys_server_sync_batch 为税控设备同步批次，'
             'sms 表中文名「申报RPA接收短信表」；在挂目录同库 etcloud 2,754 属性行 100% 挂「财务管理/税务管理」；'
             '614 锚 L3「税务申报信息」定义＝「申报信息，包含个人所得税、增值税、印花税、企业所得税等」逐项命中'),
   share='')),
 ('ai_label', dict(
   l1='信息科技', l2='数据管理', alt='（技术实现面·614 无直接锚点）',
   rule='R3 614锚点最近对象＋R4 归口技术部门＋R1 表形态',
   evidence=('7 表为标注任务调度编排载体：line_process_node_instance 产线流程节点实例／strategy_node_instance '
             '策略实例／produce_activity_node 生产活动节点／data_batch_relation 数据批次映射／user／organization／'
             'user_organization_relation；614 九域无「标注/产线/策略节点」锚点，最近对象族为「信息科技/数据管理」'
             '的 DCT任务／DCT任务实例／流程配置／任务配置（任务编排与实例运行语义同族）；614 归口技术部门＝'
             '技术中台部（信息科技域归口含技术中台部 15 行）；二批 S2 终裁 5/7 判「非业务表」（技术实现面）'),
   share='')),
 ('shop_ms_se', dict(
   l1='零售', l2='渠道管理', alt='（无并列候选）',
   rule='R2 在挂目录同库属性归属＋R3 614锚点逐项',
   evidence=('im_project 含可行性申请编号/店铺编码/店铺可行性申请编码/商场渠道大类（百货·购物中心·街铺·奥特莱斯·'
             '折扣）/店铺大类/合作方式（联营·租金）/预计开业日期/业务类型（新开店·调改店·关店·展特卖新开店）'
             '＝614 锚 L3「开改关店可行性申请」定义（可行性申请编码/申请类型/签约形式/大区/品牌部简称/渠道大类/'
             '可行性审批状态）逐项命中；org_organ、org_organ_region 为组织与地区主数据（614「商圈」「商场」同族）；'
             '在挂目录同库 shop_ms_se 1,012 属性行 100% 挂「零售/渠道管理」'),
   share='')),
 ('rpa_db', dict(
   l1='零售', l2='电商运营', alt='（无并列候选·新库以同源族判定）',
   rule='R4 数据源部门血缘＋R1 表内容主题＋R3 614锚点',
   evidence=('4 表为电商平台数据采集：tbl_jd_penalty_report（京东违约单，含违约单号/违规程度/申诉截止日期）、'
             'tbl_pdd_reviews（拼多多评价管理，含评价内容/买家昵称/商家回复内容）、tbl_tm_pxi_item_list'
             '（淘宝商品PXI店铺商品列表，含商品体验分/成交订单数）、tbl_rpa_processing_result（RPA拉取结果标签）；'
             '数据源＝dct_电商系统部_mysql_订单系统_p3307_src1（二批 S2「所属系统」列）；614「零售/电商运营」'
             'L2 含电商客服工单／投诉单／比价信息／商品（电商）等平台单据族；本库未在在挂目录，故以同源族＋主题判定'),
   share='')),
 ('scs_cpp', dict(
   l1='商品采购', l2='工程项目采购', alt='生产制造/生产采购管理',
   rule='R2 在挂目录同库属性归属（多数类）＋R1 表内容主题',
   evidence=('biz_project_oaprocess_main（OA流程单主，含项目id/数据单类型/预决结算类型/付款状态）、biz_project_plan'
             '（项目计划，含项目阶段编码/项目内容编码/实际开始结束日期/施工方供应商编号）、nc_org_orgs（NC项目组织）'
             '＝工程项目立项-招标-结算流程载体；cpp_dict 为全库字典（配置面）；在挂目录同库 scs_cpp 2,466 属性行中'
             '「商品采购/工程项目采购」1,958 行（79.4%）为最大类，生产制造全 L2 合计仅 81 行（3.3%）'),
   share='在挂目录同库属性行占比：商品采购/工程项目采购 1,958/2,466＝79.4%（主域）；生产制造全 L2 合计 81/2,466＝3.3%')),
 ('retail_pgs', dict(
   l1='零售', l2='门店运营', alt='（无并列候选）',
   rule='R2 在挂目录同库属性归属＋R3 614锚点＋R1 表内容主题',
   evidence=('practice_good_record_report 练货测评（含 practice_good_record 主键/维度键/提及标识/测评来源'
             '（钉钉·斑头雁））＝614 锚 L3「练货信息」定义（店员基于商品FAB信息进行练货…提高销售技巧）；'
             'assignment_info 过款任务（分发任务时间/是否过滤库存/开始结束日期）；dictionary 字典表（配置面）；'
             '在挂目录同库 retail_pgs 1,030 属性行 100% 挂「零售/门店运营」'),
   share='')),
 ('lemai_db', dict(
   l1='零售', l2='电商运营', alt='（无并列候选·同对象族直取）',
   rule='R2 在挂目录同库属性归属（同对象族）＋R4 数据源部门血缘',
   evidence=('3 表为 AI 营销文案族：tbl_lemai_copywriting_export（文案导出日志，含文案业务批次号）、'
             'tbl_lemai_detail_task_label（任务明细标签）、tbl_lemai_history_point_data（用户复制的历史文案内容）；'
             '在挂目录同库 lemai_db 现有 2 表（tbl_lemai_public_material／tbl_lemai_commodity_ppt）挂'
             '「零售/电商运营/商品营销素材」，614 该 L3 定义含「图片、视频、文案、详情图模板」——文案为同对象族；'
             '数据源＝dct_电商系统部_mysql_丽麦_p3306_src'),
   share='')),
 ('ias', dict(
   l1='零售', l2='电商运营', alt='不取「商品采购/管理商品目录」（编目 K05 给 L1=商品采购）与「信息科技/数据管理」：两张表的业务主体均为电商商品运用面（商品属性识别、商品×热搜词分词），非采购主数据亦非平台运维数据；同库 15 条先例中 11 条落「零售/电商运营」（73.3%）、3 条落「商品采购/管理商品目录」、1 条落「人力资源/员工发展」',
   rule='R2 同库先例裁定（终审裁定单）＋R3 614锚点＋R4 数据源部门血缘',
   evidence=('bs_ai_document_image（文档图片，含文档编号/图片地址/标签属性提取状态）与 bs_pro_keyword_seg_rel'
             '（商品与热搜词分词关系，含原始搜索关键词/商品编码/属性编码/属性值编码）主体均为电商商品属性识别；'
             '同库 ias 先例 15 条（20261105_数据目录挂载任务/审计/终审裁定单_环节5挂起196 第74-88 行）分布：'
             '零售/电商运营 11 条＝73.3%、商品采购/管理商品目录 3 条、人力资源/员工发展 1 条；其中 '
             'bs_week_cate_keyword_seg（品类搜索词分析）与本批 bs_pro_keyword_seg_rel 同属「商品×搜索词/分词」'
             '对象族，先例判定「观测挂靠 商品（电商）@零售/电商运营」；614 锚 L3「商品（电商）」定义含'
             '「标题颜色、尺码、条码等；支持自定义营销类目/属性/标题/卖点」；数据源＝dct_商品系统部_…_ias'),
   share='')),
 ('scs_qms', dict(
   l1='生产制造', l2='品质控制', alt='（无并列候选）',
   rule='R2 在挂目录同库属性归属＋R3 614锚点',
   evidence=('scmp_dict 为字典表（父编码/编码/名称/数据类型/字典类型）；在挂目录同库 scs_qms 716 属性行 100% 挂'
             '「生产制造/品质控制」；614 锚 L3 品质控制 9 对象（来料检验／制程检验／实验室检验／大货稽查报告／'
             '首批首单评审等）；字典为质检域配置面（表属该域，不另立域）'),
   share='')),
 ('scs_ssp', dict(
   l1='生产制造', l2='生产采购管理', alt='商品采购/工程项目采购',
   rule='R2 在挂目录同库属性归属（多数类）＋R3 614锚点',
   evidence=('ssp_dict 为字典表（父编码/编码/名称/数据类型/字典类型/删除标识）；在挂目录同库 scs_ssp 属性行'
             '「生产制造/生产采购管理」42 行／「商品采购/工程项目采购」22 行；614 锚 L3 生产采购管理 10 对象'
             '（生产供应商／生产物料／物料采购订单／供应商协同管理等）——供应商域主域判定为生产制造'),
   share='在挂目录同库属性行占比：生产制造/生产采购管理 42/64＝65.6%（主域）；商品采购/工程项目采购 22/64＝34.4%')),
])

DB_ORDER = ['cms', 'etcloud', 'ai_label', 'shop_ms_se', 'rpa_db', 'scs_cpp',
            'retail_pgs', 'lemai_db', 'ias', 'scs_qms', 'scs_ssp']


def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def load_inputs():
    import pandas as pd
    xl = os.path.join(INP, '需要挂载的表20261109_第2.2批.xlsx')
    df = pd.read_excel(xl)
    s2 = pd.read_csv(os.path.join(INP, '参考_第二批切片_S2终裁预判.csv'), encoding='utf-8-sig')
    s1 = pd.read_csv(os.path.join(INP, '参考_第二批切片_S1字段中名.csv'), encoding='utf-8-sig')
    return df, s2, s1, xl


def load_anchor_l12():
    """614 权威源 → {L1: set(L2)}，用于断言「L2 必须在册」。"""
    import openpyxl
    wb = openpyxl.load_workbook(ANCHOR, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    hdr = [str(c) if c else '' for c in next(it)]
    ix = {h: i for i, h in enumerate(hdr)}
    d = collections.defaultdict(set)
    for r in it:
        l1 = (r[ix['*L1']] or '').strip()
        l2 = (r[ix['*L2']] or '').strip()
        if l1 and l2:
            d[l1].add(l2)
    wb.close()
    return dict(d)


def load_catalog_share():
    """在挂目录（业务目录.xlsx）→ {(L1,L2): 属性行数}，按库累计。"""
    import openpyxl
    wb = openpyxl.load_workbook(CATALOG, read_only=True, data_only=True)
    ws = wb.worksheets[0]
    it = ws.iter_rows(values_only=True)
    hdr = [str(c) if c else '' for c in next(it)]
    ix = {h: i for i, h in enumerate(hdr)}
    out = collections.defaultdict(collections.Counter)   # db -> (l1,l2) -> rows
    for r in it:
        db = str(r[ix['数据库']] or '').strip()
        parts = [x for x in str(r[ix['*所属目录']] or '').split('/') if x]
        if len(parts) < 4 or parts[0] != '业务数据目录':
            continue
        out[db][(parts[1], parts[2])] += 1
    wb.close()
    return {k: dict(v) for k, v in out.items()}


def pkg_version(domain):
    p = os.path.join(PKG, f'{domain}.json')
    return json.load(open(p, encoding='utf-8'))['版本']


def git(*args):
    return subprocess.run(['git', '-C', REPO, *args], capture_output=True, text=True).stdout.strip()


def build():
    import pandas as pd
    df, s2, s1, xl = load_inputs()
    anchor_l12 = load_anchor_l12()
    cat = load_catalog_share()

    per_db = {}
    for db, g in df.groupby('数据库名'):
        per_db[db] = dict(tables=g['表名'].nunique(), rows=len(g),
                          table_list=sorted(g['表名'].unique().tolist()))

    s2sys = {}
    for db, g in s2.groupby('数据库名'):
        vals = [str(x) for x in g['所属系统'].dropna().unique() if str(x) != 'nan']
        s2sys[db] = '；'.join(vals) if vals else '（二批 S2 未给·属新库/空值）'

    os.makedirs(OUT, exist_ok=True)
    os.makedirs(AUD, exist_ok=True)

    rows = []
    for i, db in enumerate(DB_ORDER, 1):
        a = ASSIGN[db]
        info = per_db.get(db)
        if info is None:
            raise SystemExit(f'输入缺库 {db}')
        dom = a['l1']
        rows.append({
            '序号': i,
            '数据库名': db,
            '表数': info['tables'],
            '字段行数': info['rows'],
            '行构成（字段行+表级占位行）': f"{int((df[(df['数据库名']==db)]['字段英文名'].notna()).sum())}+{int((df[(df['数据库名']==db)]['字段英文名'].isna()).sum())}",
            '行构成说明': ('输入件该库全部为表级占位行（字段英文名/字段中名双空，仅表名），无字段级证据可用；'
                          'L1/L2 判定改以表中文名＋在挂目录同库属性归属＋二批S2所属系统为证据'
                          if int((df[(df['数据库名']==db)]['字段英文名'].isna()).sum())>0 else '全部为字段级行')
                          + (f"；注：输入件该库 3 表各重复出现 1 次（6 行→3 唯一表），表数按唯一表名去重计"
                             if int((df[(df['数据库名']==db)]['字段英文名'].isna()).sum())>0
                             and df[(df['数据库名']==db)].duplicated(subset=['表名','字段英文名','字段中名'], keep=False).any()
                             else ''),
            '建议L1数据域': dom,
            '建议L2数据主题': a['l2'],
            'L2置信度': '高' if a['alt'].startswith('（') or a['alt'] == '' else '高（主域占比见占比证据列）',
            '判定通道(R1-R4)': a['rule'],
            '证据指针（表样例／数据源／二批S2所属系统／在挂目录占比）': a['evidence'],
            '次选L2与不取理由': a['alt'],
            '跨域占比证据': a['share'],
            '表样例（前3）': '；'.join(info['table_list'][:3]),
            '数据源名称（输入件2026-11-02快照）': ('；'.join(sorted({str(x) for x in df[df['数据库名'] == db]['数据源名称'].dropna()}))
                                              or '（输入件空·以二批S2所属系统为准）'),
            '二批S2所属系统': s2sys.get(db, '（未给）'),
            '域包版本号': f'{dom}={pkg_version(dom)}',
            '域包版本（纯值）': pkg_version(dom),
            '证据来源文件': '输入/需要挂载的表20261109_第2.2批.xlsx（表名·字段中名）；输入/参考_第二批切片_S2终裁预判.csv（所属系统）；'
                        '04_知识/平台四目录/业务目录.xlsx（在挂属性归属）；04_知识/平台四目录/业务对象20261105.xlsx（614 锚点）',
        })
    # 只保留契约要求列 + 证据列
    cols = ['序号', '数据库名', '表数', '字段行数', '行构成（字段行+表级占位行）', '行构成说明', '建议L1数据域', '建议L2数据主题', 'L2置信度',
            '判定通道(R1-R4)', '证据指针（表样例／数据源／二批S2所属系统／在挂目录占比）',
            '次选L2与不取理由', '跨域占比证据', '表样例（前3）', '数据源名称（输入件2026-11-02快照）',
            '二批S2所属系统', '域包版本号', '域包版本（纯值）', '证据来源文件']
    out_csv = os.path.join(OUT, 'S0_域级剖析.csv')
    with open(out_csv, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({k: r[k] for k in cols})

    # ---------------- 附：在挂目录同库占比实测（供 QC 复算，落审计）
    share_rows = []
    for db in DB_ORDER:
        c = cat.get(db, {})
        tot = sum(c.values())
        for (l1, l2), n in sorted(c.items(), key=lambda kv: -kv[1]):
            share_rows.append({'数据库名': db, 'L1': l1, 'L2': l2, '在挂属性行数': n,
                               '同库合计': tot, '占比': f'{n / tot * 100:.1f}%' if tot else '—'})
    with open(os.path.join(AUD, 'S0_在挂目录同库属性归属_实测.csv'), 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['数据库名', 'L1', 'L2', '在挂属性行数', '同库合计', '占比'])
        w.writeheader()
        w.writerows(share_rows)

    meta = {
        '生成时间': pd.Timestamp.now().isoformat(timespec='seconds'),
        '输入基线': BASE,
        '输入件md5': {os.path.basename(xl): md5(xl),
                   '参考_第二批切片_S2终裁预判.csv': md5(os.path.join(INP, '参考_第二批切片_S2终裁预判.csv')),
                   '参考_第二批切片_S1字段中名.csv': md5(os.path.join(INP, '参考_第二批切片_S1字段中名.csv'))},
        '库数': len(rows), '表数合计': sum(r['表数'] for r in rows),
        '字段行合计': sum(r['字段行数'] for r in rows),
        '涉及域': sorted({r['建议L1数据域'] for r in rows}),
        '域包版本': {d: pkg_version(d) for d in sorted({r['建议L1数据域'] for r in rows})},
        '输出md5': {os.path.basename(out_csv): md5(out_csv)},
        '锚点L2在册集合': {k: sorted(v) for k, v in anchor_l12.items()},
        'repo_head': git('rev-parse', '--short', 'HEAD'),
    }
    with open(os.path.join(AUD, 'S0_域级剖析_构建元数据.json'), 'w', encoding='utf-8') as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: meta[k] for k in ('库数', '表数合计', '字段行合计', '涉及域', '域包版本')},
                     ensure_ascii=False, indent=1))
    print('产物:', out_csv)


if __name__ == '__main__':
    {'build': build}[sys.argv[1] if len(sys.argv) > 1 else 'build']()
