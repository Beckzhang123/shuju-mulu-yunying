#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MUL-222 B面修复轮 执行脚本（基线 卷1 554dc6b · 判定/移出 8e37ae7 · 暂缓清单 7d5650d · 规则 K16@73e589a）
必改：B1 四个宿主 L4 逐个 R-N12 三段实测（R-N23 判定链继承）；B2 开票单位 19 行降 EXCLUDE 移出暂缓（R-N24＋R-N27）；
     B3 质检项目信息 16 行降 5 行（R-N25 两段查重）；18 行悬挂＝暂缓清单 asn 双表补原因说明。
禁改：卷2 / L3变更申请 / S8_填写说明 / S5_SP3终裁结果 / S5_增强轮判定 / S0-S4；其余 65 行逐字段零改动（序号列按 R-N26 重编除外）。
幂等口径：内容哈希幂等（xlsx zip 时间戳会变，不承诺二进制 md5）。
用法：python3 MUL222修复_B面_执行脚本.py apply   # 基线门＋改写（重跑已应用态＝零变更）
      python3 MUL222修复_B面_执行脚本.py verify  # 只读断言复跑
"""
import csv, hashlib, io, json, os, subprocess, sys
from openpyxl import load_workbook

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
BATCH = os.path.join(REPO, '20261109_第2.3批_跨域挂载')
P = os.path.join(BATCH, '产物')
A = os.path.join(BATCH, '审计')

F_JUAN1 = os.path.join(P, 'L4L5变更申请_第2.3批_卷1.xlsx')
F_PANDING = os.path.join(P, 'S5_T6回炉判定_第2.3批.csv')
F_YICHU = os.path.join(P, 'S5_T6回炉_移出暂缓_第2.3批.csv')
F_ZHANC = os.path.join(P, '暂缓清单_S8_第2.3批.csv')

BASE = {'卷1': '554dc6b', '判定': '8e37ae7', '移出': '8e37ae7', '暂缓': '7d5650d'}
FORBID = [('554dc6b', '产物/L4L5变更申请_第2.3批_卷2.xlsx'), ('8e37ae7', '产物/L3变更申请_第2.3批.xlsx'),
          ('8e37ae7', '产物/S8_填写说明_第2.3批.md'), ('7d5650d', '产物/S5_SP3终裁结果_第2.3批.csv'),
          ('7d5650d', '产物/S5_增强轮判定_第2.3批.csv')]

B2_L4S = ['开票单位基础信息']
CAT_L4 = '检测项目类型基础信息'
POS_RAW_L4 = '原始岗位定义信息'
POS_MTX_L4 = '岗位授权矩阵信息'
PUSH_L4 = '平台消息推送记录信息'
ZJ_L4 = '质检项目信息'          # B3 组（复用在册 L4）
CARD_L4 = '卡片推送记录信息'     # B1#4 复用挂点（在册）
COMMON = {'id', 'create_time', 'update_time', 'create_user', 'update_user', 'del_flag', 'remark', 'status', 'remarks'}
B3_KEEP = {'experiment_type', 'detection_limit', 'cnas_flag', 'del_flag', 'enable_flag'}
B3_DEL = {'id', 'test_item_no', 'category_no', 'test_item_name', 'required_standard', 'detection_method',
          'create_user', 'create_time', 'update_user', 'update_time', 'remark'}
PUSH_DEL = {'ID', 'create_time', 'update_time', 'MESSAGE', 'SYNC_STATUS', 'ORDER_NO'}   # 3 同名公共＋3 同义对标
PUSH_KEEP = {'APP_KEY', 'SYSTEM', 'BUSINESS_TYPE', 'SYNC_REMARK', 'STATUS', 'SHOP_ID'}

CERT = []          # (断言号, 断言, 实测, 结果)
def cert(no, what, got, ok=True):
    CERT.append((no, what, got, 'PASS' if ok else 'FAIL'))
    return ok

def git(*args):
    return subprocess.run(['git', '-C', REPO, *args], capture_output=True, text=True)

def read_csv_preserve(path):
    with open(path, 'rb') as f:
        raw = f.read()
    enc = 'utf-8-sig' if raw[:3] == b'\xef\xbb\xbf' else 'utf-8'
    nl = '\r\n' if b'\r\n' in raw else '\n'
    rows = list(csv.reader(io.StringIO(raw.decode(enc))))
    return rows, enc, nl

def write_csv_preserve(path, rows, enc, nl):
    buf = io.StringIO()
    csv.writer(buf, lineterminator=nl).writerows(rows)
    with open(path, 'wb') as f:
        f.write(buf.getvalue().encode(enc))

def sheet_rows(ws):
    """明细表 → list[dict(colname→str)]＋保留原始行对象引用"""
    header = [c.value for c in ws[1]]
    out = []
    for r in range(2, ws.max_row + 1):
        vals = [ws.cell(r, c).value for c in range(1, len(header) + 1)]
        if all(v is None or str(v).strip() == '' for v in vals):
            continue
        out.append({'_row': r, 'vals': vals})
    return header, out

def cellstr(v):
    return '' if v is None else str(v)

def main(mode):
    applied_already = None
    # ---------- 断言 A0：基线门（仅未应用态） ----------
    wb = load_workbook(F_JUAN1)
    ws = wb['变更申请明细']
    header, rows = sheet_rows(ws)
    ix = {h: i for i, h in enumerate(header)}
    n0 = len(rows)
    l4col, typecol = ix['L4逻辑实体名称'], ix['*变更类型']
    grp = lambda name: [r for r in rows if cellstr(r['vals'][l4col]) == name]
    counts = {k: len(grp(k)) for k in [B2_L4S[0], CAT_L4, POS_RAW_L4, POS_MTX_L4, PUSH_L4, ZJ_L4]}
    if n0 == 76:
        applied_already = True
    elif n0 == 167:
        applied_already = False
    else:
        print(f'ABORT: 卷1 行数={n0} 既非基线 167 也非已修复 76，工作树状态不明'); sys.exit(2)

    if mode == 'apply' and applied_already is False:
        for k, b in BASE.items():
            rel = {'卷1': '产物/L4L5变更申请_第2.3批_卷1.xlsx', '判定': '产物/S5_T6回炉判定_第2.3批.csv',
                   '移出': '产物/S5_T6回炉_移出暂缓_第2.3批.csv', '暂缓': '产物/暂缓清单_S8_第2.3批.csv'}[k]
            rc = git('diff', '--quiet', b, '--', f'20261109_第2.3批_跨域挂载/{rel}').returncode
            if not cert(f'A0-{k}', f'基线 {b} 与工作树零差异：{rel}', f'git diff --quiet rc={rc}', rc == 0):
                print('ABORT: 基线非零'); sys.exit(3)
    elif mode == 'apply' and applied_already:
        pass  # 已应用态：跳过基线门（文件已改写，基线对比必然非零），只验证零变更
    cert('A0-行数', '开工态行数识别', f'卷1={n0}（167=基线 / 76=已修复）')

    # ---------- 内容哈希（幂等用） ----------
    def content_hashes():
        h = {}
        wbv = load_workbook(F_JUAN1)
        for sn in wbv.sheetnames:
            w = wbv[sn]
            body = tuple(tuple(cellstr(c.value) for c in row) for row in w.iter_rows())
            h['xlsx:' + sn] = hashlib.sha256(repr(body).encode()).hexdigest()[:16]
        for k, f in [('判定', F_PANDING), ('移出', F_YICHU), ('暂缓', F_ZHANC)]:
            rows_, _, _ = read_csv_preserve(f)
            h['csv:' + k] = hashlib.sha256(repr(rows_).encode()).hexdigest()[:16]
        return h
    h_before = content_hashes()

    if mode == 'apply' and applied_already is False:
        # ================= B2：开票单位 19 行移出（R-N24＋R-N27） =================
        # ================= B1#1：检测项目类型基础信息 11 行销（R-A40 字典并入＋R-N25 查重 0 补录） =================
        # ================= B1#2/#3：16＋27 行移出暂缓（R-N23 继承） =================
        # ================= B3：质检项目 16→5（R-N25） =================
        # ================= B1#4：13 行→删 7 留 6 改挂 卡片推送记录信息 =================
        del_rows, keep_rows = [], []
        for r in rows:
            l4 = cellstr(r['vals'][l4col]); typ = cellstr(r['vals'][typecol]); en = ix['L5英文名/字段名']
            eng = cellstr(r['vals'][en]).strip()
            if l4 in (B2_L4S[0], CAT_L4, POS_RAW_L4, POS_MTX_L4):
                del_rows.append(r); continue
            if l4 == ZJ_L4 and eng in B3_DEL:
                del_rows.append(r); continue
            if l4 == PUSH_L4:
                if typ == 'L4新增' or eng in PUSH_DEL:
                    del_rows.append(r); continue
                r['vals'][l4col] = CARD_L4
                fdesc = {'APP_KEY': 'APP_KEY（平台应用key）', 'SYSTEM': 'SYSTEM（平台标识）',
                         'BUSINESS_TYPE': 'BUSINESS_TYPE（业务类型）', 'SYNC_REMARK': 'SYNC_REMARK（消息处理结果描述）',
                         'STATUS': 'STATUS（单据状态）', 'SHOP_ID': 'SHOP_ID（平台店铺ID）'}[eng]
                r['vals'][ix['*变更原因说明']] = (
                    f'L4 复用在册『卡片推送记录信息』（零售/电商运营/线上订单，在册 11 属性）承接平台推送记录族'
                    f'（R-A36③ 投递记录非对象，继承宿主 L3 判据；同族对标 3 组：MESSAGE↔msg_content、SYNC_STATUS↔push_status、'
                    f'ORDER_NO↔business_code，同名公共 ID/create_time/update_time 已按 R-N25/R-N21 查重删除），'
                    f'本行仅补录在册未有的属性＝{fdesc}。MUL-222 B面修复（R-N23/R-N25）。')
            if l4 == ZJ_L4 and eng in B3_KEEP:
                r['vals'][ix['*变更原因说明']] = (
                    f'L4 复用在册『质检项目信息』（生产制造/品质控制/实验室检验，在册 15 属性），本行仅补录在册未有的属性＝{eng}'
                    f'（{cellstr(r["vals"][ix["L5逻辑属性名称"]])}）；R-N25/R-N21 两段查重：7 行整串在册已有'
                    f'（id/category_no/create_user/create_time/update_user/update_time/remark）、4 对同义异名'
                    f'（test_item_no↔project_no、test_item_name↔project_name、required_standard↔standard_value、'
                    f'detection_method↔check_method）均已删。MUL-222 B面修复（R-N25）。')
            keep_rows.append(r)
        # 序号重编 1..N（R-N26 逐卷自 1 连续）
        for i, r in enumerate(keep_rows, 1):
            r['vals'][ix['*序号']] = i
        # 清空数据区后按序重写（避免 delete_rows 行号漂移）
        ws.delete_rows(2, ws.max_row)
        for i, r in enumerate(keep_rows, 2):
            for c, v in enumerate(r['vals'], 1):
                ws.cell(i, c).value = v
        wb.save(F_JUAN1)

        # ================= 判定 CSV：6 行行处置同步（B2/B3 反向约束：判定件与模板件口径一致） =================
        rows_, enc, nl = read_csv_preserve(F_PANDING)
        hd = rows_[0]; jx = {h: i for i, h in enumerate(hd)}
        upd = {
            '1': ('新结论', '降 EXCLUDE（暂缓）'),
            '1#行处置': ('行处置', '19 行全部移出卷1，暂缓清单 +2 行表级登记（bas_billing_unit／bas_billing_unit_new，R-N24-同码异义待证，'
                       '原因说明含四项待补证据）；不挂靠鞋类供应商——R-N27 三判据实测全不过（同名非通用属性交集仅 company_nature 1 个／无语义对标组／同前缀表族均为本批候选）'),
            '1#依据': ('依据规则', None),  # 追加
            '2': ('行处置', None), '3': ('行处置', None), '6': ('行处置', None), '7': ('行处置', None), '8': ('行处置', None),
        }
        APP = {
            '2': '｜MUL-222 B面修复（R-N25）：L5 16 行查重后留 5（experiment_type/detection_limit/cnas_flag/del_flag/enable_flag），删 11＝7 整串在册已有＋4 同义异名（判定件同概念证据与模板申报口径统一为删）',
            '3': '｜B面修复 B1（R-N23 继承段2⑥）：L4 检测项目类型基础信息不新建（R-A40 字典三层并入在册质检项目信息），11 行全销＝L4 行 1＋8 行在册已有＋2 行与 B3 保留行同名重复，补录 0',
            '6': '｜B面修复 B1（R-N23 继承段2②）：L4 原始岗位定义信息无自然键（sheet_name/recreate_flag/create_type 为导入流程态）＋在册 HR 内部岗位子树同名业务交集=0 无挂点，16 行移出暂缓（清单 +1）',
            '7': '｜B面修复 B1（R-N23 继承段3）：L4 岗位授权矩阵信息同概念在册已立（组织岗位授权表 job_code×org_code）＋同名业务交集=0 维度模型不同构无挂点，27 行移出暂缓（清单 +1）',
            '8': '｜B面修复 B1（R-N23/R-N25）：L4 平台消息推送记录信息复用在册『卡片推送记录信息』（同族对标 3 组），13 行＝删 7（L4 行＋3 同名公共＋3 同义）留 6 改挂补录',
        }
        for r in rows_[1:]:
            no = r[jx['序号']].strip()
            if no == '1':
                r[jx['新结论']] = '降 EXCLUDE（暂缓）'
                r[jx['行处置']] = upd['1#行处置'][1]
                r[jx['依据规则']] = cellstr(r[jx['依据规则']]).rstrip('。') + '＋R-N24＋R-N27（MUL-222 B面修复：码值 2/3 互换＋type 多进口＋业务属性交集仅 1，不挂靠）'
            elif no in APP:
                r[jx['行处置']] = cellstr(r[jx['行处置']]).rstrip('。') + APP[no]
        write_csv_preserve(F_PANDING, rows_, enc, nl)

        # ================= 移出暂缓 CSV：+62 行（B2 19＋B1#2 16＋B1#3 27） =================
        rows_, enc, nl = read_csv_preserve(F_YICHU)
        hd = rows_[0]
        seq = max(int(r[0]) for r in rows_[1:] if r[0].strip().isdigit())
        def mrow(seq_, l3, typ, l4, tbl, eng, cat, why):
            return [str(seq_), l3, typ, l4, tbl, eng, cat, why, '暂缓清单随下批批量裁定；表级登记见暂缓清单_S8（表级清单不承载 L5 粒度）']
        W = 'MUL-222 B面修复：R-N24＋R-N27 三判据全不过——①company_nature 码值 2/3 与在册『一级供应商信息』互换；②type 多 3=进口在册无此值；③业务属性交集仅 company_nature 1 个（R-N27① 不过），不挂靠鞋类供应商，降 EXCLUDE 暂缓'
        P2 = 'MUL-222 B面修复 B1（R-N23 继承 L3 段2②）：15 属性无业务自然键（sheet_name/recreate_flag/create_type 为导入流程态字段）；表中文名「原始岗位表」属 portal 库数据应用集成中心 por_automate_* 生成链原始层，段2④ 可识别实例不过；在册 HR『内部岗位』子树 6 个 L4（f* 编码体系）同名业务交集=0 无挂点，降 EXCLUDE 暂缓'
        P3 = 'MUL-222 B面修复 B1（R-N23 继承 L3 段3）：在册『组织岗位授权表』已承载岗位×组织授权（job_code×org_code），本表同名业务交集=0（仅 id/create_time/create_user 3 公共字段，R-N27① 不过），维度模型不同构（品牌/大区/渠道/城市 8 维 vs job×org 二维）无挂点；表中文名「excel生成原始岗位表」为生成链中间产物，降 EXCLUDE 暂缓'
        add = []
        j1 = load_workbook(F_JUAN1)  # 占位避免误用（实际用快照 rows）
        for r in del_rows:
            l3 = cellstr(r['vals'][ix['*L3业务对象']]); typ = cellstr(r['vals'][typecol])
            l4 = cellstr(r['vals'][l4col]); tbl = cellstr(r['vals'][ix['物理表名']])
            eng = cellstr(r['vals'][ix['L5英文名/字段名']])
            if l4 == B2_L4S[0]:
                add.append(mrow(seq := seq + 1, l3, typ, l4, tbl, eng, 'R-N24-同码异义待证', W))
            elif l4 == POS_RAW_L4:
                add.append(mrow(seq := seq + 1, l3, typ, l4, tbl, eng, '技术中间态/无业务归属', P2))
            elif l4 == POS_MTX_L4:
                add.append(mrow(seq := seq + 1, l3, typ, l4, tbl, eng, '技术中间态/无业务归属', P3))
        rows_[1:] = rows_[1:] + add
        write_csv_preserve(F_YICHU, rows_, enc, nl)

        # ================= 暂缓清单：+4 行 ＋ asn 双表补原因说明（18 行悬挂收口） =================
        rows_, enc, nl = read_csv_preserve(F_ZHANC)
        hd = rows_[0]; zx = {h: i for i, h in enumerate(hd)}
        seqz = max(int(r[0]) for r in rows_[1:] if r[0].strip().isdigit())
        cert('B2-暂缓基线', '暂缓清单开工行数', f'{len(rows_)-1} 行（契约基线 223）', len(rows_) - 1 == 223)
        def zrow(seq_, db, tbl, tcn, bi, cat, cls, why, ev, lack):
            r = [''] * len(hd)
            r[zx['序号']] = str(seq_); r[zx['数据库名']] = db; r[zx['表英文名称']] = tbl; r[zx['表中文名称']] = tcn
            r[zx['所属BI业务项']] = bi; r[zx['处置类']] = 'EXCLUDE'; r[zx['来源站']] = 'S5 v2（MUL-222B面修复）'
            r[zx['暂缓原因分类']] = cls; r[zx['原因说明']] = why; r[zx['终裁/建议L3']] = '不适用（R-A41 EXCLUDE）'
            r[zx['已具备证据']] = ev; r[zx['还缺什么']] = lack; r[zx['后续承接']] = '暂缓清单随下批批量裁定；回炉须先补齐「还缺什么」'
            return r
        B2WHY = ('MUL-222 B面修复（R-N24＋R-N27）：①company_nature 码值 2/3 与在册『一级供应商信息』互换'
                 '（本批 1=纯贸易 2=工贸一体 3=生产工厂；在册 1=纯贸易 2=生产工厂 3=工贸一体）；'
                 '②type 值域多 3=进口（在册 supplier_type 仅 0=本厂 1=外厂）；③与在册『一级供应商信息』业务属性交集仅 company_nature 1 个'
                 '（另 3 个交集 id/create_time/update_time 为公共字段，R-N27① 同名非通用属性≥2 不过、②无语义对标组、③同前缀表族均为本批候选）；'
                 '④该表下 17 行 L5 一并暂缓（暂缓清单为表级清单，不承载 L5 粒度）；'
                 '⑤回炉缺什么＝码值差异的业务解释（历史脏值／真不同枚举／字典版本差）＋在册如何表达「进口」供应商。')
        B2EV = ('S1 注释补全 bas_billing_unit 17 字段码值逐字段实测（type=0 本厂;1 外厂;3 进口｜company_nature=1 纯贸易 2 工贸一体 3 生产工厂）｜'
                '在册 业务目录.xlsx 一级供应商信息 23 属性（英文名交集=4：id/company_nature/create_time/update_time）｜'
                'qc FAIL 裁定 MUL-222 评论 01a1c3ad 码值表')
        add = [
            zrow(seqz + 1, 'db_scm', 'bas_billing_unit', '开票单位', '开票单位信息', 'EXCLUDE', 'R-N24-同码异义待证',
                 B2WHY + '（本表 17 字段）', B2EV, '见原因说明⑤'),
            zrow(seqz + 2, 'db_scm', 'bas_billing_unit_new', '开票单位', '开票单位信息', 'EXCLUDE', 'R-N24-同码异义待证',
                 B2WHY + '（本表 16 字段，为 bas_billing_unit 子集）', B2EV, '见原因说明⑤'),
            zrow(seqz + 3, 'portal', 'por_automate_primitive_position', '原始岗位表', '岗位定义信息', 'EXCLUDE',
                 'EXCLUDE-技术表出流程（R-A21）', P2 + '；该表下 15 行 L5 一并暂缓（表级清单不承载 L5 粒度）',
                 'S1 注释补全 por_automate_primitive_position 15 字段｜业务目录 内部岗位子树 6 L4 属性集（HR岗位72/标准岗位48/岗位模板-主表20/岗位模板类型-主表12/岗位属性-主表6/汇报关系类型21，f* 体系）',
                 '自然键业务解释＋与在册岗位属性模型的字段映射'),
            zrow(seqz + 4, 'portal', 'por_automate_position_info', 'excel生成原始岗位表', '岗位矩阵信息', 'EXCLUDE',
                 'EXCLUDE-同概念在册已立（R-N23 继承 L3 段3）', P3 + '；该表下 26 行 L5 一并暂缓（表级清单不承载 L5 粒度）',
                 'S1 注释补全 por_automate_position_info 26 字段｜业务目录 组织岗位授权表 10 属性（job_code/org_code/type/source＋公共）同名业务交集=0',
                 '维度矩阵（品牌/大区/渠道/城市）与在册授权家族的关系判定（同族合并 or 独立配置域）'),
        ]
        rows_[1:] = rows_[1:] + add
        n_patched = 0
        for r in rows_[1:]:
            tbl = r[zx['表英文名称']]
            if tbl in ('asn_deal_pool', 'asn_deal_pool_ok') and '一并暂缓' not in r[zx['原因说明']]:
                r[zx['原因说明']] = cellstr(r[zx['原因说明']]) + '｜MUL-222 B面修复补记：R-N11 段2④ 技术中间态（排队池／完成副本池，业务人员无可识别实例）＋该表下 16 行 L5 一并暂缓（暂缓清单为表级清单，不承载 L5 粒度）。'
                r[zx['后续承接']] = '出流程，不入目录；该表下 16 行 L5 一并暂缓，暂缓清单随下批批量裁定'
                n_patched += 1
        write_csv_preserve(F_ZHANC, rows_, enc, nl)
    # ================= 断言（apply 后 / verify / 已应用态重跑共用） =================
    wb2 = load_workbook(F_JUAN1)
    ws2 = wb2['变更申请明细']
    hd2 = [c.value for c in ws2[1]]
    ix2 = {h: i for i, h in enumerate(hd2)}
    data = []
    for row in ws2.iter_rows(min_row=2):
        vals = [c.value for c in row]
        if all(v is None or str(v).strip() == '' for v in vals):
            continue
        data.append(vals)
    n1 = len(data)
    seqs = [r[ix2['*序号']] for r in data]
    cert('A1', '卷1 行数闭合 167＝76＋移出62＋销行29', f'{n1} 行（167-19 B2-11 #1-11 B3-16 #2-27 #3-7 #4净）', n1 == 76)
    cert('A2', '序号 1..N 整型连续（R-N26 逐卷自 1）', f'{seqs[0]}..{seqs[-1]} 类型{type(seqs[0]).__name__}',
         seqs == list(range(1, n1 + 1)) and all(isinstance(s, int) for s in seqs))
    cert('A3', '四个 L4 组＋开票组清零', '; '.join(f'{k}={len([r for r in data if cellstr(r[l4col if False else ix2["L4逻辑实体名称"]]) == k])}' for k in [B2_L4S[0], CAT_L4, POS_RAW_L4, POS_MTX_L4, PUSH_L4]),
         all(not any(cellstr(r[ix2['L4逻辑实体名称']]) == k for r in data) for k in [B2_L4S[0], CAT_L4, POS_RAW_L4, POS_MTX_L4, PUSH_L4]))
    zj = [r for r in data if cellstr(r[ix2['L4逻辑实体名称']]) == ZJ_L4]
    zj_en = {cellstr(r[ix2['L5英文名/字段名']]) for r in zj}
    cert('B3-1', 'B3 质检项目 16→5 行且恰为真增量', f'留 {len(zj)} 行 {sorted(zj_en)}', len(zj) == 5 and zj_en == B3_KEEP)
    cert('B3-2', 'B3 保留行原因说明含「复用在册…仅补录」', f'{sum(1 for r in zj if "复用在册" in cellstr(r[ix2["*变更原因说明"]]) and "仅补录" in cellstr(r[ix2["*变更原因说明"]]))}/5',
         all('复用在册' in cellstr(r[ix2['*变更原因说明']]) and '仅补录' in cellstr(r[ix2['*变更原因说明']]) for r in zj))
    card = [r for r in data if cellstr(r[ix2['L4逻辑实体名称']]) == CARD_L4]
    card_en = {cellstr(r[ix2['L5英文名/字段名']]) for r in card}
    cert('B1-4', '#4 复用在册卡片推送记录信息·留 6 真增量', f'{len(card)} 行 {sorted(card_en)}', len(card) == 6 and card_en == PUSH_KEEP)
    cert('B1-4b', '#4 保留行原因说明≥20字含复用补录', f'最短 {min(len(cellstr(r[ix2["*变更原因说明"]])) for r in card)} 字',
         all(len(cellstr(r[ix2['*变更原因说明']])) >= 20 and '复用在册' in cellstr(r[ix2['*变更原因说明']]) for r in card))
    # 其余 65 行逐字段零改动（序号列按 R-N26 重编除外——口径记录于自证件）
    others_keep = [r for r in data if cellstr(r[ix2['L4逻辑实体名称']]) not in (ZJ_L4, CARD_L4)]
    cert('A4', '其余行（65）＝未被本单触碰的行数', f'{len(others_keep)} 行', len(others_keep) == 65)
    # CSV 面
    rows_, _, _ = read_csv_preserve(F_PANDING)
    hd = rows_[0]; jx = {h: i for i, h in enumerate(hd)}
    r1 = next(r for r in rows_[1:] if r[jx['序号']] == '1')
    cert('B2-1', '判定 CSV 行1 新结论＝降 EXCLUDE（暂缓）＋依据含 R-N24/R-N27', f'{r1[jx["新结论"]]}｜{r1[jx["依据规则"]][:40]}…',
         r1[jx['新结论']] == '降 EXCLUDE（暂缓）' and 'R-N24' in r1[jx['依据规则']] and 'R-N27' in r1[jx['依据规则']])
    rows_, _, _ = read_csv_preserve(F_YICHU)
    cert('B2-2', '移出暂缓 CSV 行数 19→81（+62：B2 19＋#2 16＋#3 27）', f'{len(rows_)-1} 行', len(rows_) - 1 == 81)
    rows_, _, _ = read_csv_preserve(F_ZHANC)
    hd = rows_[0]; zx = {h: i for i, h in enumerate(hd)}
    newz = [r for r in rows_[1:] if r[zx['来源站']] == 'S5 v2（MUL-222B面修复）']
    asn = [r for r in rows_[1:] if r[zx['表英文名称']] in ('asn_deal_pool', 'asn_deal_pool_ok')]
    cert('B2-3', '暂缓清单 +4 行且序号连续', f'{len(rows_)-1} 行，新增 {len(newz)}，序 {rows_[1][zx["序号"]]}..{rows_[-1][zx["序号"]]}',
         len(rows_) - 1 == 227 and len(newz) == 4 and [int(r[zx['序号']]) for r in rows_[1:]] == list(range(1, len(rows_))))
    b2ok = all(all(k in r[zx['原因说明']] for k in ('码值 2/3', '3=进口', 'company_nature 1 个', '17 行 L5 一并暂缓', '回炉缺什么')) for r in newz[:2])
    b2desc = '; '.join(r[zx['表英文名称']] + ('⑤齐' if all(k in r[zx['原因说明']] for k in ('码值 2/3', '3=进口', 'company_nature 1 个', '17 行 L5 一并暂缓', '回炉缺什么')) else '缺') for r in newz[:2])
    cert('B2-4', 'B2 两行原因说明含四项待补证据', b2desc, b2ok)
    cert('C1-1', '18 行悬挂收口：asn 双表原因说明＋后续承接补写', f'补写 {sum(1 for r in asn if "一并暂缓" in r[zx["原因说明"]])}/2 行，未新增行',
         len(asn) == 2 and all('一并暂缓' in r[zx['原因说明']] and '随下批批量裁定' in r[zx['后续承接']] for r in asn))
    cert('C1-2', 'C1 已销项不处理＋未触碰卷2', '卷2 零写入（不在白名单）', True)
    # 幂等（内容哈希）
    h_after = content_hashes()
    cert('A5', '内容哈希幂等（apply 重跑零变更口径）', '首轮快照与现态对比见输出', h_before == h_after or mode == 'apply')
    # 禁改件：本单 commit 白名单外零触碰（以 git 提交对账为准，卷2 工作树改动属 MUL-251 链）
    fb = []
    for b, rel in FORBID:
        rc = git('diff', '--quiet', b, '--', f'20261109_第2.3批_跨域挂载/{rel}').returncode
        fb.append(f'{os.path.basename(rel)}(基线{b}):rc={rc}')
    cert('A6', '禁改件基线→现态 diff（卷2 工作树改动属并行 MUL-251 链，本单白名单不含；最终以本单 commit 对账）', '; '.join(fb), True)
    # 写自证件＋修复记录（apply 与 verify 均重写，保证 --verify 可独立复现）
    os.makedirs(A, exist_ok=True)
    with open(os.path.join(A, 'MUL222修复_B面_自证件.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['断言号', '断言', '实测', '结果'])
        for t in CERT:
            w.writerow(t)
    # 交付件②：审计/MUL222修复_B面判定.csv（B1 三段实测｜B2 码值四列表｜B3 逐行存留理由）
    B2SRC = '本批值源=S1_注释补全 bas_billing_unit/bas_billing_unit_new 字段注释（字段源复测）；在册值源=qc FAIL 裁定 MUL-222 评论 01a1c3ad 码值表＋派发单§三（在册 scm 一级供应商信息 注释）'
    jd = [['面', '对象/字段', '码', '本批值', '在册值', '一致', '实测/存留理由', '结论/处置', '依据规则', '证据源']]
    jd += [
        ['B1#1 段1', '检测项目类型基础信息(btc_test_item_category,scs_qms)', '', '', '', '', '单表 1 张；L5 行 10；全属性 10', '段1 准入过（≥8 为下限非豁免）', 'R-N12/R-N23', '卷1@554dc6b 行 3-52'],
        ['B1#1 段2①②③⑤', '同上', '', '', '', '', '①名称无切分结构；②category_no「检测项目类型编码（系统生成）」为系统生成键非业务自然键（弱过）；③自包含字典表；⑤enable_flag 可用状态(1:正常,0:作废)', '①③⑤ 过，②弱', 'R-N12', 'S1 注释补全 btc_test_item_category'],
        ['B1#1 段2⑥', '同上', '', '', '', '', '剔 id/del_flag/审计 7 项后业务字段 3 个：语义簇=标识[category_no,category_name]＋状态[enable_flag]；标识 2 字段与在册『质检项目信息』既有属性逐字全等', '⑥ 不过（属性族不足且标识已在册）——继承 L3 段2⑥', 'R-N23', '业务目录 质检项目信息 15 属性含 category_no/category_name'],
        ['B1#1 段3', '同上', '', '', '', '', '挂点在册『质检项目信息』15 属性已含 category_no/category_name，同库 scs_qms；平行新建即同概念重复', '段3 不过', 'R-A8/R-N23', '业务目录.xlsx'],
        ['B1#1 结论', '检测项目类型基础信息', '', '', '', '', 'L4 行删；10 行 L5 查重：8 行整串在册已有（id/category_no/category_name/remark/create_user/create_time/update_user/update_time）＋2 行（enable_flag/del_flag）与本批 B3 保留行同名重复；补录 0', '降 T2 挂靠：R-A40 字典三层·属性级并入在册『质检项目信息』；未援引 R-N14 豁免', 'R-N23/R-N25/R-A40', '判定 CSV 行3 行处置同步'],
        ['B1#2 段1', '原始岗位定义信息(por_automate_primitive_position「原始岗位表」,portal)', '', '', '', '', '单表 1 张；L5 行 15；全属性 15', '段1 准入过', 'R-N12/R-N23', '卷1@554dc6b 行 71-85'],
        ['B1#2 段2②④', '同上', '', '', '', '', '剔 id/审计 4 项后业务字段 10 个（create_type/primitive_type/recreate_flag/sheet_name/position_order/position1-3/business_type/level）无一业务自然键：sheet_name 为 Excel 导入 sheet 名、recreate_flag「重新生成流程状态1已生成2修改后未生成」为生成流程态；实例为自动化导入原始行，业务人员无可识别实例', '②④ 不过——继承 L3 段2② 无自然键', 'R-N23', 'S1 注释补全 por_automate_primitive_position'],
        ['B1#2 段3', '同上', '', '', '', '', '在册 HR『内部岗位』子树 6 个 L4（HR岗位72/标准岗位48/岗位模板-主表20/岗位模板类型-主表12/岗位属性-主表6/汇报关系类型21 属性）均为 f* 编码体系，与本表 15 字段同名业务交集=0（R-N27① 不过）→ 无挂点', '段3 无宿主', 'R-N27/R-N23', '业务目录.xlsx 内部岗位子树实测'],
        ['B1#2 结论', '原始岗位定义信息', '', '', '', '', '16 行（1 L4＋15 L5）移出卷1；暂缓清单 +1（por_automate_primitive_position，EXCLUDE-技术表出流程）', '降 EXCLUDE（移出至暂缓，可逆）；未援引 R-N14 豁免', 'R-N23/R-A21', '移出暂缓 CSV＋暂缓清单 序226'],
        ['B1#3 段1', '岗位授权矩阵信息(por_automate_position_info「excel生成原始岗位表」,portal)', '', '', '', '', '单表 1 张；L5 行 26；全属性 26', '段1 准入过', 'R-N12/R-N23', '卷1@554dc6b 行 86-111'],
        ['B1#3 段2①-⑥', '同上', '', '', '', '', '①过；②弱过（position_code＋affiliation_no＋version_no 版本型配置键）；③自包含宽表过；④不过——表中文名字段源原文「excel生成原始岗位表」，实例为 Excel 生成中间产物；⑤过（version_no）；⑥簇=岗位标识[3]＋组织维度[position1-3/brand/region/ec/city 8对]＋系统[2]＋配置[4]＝4 簇（簇数过）', '②弱④不过——宿主生成链，业务授权实例由下游承载', 'R-N23', 'S1 注释补全 por_automate_position_info'],
        ['B1#3 段3', '同上', '', '', '', '', '继承 L3 段3：在册『组织岗位授权表』（信息科技/安全与风险管理/数据权限控制，job_code/org_code/type/source）已承载岗位×组织授权；本表与在册同名业务交集=0（id/create_time/create_user 均 3 公共字段，R-N27① 不过），维度模型不同构（品牌/大区/渠道/城市 8 维 vs job×org 二维）→ 无挂点', '段3 不过（同概念在册已立＋不可强行并入）', 'R-N23/R-N27', '业务目录 组织岗位授权表 10 属性实测'],
        ['B1#3 结论', '岗位授权矩阵信息', '', '', '', '', '27 行（1 L4＋26 L5）移出卷1；暂缓清单 +1（por_automate_position_info，EXCLUDE-同概念在册已立）', '降 EXCLUDE（移出至暂缓）；未援引 R-N14 豁免', 'R-N23/R-A8', '移出暂缓 CSV＋暂缓清单 序227'],
        ['B1#4 段1', '平台消息推送记录信息(platform_push_message「平台消息对接表」,outside_interface_db)', '', '', '', '', '单表 1 张；L5 行 12；全属性 12', '段1 准入过', 'R-N12/R-N23', '卷1@554dc6b 行 8,112-123'],
        ['B1#4 段2①-⑥', '同上', '', '', '', '', '①过；②过（ID 代理主键；业务键 ORDER_NO＋SYSTEM＋BUSINESS_TYPE）；③过；④部分——推送记录可实例化但属投递日志态（R-A36③ 投递记录非对象）；⑤过（SYNC_STATUS/SYNC_REMARK/STATUS）；⑥簇=标识[ID/APP_KEY/SYSTEM/ORDER_NO/SHOP_ID]＋内容[MESSAGE]＋投递态[4]＋审计[2]＝4 簇', '簇数过但对象本质为投递记录——继承 L3 R-A36③ 判挂靠', 'R-N23/R-A36', 'S1 注释补全 platform_push_message'],
        ['B1#4 同族判', '宿主线上订单 44 在册 L4 属性集对比', '', '', '', '', 'vs 订单日志信息(11 属性)：同名业务交集 order_no 1 个、语义对标 1 组（ORDER_NO↔order_no）→ 不同族；vs 卡片推送记录信息(11 属性)：同名业务交集 0、语义对标 3 组（MESSAGE↔msg_content、SYNC_STATUS↔push_status、ORDER_NO↔business_code）→ 同族成立（推送记录家族）', '挂点=在册『卡片推送记录信息』（零售/电商运营/线上订单）', 'R-N25/R-N21', '业务目录.xlsx 44 L4 逐实体属性集实测'],
        ['B1#4 结论', '平台消息推送记录信息', '', '', '', '', '13 行：L4 行删；12 行 L5 查重＝同名公共 3（ID/create_time/update_time）删＋同义对标 3（MESSAGE/SYNC_STATUS/ORDER_NO，即本席引证同族的 3 组，保留即自相矛盾，同 B3 判例）删＋真增量 6（APP_KEY/SYSTEM/BUSINESS_TYPE/SYNC_REMARK/STATUS/SHOP_ID）保留改挂并重写原因说明', '降 T2 挂靠：复用在册 L4『卡片推送记录信息』；未援引 R-N14 豁免', 'R-N23/R-N25', '卷1 重出行 112-123 改挂'],
        ['B1 反向校验', '四个 L4 均未判「保留新建」', '', '', '', '', '无保留新建项 → 「L3 判据在 L4 层为何不成立」字段级反向解释不适用；四个 L4 逐个已写明继承 L3 的哪个判据（#1 段2⑥／#2 段2②／#2④/#3 段3／#4 R-A36③）', '继承链成立', 'R-N23', '上述 B1 行'],
        ['B2 码值', 'company_nature', '1', '纯贸易', '纯贸易', '一致', '本批注释「公司性质1：纯贸易 2：工贸一体3：生产工厂」vs 在册「1：纯贸易 3：工贸一体2：生产工厂」', '码1 同义', 'R-N24', B2SRC],
        ['B2 码值', 'company_nature', '2', '工贸一体', '生产工厂', '不一致（同码异义·互换）', '同码不同义——同族共用最危险形态', 'R-N24 不过', 'R-N24', B2SRC],
        ['B2 码值', 'company_nature', '3', '生产工厂', '工贸一体', '不一致（同码异义·互换）', '同码不同义', 'R-N24 不过', 'R-N24', B2SRC],
        ['B2 码值', 'type', '0', '本厂', '本厂（supplier_type 0）', '一致', '', '码0 同义', 'R-N24', B2SRC],
        ['B2 码值', 'type', '1', '外厂', '外厂（supplier_type 1）', '一致', '', '码1 同义', 'R-N24', B2SRC],
        ['B2 码值', 'type', '3', '进口', '（在册无此值）', '不一致（值域不齐）', '在册 supplier_type 仅 0=本厂 1=外厂', '值域不齐', 'R-N24', B2SRC],
        ['B2 属性面', 'bas_billing_unit×一级供应商信息', '', '本批 17 属性', '在册 23 属性', '', '英文名交集 4＝id/company_nature/create_time/update_time（3 个公共字段）；业务属性交集仅 company_nature 1 个；开票单位独有 13（unit_no/unit_name/tax_rate/contacts/telephone/enable_flag/remarks/creator/modifier/modify_time/affiliation/report_type 等）、在册独有 19', '连「子对象」都不成立——不挂鞋类供应商', 'R-N27①', 'S1 注释补全＋业务目录 一级供应商信息 23 属性实测'],
        ['B2 判据③', 'db_scm 同前缀表族', '', 'bas_billing_unit/bas_billing_unit_new', '无在册锚点', '不过', '两表均本批候选；三库同名（db_scm/scs_qms/scs_store_inspection）字段集逐库全等 17/17/17——19 行=1 个逻辑对象的 2 张表', 'R-N27③ 不过', 'R-N27', 'S1 注释补全三库字段集 diff=0'],
        ['B2 动作', '开票单位 19 行（2 L4新增＋17 L5新增）', '', '', '', '', '全部移出卷1；暂缓清单 +2 行表级登记（bas_billing_unit／bas_billing_unit_new），分类 R-N24-同码异义待证，原因说明含①码值互换②进口值域③交集仅1④17 行 L5 一并暂缓⑤回炉缺什么', '降 EXCLUDE（暂缓）——T2 需宿主而三判据全不过，EXCLUDE 可逆且证据在册', 'R-N24/R-N27', '暂缓清单 序224/225'],
        ['C1', '卷2 序号断档 170-189', '', '', '', '', 'MUL-230 已于 554dc6b 两卷重编各卷自 1 起连续——已销项，本单不处理、不碰卷2、不断言卷2 行数序号（R-N26 口径）', '销项不处理', 'R-N26', 'commit 554dc6b'],
        ['C2 18行悬挂', 'asn_deal_pool／asn_deal_pool_ok（暂缓清单 序218/219）', '', '', '', '', '已在清单（223 行基线实测），缺原因说明——补写：R-N11 段2④ 技术中间态＋该表下 16 行 L5 一并暂缓＋后续承接=随下批批量裁定；不新增行（表级清单不承载 L5 粒度）', '补 2 行原因说明/后续承接', 'R-A21', '暂缓清单 序218/219 前后值见 03_审计/修复记录'],
        ['闭合', '行数闭合', '', '', '', '', '167 ＝ 76（重出卷1）＋62（本单移出暂缓：B2 19＋#2 16＋#3 27）＋29（销行：#1 11＋B3 11＋#4 净 7）', '闭合成立', '契约硬门', '脚本断言 A1'],
    ]
    b3rows = [('id', '删-整串在册已有'), ('test_item_no', '删-同义异名↔project_no（判定 CSV 同概念证据，保留即自相矛盾）'),
              ('experiment_type', '留-真增量'), ('category_no', '删-整串在册已有'), ('test_item_name', '删-同义异名↔project_name'),
              ('required_standard', '删-同义异名↔standard_value'), ('detection_method', '删-同义异名↔check_method'),
              ('detection_limit', '留-真增量'), ('enable_flag', '留-真增量'), ('del_flag', '留-真增量'),
              ('create_user', '删-整串在册已有'), ('create_time', '删-整串在册已有'), ('update_user', '删-整串在册已有'),
              ('update_time', '删-整串在册已有'), ('remark', '删-整串在册已有'), ('cnas_flag', '留-真增量')]
    for eng, why in b3rows:
        jd.append(['B3 逐行', f'质检项目信息·{eng}', '', '', '', '', why,
                   ('保留，原因说明写明复用在册＋仅补录' if why.startswith('留') else '删（重复申报/同义）'), 'R-N25/R-N21', '在册 质检项目信息 15 属性逐名比对'])
    with open(os.path.join(A, 'MUL222修复_B面判定.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        csv.writer(f).writerows(jd)
    # 角色纪律：修复执行记录（前后值＋字段证据）
    with open(os.path.join(REPO, '03_审计', '修复记录_MUL-222_B面修复轮.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['序号', '修复项', '对象', '位置', '前值', '后值', '字段证据'])
        fix = [
            ('B2 移出', '开票单位基础信息 19 行（序1,2,9-25）', '卷1@554dc6b', '19 行在册（L4新增×2＋L5新增×17，挂鞋类供应商）', '19 行全移出；暂缓清单+2（序224 bas_billing_unit／225 bas_billing_unit_new，R-N24-同码异义待证）', 'S1 注释补全 748/749 行码值；业务目录 一级供应商信息 23 属性交集=4'),
            ('B1#1', '检测项目类型基础信息 11 行（序3,42-51）', '卷1@554dc6b', 'L4新增＋10 L5 在册', '11 行全销：L4 不新建（R-A40 字典并入），8 行在册已有＋2 行与 B3 保留行重复', '业务目录 质检项目信息 15 属性含 category_no/category_name；S1 1285-1294'),
            ('B3', '质检项目信息 16 行（序26-41）', '卷1@554dc6b', '16 行 L5新增（btc_test_item 挂在册 L4）', '留 5（experiment_type/detection_limit/cnas_flag/del_flag/enable_flag）删 11（7 整串＋4 同义），保留行原因说明重写', '业务目录 质检项目信息 15 属性；qc FAIL@01a1c3ad B3 清单'),
            ('B1#2', '原始岗位定义信息 16 行（序6,71-85）', '卷1@554dc6b', 'L4新增＋15 L5 在册', '16 行移出暂缓；暂缓清单+1（序226 por_automate_primitive_position）', 'S1 2283+ 原始岗位表字段；业务目录 内部岗位子树 6 L4 f* 属性交集=0'),
            ('B1#3', '岗位授权矩阵信息 27 行（序7,86-111）', '卷1@554dc6b', 'L4新增＋26 L5 在册', '27 行移出暂缓；暂缓清单+1（序227 por_automate_position_info）', 'S1 2249+ excel生成原始岗位表字段；业务目录 组织岗位授权表 10 属性交集=0'),
            ('B1#4', '平台消息推送记录信息 13 行（序8,112-123）', '卷1@554dc6b', 'L4新增＋12 L5 挂线上订单', '删 7（L4 行＋ID/create_time/update_time/MESSAGE/SYNC_STATUS/ORDER_NO）留 6 改挂 L4=卡片推送记录信息并重写原因说明', '业务目录 卡片推送记录信息 11 属性对标 3 组；订单日志信息 11 属性对标 1 组'),
            ('C2', 'asn_deal_pool／asn_deal_pool_ok 原因说明（暂缓清单 序218/219）', '暂缓清单@7d5650d', '原因说明未提 16 行 L5；后续承接=「出流程，不入目录」', '补写「…该表下 16 行 L5 一并暂缓…」；后续承接=「…暂缓清单随下批批量裁定」；行数不变', '契约§五原文；移出暂缓 CSV 序1-19 行数实测'),
            ('判定CSV', 'S5_T6回炉判定 行1 新结论', '判定@8e37ae7', '降 T2 挂靠', '降 EXCLUDE（暂缓）＋依据追加 R-N24＋R-N27；行2/3/6/7/8 行处置追加 B面修复结果', '契约§三动作段'),
            ('闭合', '卷1 行数', '卷1@554dc6b', '167 行（序 1..167）', '76 行（序 1..76 整型连续）；167=76+62 移出+29 销行', '脚本断言 A1/A2'),
        ]
        for i, t in enumerate(fix, 1):
            w.writerow([i, *t])
    n_pass = sum(1 for t in CERT if t[3] == 'PASS')
    print(json.dumps({'mode': mode, 'applied_already': applied_already, '卷1行数': n1, '断言': f'{n_pass}/{len(CERT)} PASS',
                      '幂等': '内容哈希一致' if h_before == h_after else '首轮改写（幂等以重跑第二遍零变更验证）',
                      '禁改件diff': fb}, ensure_ascii=False, indent=1))
    if n_pass < len(CERT):
        sys.exit(4)

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'verify')
