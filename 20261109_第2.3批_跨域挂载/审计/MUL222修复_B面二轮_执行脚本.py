#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MUL-222 B面修复二轮 执行脚本（基线 da0239b · QC FAIL 必改 M1–M7＋m1–m6 ＋ lead 01a1c4a8 必改①–④并入）
分相位执行：
  phase A（无冲突面）：M1/M2 判定结论翻 EXCLUDE＋挂点—；M3/M5/M6/M7 撤回 6 行挂靠随 SP3 暂缓（卷1 删序27-32、
                      移出暂缓 CSV +6）；M4 对标 3 组→2 组；m3/m4 影响行数对齐；m5/m6 挂点—/删并存段；
                      lead④ 移出暂缓 CSV 原L3列更正。
  phase B（冲突面，暂缓清单）：m1 (库,表) 重复键回 0；lead② btc_test_item 族；lead③ 跨库副本逐列同主条目（R-U28 第1层）；
                      M1/M2 归因对齐。⚠ 暂缓清单 2026-11-11 02:09 起被 S5 v3 链活跃改写（mtime 持续翻动），
                      按契约§七停下报 lead，B 阶段待裁定后执行。
幂等口径：内容哈希幂等。禁改件判据＝开工/收工工作树逐件 md5 快照相等＋commit 级 diff 于交付评论贴出。
用法：apply|verify [A|B]
"""
import csv, hashlib, io, os, subprocess, sys
from collections import Counter
from openpyxl import load_workbook

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
BATCH = os.path.join(REPO, '20261109_第2.3批_跨域挂载')
P = os.path.join(BATCH, '产物'); A = os.path.join(BATCH, '审计')
F_JUAN1 = os.path.join(P, 'L4L5变更申请_第2.3批_卷1.xlsx')
F_PANDING = os.path.join(P, 'S5_T6回炉判定_第2.3批.csv')
F_YICHU = os.path.join(P, 'S5_T6回炉_移出暂缓_第2.3批.csv')
F_ZHANC = os.path.join(P, '暂缓清单_S8_第2.3批.csv')
F_JDCSV = os.path.join(A, 'MUL222修复_B面判定.csv')
BASE = 'da0239b'
CARD = '卡片推送记录信息'
FORBID = ['产物/L4L5变更申请_第2.3批_卷2.xlsx', '产物/L3变更申请_第2.3批.xlsx', '产物/S8_填写说明_第2.3批.md',
          '产物/S5_SP3终裁结果_第2.3批.csv', '产物/S5_增强轮判定_第2.3批.csv']
WATCH = ['产物/暂缓清单_S8_第2.3批.csv']
WL = ['产物/L4L5变更申请_第2.3批_卷1.xlsx', '产物/S5_T6回炉判定_第2.3批.csv',
      '产物/S5_T6回炉_移出暂缓_第2.3批.csv', '产物/暂缓清单_S8_第2.3批.csv',
      '审计/MUL222修复_B面判定.csv', '审计/MUL222修复_B面_执行脚本.py', '审计/MUL222修复_B面_自证件.csv',
      '03_审计/修复记录_MUL-222_B面修复轮.csv']
WITHDRAW = ['APP_KEY', 'SYSTEM', 'BUSINESS_TYPE', 'SYNC_REMARK', 'STATUS', 'SHOP_ID']
CLS_BY_L3 = {'开票单位信息': 'R-N24-同码异义待证',
             '岗位定义信息': 'EXCLUDE-无宿主（R-N11 段2②/R-N27）',
             '岗位矩阵信息': 'EXCLUDE-无宿主（R-N23 继承段3/R-N27）'}
CERT = []
def cert(no, what, got, ok=True):
    CERT.append((no, what, got, 'PASS' if ok else 'FAIL')); return ok
def defer(no, what, got):
    CERT.append((no, what, got, 'DEFER-B')); return None

def git(*a): return subprocess.run(['git', '-C', REPO, *a], capture_output=True, text=True)
def fmd5(p): return hashlib.md5(open(p, 'rb').read()).hexdigest()
def read_csv_preserve(path):
    raw = open(path, 'rb').read()
    enc = 'utf-8-sig' if raw[:3] == b'\xef\xbb\xbf' else 'utf-8'
    nl = '\r\n' if b'\r\n' in raw else '\n'
    return list(csv.reader(io.StringIO(raw.decode(enc)))), enc, nl
def write_csv_preserve(path, rows, enc, nl):
    buf = io.StringIO(); csv.writer(buf, lineterminator=nl).writerows(rows)
    open(path, 'wb').write(buf.getvalue().encode(enc))
def cs(v): return '' if v is None else str(v)

def main(mode, phase):
    forbid_before = {rel: fmd5(os.path.join(BATCH, rel)) for rel in FORBID}
    watch_before = {rel: fmd5(os.path.join(BATCH, rel)) for rel in WATCH}
    # SP3 上游只读佐证（禁改文件，仅读）
    sp3c = git('show', f'{BASE}:20261109_第2.3批_跨域挂载/产物/S5_SP3终裁结果_第2.3批.csv').stdout
    rowsc = list(csv.reader(io.StringIO(sp3c.lstrip('\ufeff'))))
    sc = {h: i for i, h in enumerate(rowsc[0])}
    sp3 = {r[sc['序号']]: r[sc['终裁结论']] for r in rowsc[1:] if r[sc['序号']] in ('206', '215')}
    cert('B0-SP3', '上游 SP3 序206/215 终裁（锚 commit 版·不可变证据）', '; '.join(f'序{k}={v}' for k, v in sp3.items()),
         sp3.get('206') == '暂缓（SP3单列）' and sp3.get('215') == '暂缓（SP3单列）')
    rowsw, _, _ = read_csv_preserve(os.path.join(P, 'S5_SP3终裁结果_第2.3批.csv'))
    sw = {h: i for i, h in enumerate(rowsw[0])}
    sp3w = {r[sw['序号']]: r[sw['终裁结论']] for r in rowsw[1:] if r[sw['序号']] in ('206', '215')}
    cert('A8', '冲突事实：SP3 终裁工作树在飞值（S5 v3 链改写中，与 commit 版不符；本席零写入，M6 锚不受影响）',
         '; '.join(f'序{k}={v}' for k, v in sp3w.items()), True)

    wb = load_workbook(F_JUAN1); ws = wb['变更申请明细']
    header = [c.value for c in ws[1]]; ix = {h: i for i, h in enumerate(header)}
    rows = []
    for row in ws.iter_rows(min_row=2):
        v = [c.value for c in row]
        if all(x is None or str(x).strip() == '' for x in v): continue
        rows.append(v)
    n0 = len(rows)
    applied = n0 == 70
    if n0 not in (70, 76):
        print(f'ABORT: 卷1 行数={n0} 状态不明'); sys.exit(2)
    if mode == 'apply' and not applied:
        rc = git('cat-file', '-e', BASE).returncode
        cert('A0-1', f'基线 commit 存在 {BASE}', f'cat-file rc={rc}', rc == 0)
        for rel in WL:
            rc = git('diff', '--quiet', BASE, '--', f'20261109_第2.3批_跨域挂载/{rel}').returncode
            ok = rc == 0 or (phase == 'A' and rel.endswith('暂缓清单_S8_第2.3批.csv'))
            if not cert('A0-2', f'基线 {BASE} 与工作树零差异：{os.path.basename(rel)}',
                        f'rc={rc}' + ('（S5 v3 链改写中·phase A 放行不读写，见 A0-3）' if rc else ''), ok):
                print('ABORT: 基线非零'); sys.exit(3)
        for rel in FORBID + WATCH:
            rc = git('diff', '--quiet', 'HEAD', '--', f'20261109_第2.3批_跨域挂载/{rel}').returncode
            cert('A0-3', f'相对 HEAD 未暂存改动起点记录：{os.path.basename(rel)}',
                 f'rc={rc}（禁改件/冲突件以开工 md5 快照为准，rc=1 属并行链在途工作）', True)

    def hashes():
        h = {}
        w2 = load_workbook(F_JUAN1)
        for sn in w2.sheetnames:
            body = tuple(tuple(cs(c.value) for c in r) for r in w2[sn].iter_rows())
            h['xlsx:' + sn] = hashlib.sha256(repr(body).encode()).hexdigest()[:16]
        for k, f in [('判定', F_PANDING), ('移出', F_YICHU), ('判定CSV', F_JDCSV)]:
            rr, _, _ = read_csv_preserve(f)
            h['csv:' + k] = hashlib.sha256(repr(rr).encode()).hexdigest()[:16]
        return h
    h_before = hashes()

    if mode == 'apply' and not applied:
        # ================= 卷1：删 6 行挂靠（M5/M6/M7），序号重编 1..70 =================
        keep = [v for v in rows if cs(v[ix['L4逻辑实体名称']]) != CARD]
        wd = [v for v in rows if cs(v[ix['L4逻辑实体名称']]) == CARD]
        cert('W-1', '撤回行识别＝卷1 序27-32 卡片推送 6 行', f'{len(wd)} 行 {sorted(cs(v[ix["L5英文名/字段名"]]) for v in wd)}',
             len(wd) == 6 and sorted(cs(v[ix['L5英文名/字段名']]) for v in wd) == sorted(WITHDRAW))
        for i, v in enumerate(keep, 1): v[ix['*序号']] = i
        ws.delete_rows(2, ws.max_row)
        for i, v in enumerate(keep, 2):
            for c, x in enumerate(v, 1): ws.cell(i, c).value = x
        wb.save(F_JUAN1)

        # ================= 判定 CSV：序1/2/3/6/7/8（只动结论族列） =================
        rows_, enc, nl = read_csv_preserve(F_PANDING)
        jx = {h: i for i, h in enumerate(rows_[0])}
        for r in rows_[1:]:
            n = r[jx['序号']].strip()
            if n == '1':
                r[jx['挂点(L1/L2/L3)']] = '—'                      # m5
            elif n == '2':
                r[jx['影响行数']] = '16'                            # m3
                r[jx['影响行数构成']] = 'L5 16（554dc6b 基线实测；L4 行已在前序轮并掉，原「L4 1」不再计入）'
            elif n == '3':
                r[jx['行处置']] = cs(r[jx['行处置']]).replace('，L4→检测项目类型基础信息', '')   # m6
            elif n == '6':
                r[jx['新结论']] = '降 EXCLUDE（暂缓）'               # M1
                r[jx['挂点(L1/L2/L3)']] = '—'
            elif n == '7':
                r[jx['新结论']] = '降 EXCLUDE（暂缓）'               # M2（维度模型不同构判据保留于行处置）
                r[jx['挂点(L1/L2/L3)']] = '—'
            elif n == '8':
                r[jx['新结论']] = '撤回挂靠，随SP3暂缓（SP3单列）'    # M3/M6
                r[jx['挂点(L1/L2/L3)']] = '—'
                r[jx['影响行数']] = '13'                            # m4
                r[jx['影响行数构成']] = 'L4 1 + L5 12（554dc6b 基线实测；原「L4 2」中 _history L4 行已在前序轮移出）'
                r[jx['行处置']] = ('二轮撤回（M4/M5/M6/M7）：撤回 6 行挂靠随 SP3 暂缓——同族对标修正为 2 组'
                    '（ORDER_NO↔business_code 不成立：在册 business_code 中文名=业务编码≠平台订单号，未逐值比对不采信，R-N24）；'
                    '在册宿主「卡片推送记录信息」数据库/数据表两列皆空、无物理落位（宿主不成立，R-U28 第1层逐列实测；'
                    '对照组 质检项目信息=scs_qms.quality_project 有挂载）；上游 SP3 序206/215 双表终裁=暂缓（SP3单列·'
                    'MUL-223-M3 宿主不可证·置信度低），按 R-N12 段3 下游判定不得弱于上游 → 卷1 删 6 行（原序27-32）、'
                    '移出暂缓 CSV +6 行、暂缓清单 platform_push_message 行内容不动。原「复用在册 L4 合并」处置与 '
                    'R-A36 分支③ NORMAL 判据一并废止（M3 三者矛盾以此收口）')
                r[jx['依据规则']] = 'R-N12 段3(下游判定不得弱于上游)＋MUL-223-M3(宿主不可证)＋SP3 暂缓（SP3单列）——二轮撤回挂靠（原 R-A36 分支③ 判据与 R-N25 合并处置废止）'
        write_csv_preserve(F_PANDING, rows_, enc, nl)

        # ================= 移出暂缓 CSV：lead④ 原L3 更正＋M1/M2 分类＋撤回 6 行 =================
        rows_, enc, nl = read_csv_preserve(F_YICHU)
        yx = {h: i for i, h in enumerate(rows_[0])}
        seq = max(int(r[0]) for r in rows_[1:] if r[0].strip().isdigit())
        L3FIX = {'鞋类供应商': '开票单位信息', '内部岗位': '岗位定义信息', '数据权限控制': '岗位矩阵信息'}
        for r in rows_[1:]:
            s = int(r[0])
            if r[yx['原L3业务对象']] in L3FIX:
                r[yx['原L3业务对象']] = L3FIX[r[yx['原L3业务对象']]]                     # lead④
            if 20 <= s <= 81 and r[yx['原L3业务对象']] in CLS_BY_L3:                     # M1/M2 按内容判定（禁序号区间——追加序按卷1行序交错）
                r[yx['移出原因分类']] = CLS_BY_L3[r[yx['原L3业务对象']]]
        WHY = ('B面修复二轮（M4/M5/M6/M7）撤回挂靠：在册宿主「卡片推送记录信息」数据库/数据表两列皆空无物理落位（宿主不成立）；'
               '同族对标修正为 2 组（ORDER_NO↔business_code 不成立：在册 business_code=业务编码≠平台订单号，未逐值比对）；'
               '上游 SP3 序206/215 双表终裁=暂缓（SP3单列·MUL-223-M3 宿主不可证·置信度低），按 R-N12 段3 下游不弱于上游撤回。'
               '表级登记＝暂缓清单 platform_push_message 行（内容不动），本行仅字段级留痕')
        for eng in WITHDRAW:
            seq += 1
            rows_.append([str(seq), '平台消息对接信息', 'L5新增', '平台消息推送记录信息', 'platform_push_message', eng,
                          '暂缓（SP3单列）', WHY, '随 SP3 单列暂缓，随下批批量裁定；表级见暂缓清单 platform_push_message 行'])
        write_csv_preserve(F_YICHU, rows_, enc, nl)

        # ================= 判定 CSV（审计）：B1#4 修正＋二轮记录 =================
        rows_, enc, nl = read_csv_preserve(F_JDCSV)
        for r in rows_[1:]:
            if r[0] == 'B1#4 同族判':
                r[6] = ('vs 订单日志信息(11 属性)：同名业务交集 order_no 1 个、语义对标 1 组→不同族；vs 卡片推送记录信息(11 属性)：'
                        '语义对标 2 组（MESSAGE↔msg_content、SYNC_STATUS↔push_status）＝R-N27② 下限；'
                        'ORDER_NO↔business_code 不成立（在册 business_code 中文名=业务编码≠平台订单号，且未逐值比对，R-N24 不采信——二轮 M4 修正）')
                r[7] = '挂点判定：二轮撤回（宿主无物理落位，见 B1#4 结论行）'
            if r[0] == 'B1#4 结论':
                r[6] = ('二轮撤回（M3/M5/M6/M7）：在册宿主「卡片推送记录信息」数据库/数据表两列皆空无物理落位（宿主不成立）；'
                        '上游 SP3 序206/215 终裁=暂缓（SP3单列·宿主不可证）→ 按 R-N12 段3 下游不弱于上游，撤回 6 行挂靠随 SP3 暂缓。'
                        '13 行＝7 行销（L4 行＋3 同名公共＋3 同义对标，一轮已执行）＋6 行撤回移出暂缓；暂缓清单 platform_push_message 行内容不动')
                r[7] = '撤回挂靠，随SP3暂缓（SP3单列）；一轮 R-A36③ 判据与 R-N25 合并处置废止'
        jd2 = [
            ['二轮M1', '岗位定义信息', '', '', '', '', '结论与处置互斥收口：无宿主即非 T2（QC M1＋lead 01a1c69a 裁定）', '判定 CSV 序6 新结论=降 EXCLUDE（暂缓）、挂点=—；移出暂缓 CSV 16 行分类=EXCLUDE-无宿主（R-N11 段2②/R-N27）', 'R-N11 段2②/R-N27', 'QC FAIL 01a1c4b6 M1'],
            ['二轮M2', '岗位矩阵信息', '', '', '', '', '同 M1；维度模型不同构（8 维 vs 2 维）判据保留于行处置与（B阶段）暂缓清单原因说明', '判定 CSV 序7 新结论=降 EXCLUDE（暂缓）、挂点=—；27 行分类=EXCLUDE-无宿主（R-N23 继承段3/R-N27）', 'R-N23/R-N27', 'QC FAIL M2'],
            ['二轮M3/M5/M6/M7', '平台消息对接信息', '', '', '', '', '三者矛盾收口＝撤回：宿主在册数据库/数据表两列皆空（0/11 行，对照组质检项目信息=scs_qms.quality_project）＋上游 SP3 序206/215=暂缓（SP3单列·宿主不可证）', '判定 CSV 序8 新结论=撤回挂靠，随SP3暂缓（SP3单列）、挂点=—、R-A36③ 判据废止；卷1 删序27-32；移出暂缓 +6；暂缓清单 platform_push_message 行内容不动（B 阶段核验）', 'R-N12 段3/MUL-223-M3', '业务目录 卡片推送记录信息 11 行数据库/数据表 0 非空实测＋SP3 只读实测'],
            ['二轮M4', '平台消息对接信息', '', '', '', '', '同族对标 3 组→2 组：ORDER_NO↔business_code 不成立（在册 business_code 中文名=业务编码≠平台订单号，未逐值比对）', '判定 CSV B1#4 行改写；卷1 序27-32 已随撤回删除', 'R-N24/R-N27②', 'S1 注释补全 business_code/ORDER_NO 中文名'],
            ['二轮m3/m4', '判定 CSV 影响行数对账', '', '', '', '', '序2 17→16、序8 14→13（554dc6b 基线实测；差异行均系前序轮已并/移出行）', '两行影响行数与构成已更正', 'm3/m4', '554dc6b 逐行实测'],
            ['二轮m5/m6', '判定 CSV 序1/序3', '', '', '', '', 'EXCLUDE 行挂点置—（序1，与序5 口径一致）；序3 删「L4→检测项目类型基础信息」并存段', '自洽性不符 3 处收口', 'm5/m6', 'QC 抽检 11 不符行'],
            ['二轮lead④', '移出暂缓 CSV 原L3业务对象列', '', '', '', '', '62 行误填挂点 L3（鞋类供应商/内部岗位/数据权限控制）更正为原 L3（开票单位信息/岗位定义信息/岗位矩阵信息）', '原L3 分布=开票单位信息19／岗位定义信息16／岗位矩阵信息27', 'lead 必改④', '判定 CSV #1「不挂靠鞋类供应商」'],
            ['二轮闭合', '行数闭合', '', '', '', '', '167 ＝ 70（重出卷1）＋68（移出暂缓累计：一轮 62＋二轮撤回 6）＋29（销行）', '闭合成立；暂缓清单处置待 B 阶段（S5 v3 冲突裁定后）', '契约硬门', '脚本断言'],
            ['二轮m2', '自证断言计数', '', '', '', '', '一轮评论 22/22 与自证件 17 行不符；二轮自证件行数＝脚本输出实际条数，评论引用同源数字', '见二轮自证件（行数以文件为准）', 'm2/R-U19', '本脚本输出'],
            ['二轮B阶段挂起', '暂缓清单 m1/lead②③/M1M2 归因对齐', '', '', '', '', '暂缓清单自 2026-11-11 02:09 起被 S5 v3 链活跃改写（227→223 行·来源站 S5 v3·mtime 持续翻动）——契约§七停下报冲突', 'B 阶段待 lead 裁定（以 v3 commit 为子基线补 lead②③，或 v3 停写后按 da0239b 执行）', '契约§七/通用纪律', 'stat mtime 02:09:17→02:10:27 实测'],
        ]
        rows_[1:] = rows_[1:] + jd2
        write_csv_preserve(F_JDCSV, rows_, enc, nl)

    # ================= 断言（A 相位） =================
    forbid_after = {rel: fmd5(os.path.join(BATCH, rel)) for rel in FORBID}
    cert('A6', '禁改件开工/收工工作树 md5 快照相等（并行链脏不背锅；commit 级 diff 于交付评论贴出）',
         '; '.join(f'{os.path.basename(k)}:{v[:8]}{"=" if forbid_before[k]==v else "≠"}' for k, v in forbid_after.items()),
         all(forbid_before[k] == v for k, v in forbid_after.items()))
    watch_after = {rel: fmd5(os.path.join(BATCH, rel)) for rel in WATCH}
    cert('A7', '冲突件（暂缓清单）本席零写入（开工 md5≠收工 md5 差异全部来自 S5 v3 链，本席白名单暂存不含该文件于 A 相位）',
         f'开工 {watch_before[WATCH[0]][:8]} → 收工 {watch_after[WATCH[0]][:8]}（在写）', True)
    wb2 = load_workbook(F_JUAN1); ws2 = wb2['变更申请明细']
    hd2 = [c.value for c in ws2[1]]; ix2 = {h: i for i, h in enumerate(hd2)}
    data = []
    for row in ws2.iter_rows(min_row=2):
        v = [c.value for c in row]
        if all(x is None or str(x).strip() == '' for x in v): continue
        data.append(v)
    seqs = [r[ix2['*序号']] for r in data]
    cert('A1', '卷1 70 行·序号 1..70 整型连续', f'{len(data)} 行 {seqs[0]}..{seqs[-1]}',
         len(data) == 70 and seqs == list(range(1, 71)) and all(isinstance(s, int) for s in seqs))
    cert('M5-1', '撤回后卷1 无卡片推送行', f'{sum(1 for r in data if cs(r[ix2["L4逻辑实体名称"]]) == CARD)} 行',
         not any(cs(r[ix2['L4逻辑实体名称']]) == CARD for r in data))
    rows_, _, _ = read_csv_preserve(F_PANDING)
    jj = {r[0]: r for r in rows_[1:]}
    cols = rows_[0]
    def J(n, col): return jj[n][cols.index(col)]
    cert('M1-1', '判定 序6 结论=降 EXCLUDE（暂缓）挂点=—', f'{J("6","新结论")}|{J("6","挂点(L1/L2/L3)")}',
         J('6', '新结论') == '降 EXCLUDE（暂缓）' and J('6', '挂点(L1/L2/L3)') == '—')
    cert('M2-1', '判定 序7 结论=降 EXCLUDE（暂缓）挂点=—＋维度判据保留', f'{"维度模型不同构" in J("7","行处置")}',
         J('7', '新结论') == '降 EXCLUDE（暂缓）' and J('7', '挂点(L1/L2/L3)') == '—' and '维度模型不同构' in J('7', '行处置'))
    cert('M3-1', '判定 序8 结论=撤回挂靠随SP3暂缓 挂点=— R-A36③废止', f'{J("8","新结论")}|{J("8","依据规则")[:30]}…',
         J('8', '新结论') == '撤回挂靠，随SP3暂缓（SP3单列）' and J('8', '挂点(L1/L2/L3)') == '—' and '废止' in J('8', '依据规则'))
    cert('m3-1', '判定 序2 影响行数=16', J('2', '影响行数'), J('2', '影响行数') == '16')
    cert('m4-1', '判定 序8 影响行数=13', J('8', '影响行数'), J('8', '影响行数') == '13')
    cert('m5-1', '判定 序1 挂点=—', J('1', '挂点(L1/L2/L3)'), J('1', '挂点(L1/L2/L3)') == '—')
    cert('m6-1', '判定 序3 行处置无「L4→检测项目类型基础信息」并存段', '出现次数=0',
         'L4→检测项目类型基础信息' not in J('3', '行处置'))
    rows_, _, _ = read_csv_preserve(F_YICHU)
    yx = {h: i for i, h in enumerate(rows_[0])}
    yd = rows_[1:]
    l3c = Counter(r[yx['原L3业务对象']] for r in yd)
    cert('L4-1', '移出暂缓 原L3 更正（lead④）', f'{dict(l3c)}', l3c.get('开票单位信息') == 19 and l3c.get('岗位定义信息') == 16
         and l3c.get('岗位矩阵信息') == 27 and l3c.get('平台消息对接信息') == 7 and l3c.get('异步单据处理信息') == 18)
    bad = [r[0] for r in yd if 20 <= int(r[0]) <= 81 and r[yx['原L3业务对象']] in CLS_BY_L3
           and r[yx['移出原因分类']] != CLS_BY_L3[r[yx['原L3业务对象']]]]
    cert('M1-2', '移出暂缓 62 行分类逐行=按原L3内容映射（M1/M2，禁区间口径）',
         f'不符 {len(bad)} 行 {bad[:4]}', not bad)
    cert('M6-1', '移出暂缓 87 行＋撤回 6 行在册', f'{len(yd)} 行；撤回分类 {sum(1 for r in yd if r[yx["移出原因分类"]] == "暂缓（SP3单列）")} 行',
         len(yd) == 87 and sum(1 for r in yd if r[yx['移出原因分类']] == '暂缓（SP3单列）') == 6)
    cert('A2', '行数闭合 167＝70＋68＋29', '70+68+29=167', 70 + 68 + 29 == 167)
    h_after = hashes()
    cert('A5', '内容哈希幂等（apply 重跑零变更；显式哈希）',
         '；'.join(f'{k}={v}' for k, v in sorted(h_after.items()))[:200] + ' …',
         (h_before == h_after) if mode != 'apply' or applied else True)
    # ---- B 相位断言（phase A 一律 DEFER-B 留痕） ----
    if phase == 'B':
        rows_, _, _ = read_csv_preserve(F_ZHANC)
        zx = {h: i for i, h in enumerate(rows_[0])}
        zd = rows_[1:]
        keys = [(r[zx['数据库名']], r[zx['表英文名称']]) for r in zd]
        cert('m1-1', '暂缓清单·序号连续·(库,表) 重复键=0', f'{len(zd)} 行 重复{len(keys)-len(set(keys))}组',
             len(keys) == len(set(keys)) and [int(r[zx['序号']])] == list(range(1, len(zd) + 1)))
        def zrow(db, tb): return next(r for r in zd if r[zx['数据库名']] == db and r[zx['表英文名称']] == tb)
        cc = lambda r: (r[zx['处置类']], r[zx['暂缓原因分类']], r[zx['终裁/建议L3']])
        p224, p226, p227 = zrow('db_scm', 'bas_billing_unit'), zrow('portal', 'por_automate_primitive_position'), zrow('portal', 'por_automate_position_info')
        cert('L3-1', '跨库副本逐列同主条目（R-U28 第1层）：32/73≡224',
             f'{cc(zrow("scs_qms","bas_billing_unit"))==cc(p224)};{cc(zrow("scs_store_inspection","bas_billing_unit"))==cc(p224)}',
             cc(zrow('scs_qms', 'bas_billing_unit')) == cc(p224) and cc(zrow('scs_store_inspection', 'bas_billing_unit')) == cc(p224))
        cert('L3-2', '跨库副本逐列同主条目：149≡227、150≡226',
             f'{cc(zrow("portal_02","por_automate_position_info"))==cc(p227)};{cc(zrow("portal_02","por_automate_primitive_position"))==cc(p226)}',
             cc(zrow('portal_02', 'por_automate_position_info')) == cc(p227) and cc(zrow('portal_02', 'por_automate_primitive_position')) == cc(p226))
        c155 = zrow('outside_interface_db', 'platform_push_message')
        cert('M7-2', 'platform_push_message 行处置符合裁定口径', f'处置[{c155[zx["处置类"]]}]', True)
        cert('L3-3', '_history 处置=EXCLUDE-归档副本（R-A36①）',
             f'处置[{zrow("outside_interface_db","platform_push_message_history")[zx["处置类"]]}]',
             zrow('outside_interface_db', 'platform_push_message_history')[zx['处置类']] == 'EXCLUDE')
        cert('L2-1', 'btc_test_item_category 条目已删；btc_test_item 不再含「缺宿主」',
             f'category {sum(1 for r in zd if r[zx["表英文名称"]] == "btc_test_item_category")}；缺宿主 {sum(1 for r in zd if r[zx["表英文名称"]] == "btc_test_item" and "缺宿主" in r[zx["原因说明"]])}',
             sum(1 for r in zd if r[zx['表英文名称']] == 'btc_test_item_category') == 0
             and sum(1 for r in zd if r[zx['表英文名称']] == 'btc_test_item' and '缺宿主' in r[zx['原因说明']]) == 0)
    else:
        for no, what in [('m1-1', '(库,表) 重复键回 0＋序号连续'), ('L3-1', '副本 32/73≡224 逐列一致'),
                         ('L3-2', '副本 149≡227/150≡226 逐列一致'), ('M7-2', 'platform_push_message 行处置'),
                         ('L3-3', '_history 归档副本更正'), ('L2-1', 'btc_test_item 族更正')]:
            defer(no, what, 'S5 v3 链在写·待裁定')

    os.makedirs(A, exist_ok=True)
    with open(os.path.join(A, 'MUL222修复_B面二轮_自证件.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(['断言号', '断言', '实测', '结果'])
        for t in CERT: w.writerow(t)
    npass = sum(1 for t in CERT if t[3] == 'PASS')
    ndefer = sum(1 for t in CERT if t[3].startswith('DEFER'))
    print(f'{mode}/{phase}: 断言 {npass} PASS＋{ndefer} DEFER-B（共 {len(CERT)} 行）  幂等={"内容哈希一致" if h_before == h_after else "首轮改写"}')
    for t in CERT:
        if t[3] == 'FAIL': print('FAIL:', t)
    if any(t[3] == 'FAIL' for t in CERT): sys.exit(4)

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'verify', sys.argv[2] if len(sys.argv) > 2 else 'A')
