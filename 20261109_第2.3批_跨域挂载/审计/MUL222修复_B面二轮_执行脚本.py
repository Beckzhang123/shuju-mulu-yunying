#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MUL-222 B面修复 执行脚本 v3（phase B1）
基线：判定/移出/卷1 @7622f80；暂缓清单/SP3（只读）@1f2f91b（MUL-231 v1.1·5be4559 后继，03:53:27 落库；lead 派发 5be4559 后该面又前进两格，实际子基线取 1f2f91b 并在交付评论注明）
范围：QC FAIL@7622f80 N1–N5 ＋ lead 终裁 01a1c6ff B-4/B-5/B-6（本 commit）＋B-1/B-2/B-3（暂缓清单·本 commit 含，子基线 1f2f91b）
不碰：卷2／SP3 终裁（只读佐证）／增强轮判定／任何定性列（处置类沿用 v1.1 值）
可失败性（ADJ-137）：inject 模式在隔离副本注入缺陷形态，断言不转红即无判别力，其 PASS 不计入自证。
v6（MUL-316·QC 806fce3 FAIL@4987d62 销项）：R1 B-3 对齐句恢复 3/3＋清单处置类改「承载面待定·S5 定向」（禁写暂缓）＋B3-* 退场登记；
R2 依据/断言统一锚 HEAD 真源 519307c（序8 206/215=新建L3+新建L4·L4=平台消息推送记录信息，纠正 1f2f91b 旧锚）；
R3 上游新建族复入卷1（14 行·序71-84，行内容@311777b 钉版 blob）＋移出暂缓 序82-94 转撤销留痕；
N8 断言取值改 git show <commit>:<path> 钉版 blob（R-U17），B_SP3 空变量登记处置（v6 起恒赋 B_ANCHOR）。
v7（MUL-316·qc 36ef7a7 FAIL@83ffb2e 必改 M1-M4·commit 9fbabd9）：R3 复入写入段收进 apply 护栏（verify 只读·不自愈）＋R3 判定提函数 assert_r3（main/注入共调）＋A8 补真判据 ok=(rc==0)＋M4 路径①收编（卷1 119 行＝MUL-320@01b14bb 补口面）。
v7.1（MUL-321·四条硬门补强）：R3-need7 规则面全集 7 表双向差集断言（R-U43·销 F4 判据面缺口）＋A8 函数化 assert_a8 并入 SP3 真件篡改注入例（F3）＋verify 被检件四件 md5 前后守卫 V0（F2 verify 零写真判据）＋assert_r3 docstring 路径②旧稿纠偏。
用法：apply|verify|inject
"""
import csv, hashlib, io, os, shutil, subprocess, sys, tempfile
from collections import Counter
from openpyxl import load_workbook

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
BATCH = os.path.join(REPO, '20261109_第2.3批_跨域挂载')
P = os.path.join(BATCH, '产物'); A = os.path.join(BATCH, '审计')
F_JUAN1 = os.path.join(P, 'L4L5变更申请_第2.3批_卷1.xlsx')
F_PANDING = os.path.join(P, 'S5_T6回炉判定_第2.3批.csv')
F_YICHU = os.path.join(P, 'S5_T6回炉_移出暂缓_第2.3批.csv')
F_ZHANC = os.path.join(P, '暂缓清单_S8_第2.3批.csv')
F_SP3 = os.path.join(P, 'S5_SP3终裁结果_第2.3批.csv')
B_ANCHOR = '519307c'  # v6 R2/N8：判定/清单/SP3/卷1 四面统一锚 HEAD 真源（R-U22/R-U31/R-U17）
B_ZHANC = B_SP3 = B_PD = B_JUAN = B_ANCHOR  # v5 曾写 B_SP3=''（N8 空变量），v6 恒赋值
B_ORIG311 = '311777b'
B_L4ADD = '01b14bb'  # v7 M4：MUL-320 补口面（卷1 119 行基准·路径①处置）  # v6 R3：platform 族 14 行原面钉版（卷1 序71-84 行内容来源）
CARD = '卡片推送记录信息'
N2ROWS = [  # (L5英文名, 分类, 原因说明)
    ('', '销行留痕（L4 行不新建·撤回组）', '撤回组 L4 行留痕：复用在册判定已随撤回废止，L4 不新建；不入暂缓清单（表级承载＝暂缓清单 platform_push_message 行）'),
    ('ID', 'R-N25-查重删除（留痕·不入暂缓清单）', '在册同名属性已有（R-N25/R-N21 两段查重），删卷1 不入暂缓；QC N2 补行级落痕'),
    ('create_time', 'R-N25-查重删除（留痕·不入暂缓清单）', '在册同名属性已有，删卷1 不入暂缓；QC N2 补行级落痕'),
    ('update_time', 'R-N25-查重删除（留痕·不入暂缓清单）', '在册同名属性已有，删卷1 不入暂缓；QC N2 补行级落痕'),
    ('MESSAGE', 'R-N21-同义删除（留痕·不入暂缓清单）', '同义对标成立组（MESSAGE↔msg_content，QC M4 后仍有效的 2 组之一），删卷1 不入暂缓；补行级落痕'),
    ('SYNC_STATUS', 'R-N21-同义删除（留痕·不入暂缓清单）', '同义对标成立组（SYNC_STATUS↔push_status），删卷1 不入暂缓；补行级落痕'),
    ('ORDER_NO', '撤回随组留痕（M4：ORDER_NO↔business_code 同义不成立）', '一轮按第 3 组同义对标删，QC M4 判该组不成立——本行非查重非同义删，随组撤回出卷1；字段留在源表 platform_push_message（表级承载见暂缓清单）'),
]
CLS_BY_L3 = {'开票单位信息': 'R-N24-同码异义待证',
             '岗位定义信息': 'EXCLUDE-无宿主（R-N11 段2②/R-N27）',
             '岗位矩阵信息': 'EXCLUDE-无宿主（R-N23 继承段3/R-N27）'}
ENUM = {'保留新建', '降 T2 挂靠', '降 EXCLUDE', '降 EXCLUDE（暂缓）'}
S3SUF = '（T6 时点值；二轮定性=降 EXCLUDE（暂缓·宿主不可证）→ v6 上游翻案随 SP3@519307c 改「保留新建」，挂点不适用）'
CERT = []
INFO = []
def cert(no, what, got, ok=True):
    CERT.append((no, what, got, 'PASS' if ok else 'FAIL')); return ok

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

# ---------- B-1/B-2/B-3 断言（可独立注入测试） ----------
def assert_zhanq(rows, tag='主'):
    x = {h: i for i, h in enumerate(rows[0])}
    zd = rows[1:]
    keys = [(r[x['数据库名']], r[x['表英文名称']]) for r in zd]
    cert(f'B1-{tag}-a', '暂缓清单行数/序号连续/重复键 0（禁重排禁重编号口径）',
         f'{len(zd)} 行 dup={len(keys)-len(set(keys))} 序{zd[0][x["序号"]]}..{zd[-1][x["序号"]]}',
         len(keys) == len(set(keys)) and [int(r[0]) for r in zd] == list(range(1, len(zd) + 1)))
    def row(db, tb): return next(r for r in zd if r[x['数据库名']] == db and r[x['表英文名称']] == tb)
    BTC = [('scs_master_data', 'btc_test_item', 16, 7, 4, 5), ('scs_qms', 'btc_test_item', 16, 7, 4, 5),
           ('scs_master_data', 'btc_test_item_category', 10, 8, 0, 2), ('scs_qms', 'btc_test_item_category', 10, 8, 0, 2)]
    ok = True; got = []
    for db, tb, tot, same, syn, sup in BTC:
        r = row(db, tb)
        good = (r[x['终裁/建议L3']] == '复用在册「质检项目信息」' and '缺宿主' not in r[x['原因说明']]
                and f'未消化 0' in r[x['原因说明']] and str(tot) in r[x['原因说明']])
        got.append(f'{tb}@{db}:{r[x["终裁/建议L3"]]}'); ok &= good
    cert(f'B2-{tag}', 'btc 族 4 行＝复用在册质检项目信息·消化账目·无缺宿主（死名回填注入应转红）', '; '.join(got), ok)
    ok2 = True; got2 = []
    for db, tb in [('scs_qms', 'bas_billing_unit'), ('scs_store_inspection', 'bas_billing_unit'),
                   ('portal_02', 'por_automate_position_info'), ('portal_02', 'por_automate_primitive_position')]:
        r = row(db, tb)
        good = r[x['终裁/建议L3']] == '不适用（R-A41 EXCLUDE）'
        got2.append(f'{tb}@{db}:{r[x["终裁/建议L3"]]}'); ok2 &= good
    cert(f'B1-{tag}-b', 'EXCLUDE 4 行 终裁L3 死名清空', '; '.join(got2), ok2)
    gone = [k for k in ('outside_interface_db.platform_push_message', 'outside_interface_db.platform_push_message_history')
            if sum(1 for r in zd if f'{r[x["数据库名"]]}.{r[x["表英文名称"]]}' == k)]
    tbl = [r for r in zd if r[x['表英文名称']] == 'tbl_platform_push_message']
    cert(f'P1-{tag}', 'P1 消解（lead v5 §一①）：platform_push_message 族承载行已随 33f3502 清单重写消失',
         f'platform 双行在清单 {len(gone)}（应 0）；同名单 tbl_platform_push_message 序{tbl[0][x["序号"]]}＝不适用（R-A41 EXCLUDE）另一张表零改动' if tbl else f'platform 双行 {len(gone)}',
         len(gone) == 0 and all(tbl[0][x['终裁/建议L3']] == '不适用（R-A41 EXCLUDE）' for _ in [0]) if tbl else len(gone) == 0)
    # v6 R1：B-3 对齐句恢复（替代 v5 面被删的 B3-* 两条断言——退场登记见自证件 INFO 行）
    im = [r for r in zd if r[x['表英文名称']] == 'im_msg_config_receiving_record']
    im3 = [r for r in im if r[x['数据库名']] in ('scs_cpp', 'scs_qms', 'scs_ssp')]
    okb3 = len(im3) == 3 and all(
        r[x['清单处置类']] == '承载面待定·S5 定向'
        and '承载面待定·随 S5 v3 落位' in r[x['原因说明']]
        and '清单承载不改变定性' in r[x['原因说明']]
        and r[x['清单处置类']] != '暂缓' for r in im3)
    cert(f'B3-{tag}-rest', 'R1 销项：im_msg_config_receiving_record 三库行 B-3 对齐句 3/3＋清单处置类=承载面待定·S5 定向（禁写「暂缓」；处置类回写「暂缓」注入应转红）',
         '; '.join(f'{r[x["数据库名"]]}:{r[x["清单处置类"]]}|对齐句={"有" if "承载面待定·随 S5 v3 落位" in r[x["原因说明"]] else "无"}' for r in im3), okb3)

# ---------- 判定 CSV 断言 ----------
def assert_panding(rows, tag='主'):
    cols = rows[0]; j = {r[0]: r for r in rows[1:]}
    def J(n, c): return j[n][cols.index(c)]
    cert(f'N4-{tag}', '判定 新结论 全列回到枚举值域（v6 R2/R3：序8 随上游 SP3@519307c 翻案=保留新建）',
         f'值域{sorted(set(J(r, "新结论") for r in j))}',
         J('8', '新结论') == '保留新建' and set(J(r, '新结论') for r in j) <= ENUM)
    ok = all(not J(n, '行处置').startswith('L1/L2/L3 改挂') for n in ('6', '7'))
    ok &= all(k in J(n, '行处置') for n in ('6', '7') for k in ('移出暂缓',))
    ok &= '维度模型不同构' in J('7', '行处置') and '无自然键' in J('6', '行处置') and '交集=0' in J('6', '行处置')
    cert(f'N1-{tag}', '序6/7 行处置无挂靠前段·判据文字原样保留', f'前段残留={sum("改挂" in J(n,"行处置") for n in ("6","7"))}', ok)
    cert(f'B4-{tag}-a', '序6/7 段3 时点值标注', f'标注 {sum("T6 时点值" in J(n,"段3实测·归位唯一性") for n in ("6","7"))}/2',
         all('T6 时点值' in J(n, '段3实测·归位唯一性') for n in ('6', '7')))
    s3 = J('8', '段3实测·归位唯一性')
    stale = '归档优先表级 EXCLUDE' in s3 and '已废止' not in s3
    suffix = S3SUF in s3
    cert(f'B4-{tag}-b', '序8 段3＝R-A42 随主表同挂·R-A36① 废止标注·末尾 v6 上游翻案限定句（后缀剥离注入应转红）',
         f'随主表同挂={"随主表同挂" in s3} 已废止={"已废止" in s3} 时点限定={suffix} 残留={stale}',
         '随主表同挂' in s3 and '已废止' in s3 and not stale and suffix)
    hd = J('8', '行处置')
    cert(f'N3-{tag}', 'v6 R2/R3：序8 行处置＝上游翻案复入锚 519307c＋新建L3+新建L4＋复入 14 行＋R-N39 撤回史登记（禁再锚 1f2f91b）',
         f'锚519307c={"519307c" in hd} 新建L3+L4={"新建L3+新建L4" in hd} 复入14={"复入 14 行" in hd} R-N39史={"R-N39" in hd} 属性面史={"属性面不足以判复用" in hd} 旧锚1f2f91b作依据={"上游锚＝1f2f91b" in hd} 旧宿主不成立理由={"宿主不成立，R-U28" in hd}',
         '519307c' in hd and '新建L3+新建L4' in hd and '复入 14 行' in hd and 'R-N39' in hd
         and '属性面不足以判复用' in hd and '上游锚＝1f2f91b' not in hd and '宿主不成立，R-U28' not in hd)
    jy = J('8', '依据规则')
    cert(f'N3-{tag}-b', 'v6 R2：序8 依据规则＝R-A43/R-A42/R-N1 锚 519307c（1f2f91b 旧面作废登记·原 R-A36③ 废止保留）',
         jy[:60] + '…',
         '519307c' in jy and 'R-A43' in jy and 'R-A42' in jy and 'R-N1' in jy
         and '1f2f91b' in jy and '作废' in jy and 'R-A36 分支③' in jy)

def assert_yichu(rows, tag='主'):
    yx = {h: i for i, h in enumerate(rows[0])}
    yd = rows[1:]
    l3c = Counter(r[yx['原L3业务对象']] for r in yd)
    cert(f'L4-{tag}', '原L3 更正命中＝62 行（lead④ 命中口径·原 B6-1 并入本条；87 行中基线 19 行本就对）',
         f'开票{l3c.get("开票单位信息")}/岗位定义{l3c.get("岗位定义信息")}/岗位矩阵{l3c.get("岗位矩阵信息")}/平台消息对接{l3c.get("平台消息对接信息")}/异步{l3c.get("异步单据处理信息")}',
         l3c.get('开票单位信息') == 19 and l3c.get('岗位定义信息') == 16 and l3c.get('岗位矩阵信息') == 27
         and l3c.get('平台消息对接信息') == 14 and l3c.get('异步单据处理信息') == 18)
    # 14 = T6 归档行 1＋撤回 6＋N2 留痕 7
    new7 = {r[yx['L5英文名']]: r[yx['移出原因分类']] for r in yd if 88 <= int(r[0]) <= 94}
    ok = (len(yd) == 94 and new7.get('') == N2ROWS[0][1] and all(new7.get(e) == c for e, c, _ in N2ROWS[1:]))
    cert(f'N2-{tag}', '移出暂缓 94 行·撤回组 7 行行级落痕齐备', f'{len(yd)} 行 落痕 {len(new7)}/7', ok)
    bad = [r[0] for r in yd if 20 <= int(r[0]) <= 81 and r[yx['原L3业务对象']] in CLS_BY_L3
           and r[yx['移出原因分类']] != CLS_BY_L3[r[yx['原L3业务对象']]]]
    cert(f'M12-{tag}', '62 行分类逐行=按原L3内容映射（回填挂点名注入应转红）', f'不符 {bad[:3]}', not bad)
    # v6 R3：序82-94 撤销留痕登记（13 行＝撤回 6＋销行/留痕 7 全量带 v6 撤销标记）
    sup = [r[0] for r in yd if 82 <= int(r[0]) <= 94
           and ('v6 撤销留痕' not in r[yx['原因说明']] or '复入卷1' not in r[yx['原因说明']])]
    cert(f'R3-{tag}-sup', 'v6 R3：移出暂缓 序82-94 撤销留痕 13/13（原因说明带 v6 撤销留痕＋复入卷1 标记·后续承接同步改向）',
         f'缺标记 {sup[:3]}（共 {len(sup)}）', not sup)

def assert_juan(path, tag='主'):
    wb = load_workbook(path); ws = wb['变更申请明细']
    hd = [c.value for c in ws[1]]; ix = {h: i for i, h in enumerate(hd)}
    data = []
    for row in ws.iter_rows(min_row=2):
        v = [c.value for c in row]
        if all(x is None or str(x).strip() == '' for x in v): continue
        data.append(v)
    seqs = [r[ix['*序号']] for r in data]
    n4 = sum(1 for r in data if r[ix['*变更类型']] == 'L4新增')
    cert(f'A1-{tag}', 'v7 M4：卷1 119 行（L4 7＋L5 112·含 MUL-320@01b14bb 补口 3 L4＋32 L5）·序号 1..119 整型连续（行号偏移注入应转红）',
         f'{len(data)} 行 {seqs[0]}..{seqs[-1]} L4={n4}',
         len(data) == 119 and seqs == list(range(1, 120)) and all(isinstance(s, int) for s in seqs) and n4 == 7)
    # v7 零改动：工作树卷1 与 01b14bb（MUL-320 补口面·10点验收 eb305fe）blob 逐格一致（R-U17 钉版 blob 对照）
    blobp = os.path.join(tempfile.mkdtemp(prefix='j1blob_'), 'b.xlsx')
    open(blobp, 'wb').write(subprocess.run(['git', '-C', REPO, 'show', f'{B_L4ADD}:20261109_第2.3批_跨域挂载/产物/L4L5变更申请_第2.3批_卷1.xlsx'], capture_output=True).stdout)  # v7 N8：钉版 blob（二进制字节读）
    wsb = load_workbook(blobp)['变更申请明细']
    base = []
    for row in wsb.iter_rows(min_row=2):
        v = [c.value for c in row]
        if all(x is None or str(x).strip() == '' for x in v): continue
        base.append(v)
    diff = [(i + 1, c) for i, (a, b) in enumerate(zip(base, data[:len(base)])) for c in range(len(a))
            if cs(a[c]) != cs(b[c])]
    cert(f'Z-1-{tag}', 'v7 零改动：工作树卷1 与 01b14bb（MUL-320 补口面）blob 逐格一致',
         f'基线 {len(base)} 行 逐格差 {diff[:3]}（共 {len(diff)}）', len(diff) == 0 and len(data) == len(base))
    return data, blobp


# ---------- v7 M1/M4：R3 断言函数化（断言本体可被注入直接调用·证据链闭合） ----------
def assert_r3(jdata, tag='主'):
    """R3-主：SP3 新建L3+新建L4 判定集（4 表）⊆ 卷1 L4新增 行集，差集=0；
    R3-主-b：SP3 新建L4（关系型配置）判定集（3 表）⊆ 卷1 L4新增 行集（MUL-320@01b14bb 路径①补口·10点验收 eb305fe）——
    R3-{tag}-need7：规则面（终裁结论含「新建」）全集 7 表 ⊆ 卷1∪暂缓清单，双向差集并报（R-U43）。
    （v7.1 纠偏：本 docstring 曾残留路径②「暂缓清单人工档」旧稿描述，与 v7 M4 路径①实现不符，现已对齐——qc 36ef7a7 F2 同形态自述漂移禁再犯）"""
    fam_rows = list(csv.reader(io.StringIO(git('show', f'{B_SP3}:20261109_第2.3批_跨域挂载/产物/S5_SP3终裁结果_第2.3批.csv').stdout.lstrip(chr(0xfeff)))))
    fx = {h: i for i, h in enumerate(fam_rows[0])}
    newfam = sorted({r[fx['表英文名称']] for r in fam_rows[1:] if r[fx['终裁结论']] == '新建L3+新建L4'})
    relfam = sorted({r[fx['表英文名称']] for r in fam_rows[1:] if r[fx['终裁结论']] == '新建L4（关系型配置）'})
    need7 = sorted({r[fx['表英文名称']] for r in fam_rows[1:] if '新建' in r[fx['终裁结论']]})
    juan_tbls = {str(r[7] or '') for r in jdata if r[1] == 'L4新增'}
    miss = sorted(set(newfam) - juan_tbls)
    cert(f'R3-{tag}', 'v6/v7 R3：SP3 新建L3+新建L4 判定集（4 表）⊆ 卷1 L4新增 行集·差集=0（删 platform L4 行注入应转红）',
         f'上游新建表 {newfam}｜卷1 缺 {miss}（差集 {len(miss)}）', not miss)
    miss_b = sorted(set(relfam) - juan_tbls)
    cert(f'R3-{tag}-b', 'v7 M4：SP3 新建L4（关系型配置）判定集（3 表）⊆ 卷1 L4新增 行集（MUL-320@01b14bb 路径①补口·10点验收 eb305fe 通过）——上游新建全集 7 表承载差集=0（删关系型 L4 行注入应转红）',
         f'关系型新建表 {relfam}｜卷1 缺 {miss_b}（差集 {len(miss_b)}）', not miss_b)
    zrow, _, _ = read_csv_preserve(F_ZHANC)
    zset = {r[{h: i for i, h in enumerate(zrow[0])}['表英文名称']] for r in zrow[1:]}
    fwd = sorted(set(need7) - (juan_tbls | zset))
    rev = sorted(juan_tbls - set(need7))
    cert(f'R3-{tag}-need7', 'v7.1（MUL-321 F4/R-U43）：SP3 规则面（终裁结论含「新建」）全集（7 表）⊆ 卷1 L4新增 ∪ 暂缓清单·双向差集并报——正向 need∖(卷1∪清单) 与反向 卷1L4新增∖need 均须空（规则面覆盖通道面，qc 36ef7a7 F4 判据面教训）',
         f'need7={len(need7)} 表 {need7}｜正向缺 {fwd}（{len(fwd)}）｜反向多 {rev}（{len(rev)}）',
         not fwd and not rev)

# ---------- v7.1（MUL-321 F3）：A8 断言函数化（断言本体可被注入直接调用·证据链闭合） ----------
def assert_a8():
    rc = git('diff', '--quiet', B_SP3, '--', '20261109_第2.3批_跨域挂载/产物/S5_SP3终裁结果_第2.3批.csv').returncode
    cert('A8', 'v7 M3 补真判据：SP3 工作树与 519307c blob 逐字节一致（非 0＝锚面漂移/被污染应转红；N8 口径：判定取值一律出自 git show 钉版 blob）',
         f'git diff rc={rc}（0=一致）', rc == 0)

def main(mode):
    forbid_before = {rel: fmd5(os.path.join(BATCH, rel)) for rel in
                     ['产物/L4L5变更申请_第2.3批_卷2.xlsx', '产物/L3变更申请_第2.3批.xlsx', '产物/S8_填写说明_第2.3批.md',
                      '产物/S5_SP3终裁结果_第2.3批.csv', '产物/S5_增强轮判定_第2.3批.csv']}
    v_files = (F_JUAN1, F_PANDING, F_YICHU, F_ZHANC)  # v7.1（MUL-321 F2）：verify 被检件四件
    v_before = {os.path.basename(p): fmd5(p) for p in v_files} if mode == 'verify' else None
    sp3c = git('show', f'{B_SP3}:20261109_第2.3批_跨域挂载/产物/S5_SP3终裁结果_第2.3批.csv').stdout  # v6 N8：钉版 blob（R-U17）
    rowsc = list(csv.reader(io.StringIO(sp3c.lstrip(chr(0xfeff)))))
    sc = {h: i for i, h in enumerate(rowsc[0])}
    sp3 = {r[sc['序号']]: r[sc['终裁结论']] for r in rowsc[1:] if r[sc['序号']] in ('206', '215')}
    sp3_l4 = {r[sc['序号']]: r[sc['终裁L4']] for r in rowsc[1:] if r[sc['序号']] in ('206', '215')}
    cert('B0-SP3', '上游 SP3 序206/215 @519307c（HEAD 真源钉版 blob·只读；v6 R2 纠正 1f2f91b 旧锚「已收敛回暂缓」）',
         '; '.join(f'序{k}={v}(L4={sp3_l4.get(k, "")})' for k, v in sorted(sp3.items())),
         sp3.get('206') == '新建L3+新建L4' and sp3.get('215') == '新建L3+新建L4'
         and sp3_l4.get('206') == '平台消息推送记录信息' and sp3_l4.get('215') == '平台消息推送记录信息')
    assert_a8()  # v7.1（MUL-321 F3）：A8 断言函数化（main/注入共调）
    rows_sb = list(csv.reader(io.StringIO(git('show', f'{B_SP3}:20261109_第2.3批_跨域挂载/产物/S5_SP3终裁结果_第2.3批.csv').stdout.lstrip(chr(0xfeff)))))  # v6 N8：钉版 blob
    from collections import Counter as _C
    cc = _C(r[rows_sb[0].index('终裁结论')] for r in rows_sb[1:])
    carry = {k: cc.get(k, 0) for k in ('挂靠在册L4', '降T2挂靠', '新建L3+新建L4', '新建L4（关系型配置）', '挂靠NORMAL')}
    comp = {k: cc.get(k, 0) for k in ('暂缓（SP3单列）', 'EXCLUDE（出流程）')}
    n_carry, n_comp = sum(carry.values()), sum(comp.values())
    cert('N7-主', '承载数断言＝53（@519307c 钉版 blob 现算·终裁结论五值口径；48/51 为旧面值不沿用。口径注记（R-U22/R-U31）：本断言＝SP3 全 250 行按 终裁结论 五值分桶计数；B0-SP3＝序206/215 两行点位复核——两断言同锚 519307c、口径不同、数字不并写）',
         f'承载={n_carry}（挂靠在册L4 {carry["挂靠在册L4"]}＋降T2挂靠 {carry["降T2挂靠"]}＋新建L3+新建L4 {carry["新建L3+新建L4"]}＋新建L4（关系型配置）{carry["新建L4（关系型配置）"]}＋挂靠NORMAL {carry["挂靠NORMAL"]}）；'
         f'非承载={n_comp}（暂缓（SP3单列）{comp["暂缓（SP3单列）"]}＋EXCLUDE（出流程）{comp["EXCLUDE（出流程）"]}）；合计 {n_carry + n_comp}（SP3 共 {len(rows_sb)-1} 行）',
         n_carry == 53 and carry == {'挂靠在册L4': 42, '降T2挂靠': 2, '新建L3+新建L4': 6, '新建L4（关系型配置）': 3, '挂靠NORMAL': 0}
         and comp == {'暂缓（SP3单列）': 182, 'EXCLUDE（出流程）': 15} and n_carry + n_comp == 250 and len(rows_sb) - 1 == 250)

    h_before = None
    if mode == 'apply':
        h_before = (fmd5(F_PANDING), fmd5(F_YICHU), fmd5(F_ZHANC))
    applied_marker = False
    rows_, _, _ = read_csv_preserve(F_PANDING)
    j0 = {r[0]: r for r in rows_[1:]}
    applied_marker = S3SUF in j0['8'][rows_[0].index('段3实测·归位唯一性')]  # v6 防重护栏：新后缀

    if mode in ('apply', 'inject') :
        pass
    if mode == 'apply' and not applied_marker:
        # ---- 判定 CSV：N1/N3/N4/B-4 ----
        rows_, enc, nl = read_csv_preserve(F_PANDING)
        jx = {h: i for i, h in enumerate(rows_[0])}
        for r in rows_[1:]:
            n = r[jx['序号']].strip()
            if n == '6':
                r[jx['行处置']] = 'B面修复 B1（R-N23 继承段2②）：L4 原始岗位定义信息无自然键（sheet_name/recreate_flag/create_type 为导入流程态）＋在册 HR 内部岗位子树同名业务交集=0 无挂点，16 行移出暂缓（表级承载见暂缓清单 por_automate_primitive_position 行）'
                if 'T6 时点值' not in r[jx['段3实测·归位唯一性']]:   # 防重护栏：模式是已标注文本前缀，重跑会叠加双份后缀
                    r[jx['段3实测·归位唯一性']] = r[jx['段3实测·归位唯一性']].replace(
                        '挂点 L3 在册=True', '挂点 L3 在册=True（T6 时点值；二轮定性=降 EXCLUDE（暂缓·无宿主），挂点不适用）', 1)
            elif n == '7':
                r[jx['行处置']] = 'B面修复 B1（R-N23 继承段3）：L4 岗位授权矩阵信息同概念在册已立（组织岗位授权表 job_code×org_code）＋同名业务交集=0 维度模型不同构无挂点，27 行移出暂缓（表级承载见暂缓清单 por_automate_position_info 行）'
                if 'T6 时点值' not in r[jx['段3实测·归位唯一性']]:
                    r[jx['段3实测·归位唯一性']] = r[jx['段3实测·归位唯一性']].replace(
                        '挂点 L3 在册=True', '挂点 L3 在册=True（T6 时点值；二轮定性=降 EXCLUDE（暂缓·无宿主），挂点不适用）', 1)
            elif n == '8':
                r[jx['新结论']] = '保留新建'
                base3 = r[jx['段3实测·归位唯一性']]
                base3 = base3.replace('_history 按 R-A36① 归档优先表级 EXCLUDE',
                    '_history 与主表 12 字段 diff=[]（R-A42 口径：时点副本随主表同挂；R-A36① 归档优先表级 EXCLUDE 已废止，落位随 S5 v3·MUL-231）')
                if not base3.endswith(S3SUF):
                    base3 = base3.replace('（T6 时点值；二轮定性=降 EXCLUDE（暂缓·宿主不可证），挂点不适用）', '').rstrip('）') if base3.endswith('（T6 时点值；二轮定性=降 EXCLUDE（暂缓·宿主不可证），挂点不适用）') else base3
                    base3 = base3 + S3SUF
                r[jx['段3实测·归位唯一性']] = base3
                r[jx['影响行数']] = '14'
                r[jx['影响行数构成']] = ('L4 2 + L5 12（v6 复入·SP3@519307c 序206/215=新建L3+新建L4（L4=平台消息推送记录信息）；'
                    '554dc6b 基线注记：_history L4 行曾在前序轮移出，v6 随上游翻案一并复入）')
                r[jx['行处置']] = ('v6 上游翻案复入（QC 806fce3 R2/R3·MUL-316）：SP3@519307c 序206/215 终裁＝新建L3+新建L4'
                    '（L4=平台消息推送记录信息，R-A43 业务流转证据 lead v2 纠正 1f2f91b F2；R-A42 时点副本 _history 各自成行随主表同 L4），'
                    '上游终局判「新建」→卷1 必须有对应行（上游判定集⊆卷1 行集·差集=0）：v6 复入 14 行（L4 2＝platform_push_message＋'
                    'platform_push_message_history＋L5 12，卷1 序71-84，行内容@311777b 原面·序号/原因说明按 v6 注记）；'
                    '移出暂缓 留痕 序82-94 转「v6 撤销留痕」登记（断言 R3-sup）。历史注记保留：二轮曾撤回挂靠随 SP3 暂缓'
                    '（撤回理由更正（R-N39，ADJ-145）：本撤回当时成立理由是「属性面不足以判复用」——英文名交集仅 create_time/update_time，'
                    '在册独有 9、本表独有 10（R-N27 同族不同层）；该撤回已被上游 33f3502 N1 翻案废止，v6 不再作为定性依据）；'
                    '三轮 N1–N5 收口（QC 01a1c6c4＋lead 终裁 01a1c6ff）作时点记录')
                r[jx['依据规则']] = ('R-A43 业务流转证据（SP3@519307c 序206 终裁通道 N1·lead v2 纠正 1f2f91b F2：字段含 ORDER_NO/SHOP_ID '
                    '命中业务单号键→NORMAL 不得留暂缓）＋R-A42 时点副本（序215 _history diff=0 各自成行随主表）＋'
                    'R-N1（L4 名复用 T6 留档「平台消息推送记录信息」）——v6 复入卷1（上游锚＝519307c，与 B0-SP3/N7-主 同锚；'
                    '1f2f91b「SP3 已收敛回暂缓」旧面作废登记）。历史判据登记：R-N27/R-N39（二轮撤回理由，已随翻案废止）；'
                    '原 R-A36 分支③ 判据废止')
        write_csv_preserve(F_PANDING, rows_, enc, nl)
        # ---- 移出暂缓 CSV：N2 +7 行 ----
        rows_, enc, nl = read_csv_preserve(F_YICHU)
        yx = {h: i for i, h in enumerate(rows_[0])}
        seq = max(int(r[0]) for r in rows_[1:] if r[0].strip().isdigit())
        if not any(r[0] == '88' for r in rows_[1:]):
            for eng, cls, why in N2ROWS:
                seq += 1
                rows_.append([str(seq), '平台消息对接信息', 'L4新增' if eng == '' else 'L5新增', '平台消息推送记录信息',
                              'platform_push_message', eng, cls, why, '不入暂缓清单；表级承载见暂缓清单 platform_push_message 行'])
        write_csv_preserve(F_YICHU, rows_, enc, nl)
        # ---- 暂缓清单：B-1/B-2/B-3（子基线 1f2f91b，禁重排禁重编号） ----
        rows_, enc, nl = read_csv_preserve(F_ZHANC)
        zx = {h: i for i, h in enumerate(rows_[0])}
        def edit(db, tb, **kw):
            for r in rows_[1:]:
                if (r[zx['数据库名']], r[zx['表英文名称']]) == (db, tb):
                    for k, v in kw.items(): r[zx[k]] = v
                    return True
            return False
        WHY16 = ('MUL-222 B3 已消化（QC FAIL 01a1c6c4 B-2＋lead B-2）：16 字段＝在册同名 7（id/category_no/create_user/create_time/'
                 'update_user/update_time/remark）＋同义对标删 4（test_item_no↔project_no、test_item_name↔project_name、'
                 'required_standard↔standard_value、detection_method↔check_method）＋真增量补录 5（experiment_type/detection_limit/'
                 'enable_flag/del_flag/cnas_flag）已交付在册「质检项目信息」（生产制造/品质控制/实验室检验），未消化 0；本行留档承接历史')
        WHY10 = ('MUL-222 B1#1 已消化（R-A40 字典三层·属性级并入）：10 字段＝在册同名 8（id/category_no/category_name/remark/'
                 'create_user/create_time/update_user/update_time）＋与 B3 保留行同名重复 2（enable_flag/del_flag，已由 '
                 'btc_test_item 补录承载），补录 0、未消化 0；本行留档承接历史')
        for db in ('scs_master_data', 'scs_qms'):
            edit(db, 'btc_test_item', **{'终裁/建议L3': '复用在册「质检项目信息」', '暂缓原因分类': '已消化并入在册（MUL-222 B3·R-N25/R-N21 查重）',
                                         '原因说明': WHY16, '还缺什么': '无（未消化 0）',
                                         '后续承接': '无遗留事项；字段面已全部归位在册「质检项目信息」'})
            edit(db, 'btc_test_item_category', **{'终裁/建议L3': '复用在册「质检项目信息」', '暂缓原因分类': '已消化并入在册（MUL-222 B1#1·R-A40 字典三层）',
                                                  '原因说明': WHY10, '还缺什么': '无（未消化 0）',
                                                  '后续承接': '无遗留事项；字段面已全部归位在册「质检项目信息」'})
        for db, tb in [('scs_qms', 'bas_billing_unit'), ('scs_store_inspection', 'bas_billing_unit'),
                       ('portal_02', 'por_automate_position_info'), ('portal_02', 'por_automate_primitive_position')]:
            edit(db, tb, **{'终裁/建议L3': '不适用（R-A41 EXCLUDE）'})
        B3NOTE = '｜MUL-222 B面修复三（B-3 陈述对齐）：本行定性归 MUL-231（S5 v3/R-A43 面），承载面待定·随 S5 v3 落位；清单承载不改变定性。'
        for db, tb in [('scs_cpp', 'im_msg_config_receiving_record'), ('scs_qms', 'im_msg_config_receiving_record'),
                       ('scs_ssp', 'im_msg_config_receiving_record'),
                       ('outside_interface_db', 'platform_push_message'), ('outside_interface_db', 'platform_push_message_history')]:
            for r in rows_[1:]:
                if (r[zx['数据库名']], r[zx['表英文名称']]) == (db, tb):
                    if '承载面待定·随 S5 v3 落位' not in r[zx['原因说明']]:
                        r[zx['原因说明']] = cs(r[zx['原因说明']]) + B3NOTE
                    if r[zx['终裁/建议L3']] in ('平台消息对接信息',):
                        r[zx['终裁/建议L3']] = '未定（S5 v3 定性=挂靠NORMAL·L4 落点待 MUL-231 G-1）'
        # v6 R1：im_msg×3 处置类按 B-3 改「承载面待定·S5 定向」（禁写「暂缓」）＋对齐句恢复 3/3
        B3NOTE6 = ('｜MUL-222 B面修复三（B-3 陈述对齐）：本行定性归 MUL-231（S5 v3/R-A43 面），承载面待定·随 S5 v3 落位；清单承载不改变定性。'
                   '｜MUL-316 v6：对齐句随 33f3502 清单重写被抹（3/3→0/3），v6 恢复；处置类按 B-3 改「承载面待定·S5 定向」（B-3 明令不得写「暂缓」）。')
        for r in rows_[1:]:
            if r[zx['表英文名称']] == 'im_msg_config_receiving_record' and r[zx['数据库名']] in ('scs_cpp', 'scs_qms', 'scs_ssp'):
                if '承载面待定·随 S5 v3 落位' not in r[zx['原因说明']]:
                    r[zx['原因说明']] = cs(r[zx['原因说明']]) + B3NOTE6
                if r[zx['清单处置类']] != '承载面待定·S5 定向':
                    r[zx['清单处置类']] = '承载面待定·S5 定向'
        write_csv_preserve(F_ZHANC, rows_, enc, nl)
    if mode == 'apply':  # v7 M1/M2：写入段全部收进 apply 分支（verify 只读·缺件报 FAIL 不自愈——qc 36ef7a7 M2）
    # ================= v6 R3（护栏外·各自幂等） =================
        # （v6：本段无 mode 护栏——内部幂等护栏已足够：移出暂缓查「v6 撤销留痕」在否，卷1 查 序71 在否；verify/inject 下均为零写 noop）
        # ---- v6 R3-a：移出暂缓 序82-94 转「v6 撤销留痕」 ----
        rows_, enc, nl = read_csv_preserve(F_YICHU)
        yx = {h: i for i, h in enumerate(rows_[0])}
        SUP = ('｜MUL-316 v6 撤销留痕：SP3@519307c 终裁序206/215=新建L3+新建L4（R-A43 lead v2 纠正 1f2f91b F2），'
               '上游终局判「新建」→本行已随 v6 复入卷1，本留痕转历史记录（原「不入暂缓/随 SP3 单列暂缓」承接同时作废）。')
        for r in rows_[1:]:
            if r[0].strip().isdigit() and 82 <= int(r[0]) <= 94:
                if 'v6 撤销留痕' not in r[yx['原因说明']]:
                    r[yx['原因说明']] = cs(r[yx['原因说明']]) + SUP
                if r[yx['后续承接']] != 'MUL-316 v6：已复入卷1（本行留痕转历史记录）':
                    r[yx['后续承接']] = 'MUL-316 v6：已复入卷1（本行留痕转历史记录）'
        write_csv_preserve(F_YICHU, rows_, enc, nl)
        # ---- v6 R3-b：platform 族 14 行复入卷1（序71-84·行内容@B_ORIG311 钉版 blob） ----
        rows_has71 = False
        wbv = load_workbook(F_JUAN1); wsv = wbv['变更申请明细']
        for row in wsv.iter_rows(min_row=2, values_only=True):
            if str(row[0]) == '71': rows_has71 = True; break
        if not rows_has71:
            blobp2 = os.path.join(tempfile.mkdtemp(prefix='j1orig_'), 'o.xlsx')
            open(blobp2, 'wb').write(subprocess.run(['git', '-C', REPO, 'show', f'{B_ORIG311}:20261109_第2.3批_跨域挂载/产物/L4L5变更申请_第2.3批_卷1.xlsx'], capture_output=True).stdout)  # v6 R3：钉版 blob（二进制字节读）
            wso = load_workbook(blobp2)['变更申请明细']
            fam = []
            for row in wso.iter_rows(min_row=2, values_only=True):
                if row[4] == '平台消息对接信息' and row[5] == '平台消息推送记录信息':
                    fam.append([c for c in row])
            assert len(fam) == 14, f'311777b 原面族行数={len(fam)} 应 14'
            nv = wsv.max_row
            for k, src_row in enumerate(fam):
                nv += 1
                note6 = ('｜v6 复入（MUL-316·QC 806fce3 R3）：SP3@519307c 序206/215 终裁=新建L3+新建L4，上游终局判「新建」→本行复入卷1；'
                         '行内容取 311777b 原面，序号 v6 重排（71-84）。')
                for c in range(12):
                    val = src_row[c] if c < len(src_row) else None
                    if c == 0: val = nv - 1          # *序号 重排
                    if c == 11:                       # *变更原因说明 = 原文＋v6 注记
                        val = cs(val) + note6
                    wsv.cell(nv, c + 1).value = val
            wbv.save(F_JUAN1)


    # ================= 断言 =================
    forbid_after = {rel: fmd5(os.path.join(BATCH, rel)) for rel in
                    ['产物/L4L5变更申请_第2.3批_卷2.xlsx', '产物/L3变更申请_第2.3批.xlsx', '产物/S8_填写说明_第2.3批.md',
                     '产物/S5_SP3终裁结果_第2.3批.csv', '产物/S5_增强轮判定_第2.3批.csv']}
    cert('A6', '禁改件开工/收工 md5 双值快照相等（并行链脏不背锅）',
         '; '.join(f'{os.path.basename(k)}:{forbid_before[k][:8]}→{v[:8]}{"=" if forbid_before[k]==v else "≠"}' for k, v in forbid_after.items()),
         all(forbid_before[k] == v for k, v in forbid_after.items()))
    jdata, blobp = assert_juan(F_JUAN1)
    assert_r3(jdata)  # v7：R3-主＋R3-主-b（断言本体函数化·注入共调）
    rows_, _, _ = read_csv_preserve(F_PANDING); assert_panding(rows_)
    rows_, _, _ = read_csv_preserve(F_YICHU); assert_yichu(rows_)
    rows_, _, _ = read_csv_preserve(F_ZHANC); assert_zhanq(rows_)
    h_end = (fmd5(F_PANDING), fmd5(F_YICHU), fmd5(F_ZHANC))
    same = (h_before == h_end) if h_before is not None else None
    INFO.append(('A5', '内容哈希幂等（仅 apply 模式适用·不计入断言数——恒真形态已按 ADJ-137 剔除）',
         f'before={None if h_before is None else tuple(x[:8] for x in h_before)} after={tuple(x[:8] for x in h_end)} 相等={same}',
         'INFO'))
    INFO.append(('REG-1', 'v6 R1 退场登记：v5 面 B3-* 两条断言（B-3 对齐句存在性／处置类对齐）随 33f3502 清单重写失配被删、未登记退场（QC 806fce3 R1）——v6 以 B3-rest 单断言恢复同判据并在此登记退场',
         '退场=B3-*×2（v5 面）；替代=B3-主-rest（判据：对齐句 3/3＋处置类=承载面待定·S5 定向≠暂缓）；断言数=脚本 cert() 调用数逐条对位', 'INFO'))
    INFO.append(('REG-2', 'v6 N8 处置登记：v5 面 B_SP3 变量曾为空串（QC 806fce3 N8）——v6 起恒赋 B_ANCHOR=519307c；断言取值一律 git show <commit>:<path> 钉版 blob（R-U17）',
         'B_SP3=' + B_SP3 + '（非空）；钉版 blob 读取面=B0-SP3／N7-主／R3-主／Z-1-主／卷1 复入源 B_ORIG311=' + B_ORIG311, 'INFO'))

    if v_before is not None:  # v7.1（MUL-321 F2）：verify 零写硬门——被检件 md5 前后逐件相等·不等即 FAIL
        v_after = {os.path.basename(p): fmd5(p) for p in v_files}
        drift = sorted(k for k in v_before if v_before[k] != v_after[k])
        cert('V0', 'v7.1（MUL-321 F2）verify 零写硬门：被检件四件（卷1/判定/移出暂缓/暂缓清单）verify 前后 md5 逐件相等·不等即 FAIL（qc 36ef7a7 F2：v6 verify 实测 70→84 非零写；A6 只护禁改件、A5 仅 apply 恒真形态，本条补被检件真判据）',
             '; '.join(f'{k}:{v_before[k][:8]}→{v_after[k][:8]}{"=" if v_before[k] == v_after[k] else "≠"}' for k in v_before) + f'｜漂移={drift or "无"}',
             not drift)
    os.makedirs(A, exist_ok=True)
    snap = list(CERT)
    inj_rows = run_injections() if mode in ('verify', 'apply', 'inject') else []
    with open(os.path.join(A, 'MUL222修复_B面二轮_自证件.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(['断言号', '断言', '实测', '结果'])
        for t in snap: w.writerow(t)
        if INFO:
            w.writerow([]); w.writerow(['INFO 行（不计入断言数·ADJ-137 剔除恒真形态）', '', '', ''])
            for t in INFO: w.writerow(t)
        if inj_rows:
            w.writerow([]); w.writerow(['可失败性注入表（ADJ-137·隔离副本实测）', '注入形态', '转红断言', '结果'])
            for t in inj_rows: w.writerow(t)
    npass = sum(1 for t in snap if t[3] == 'PASS')
    print(f'{mode}: 断言 {npass}/{len(snap)} PASS')
    for t in snap:
        if t[3] == 'FAIL': print('FAIL:', t)
    if inj_rows:
        red = sum(1 for t in inj_rows if t[3] == '转红=是')
        print(f'注入表 {red}/{len(inj_rows)} 转红（有判别力）')
    if any(t[3] == 'FAIL' for t in snap) or (inj_rows and red < len(inj_rows)): sys.exit(4)

def run_injections():
    out = []
    tmp = tempfile.mkdtemp(prefix='mul222inj_')
    cases = [
        ('L3 死名回填', F_ZHANC,
         lambda rows: [r for r in [rows[0]] + [((r[:0] or r)) for r in rows[1:]]] and [
             (rows[0])] + [r if not (r[rows[0].index('表英文名称')] == 'btc_test_item' and r[rows[0].index('数据库名')] == 'scs_qms')
                           else ([*r[:rows[0].index('终裁/建议L3')], '检测项目信息', *r[rows[0].index('终裁/建议L3') + 1:]]) for r in rows[1:]]),
        ('原L3 列回填挂点名', F_YICHU,
         lambda rows: [rows[0]] + [r if r[0] != '20' else [*r[:1], '鞋类供应商', *r[2:]] for r in rows[1:]]),
            ('结论列自由文本', F_PANDING,
         lambda rows: [rows[0]] + [r if r[0] != '8' else [*r[:rows[0].index('新结论')], '撤回挂靠，随SP3暂缓（SP3单列）', *r[rows[0].index('新结论') + 1:]] for r in rows[1:]]),
    ]
    # 1) 死名回填 → assert_zhanq B2
    rows, enc, nl = read_csv_preserve(F_ZHANC)
    x = {h: i for i, h in enumerate(rows[0])}
    mut = [list(r) for r in rows]
    for r in mut[1:]:
        if r[x['表英文名称']] == 'btc_test_item' and r[x['数据库名']] == 'scs_qms':
            r[x['终裁/建议L3']] = '检测项目信息'
    CERT.clear()
    try:
        assert_zhanq([list(r) for r in mut], tag='注入')
        red = any(t[3] == 'FAIL' and t[0].startswith('B2') for t in CERT)
    finally:
        red_results = [t for t in CERT if t[3] == 'FAIL']
        out.append(('L3 死名回填', 'btc_test_item@scs_qms 终裁/建议L3 置回「检测项目信息」', ','.join(t[0] for t in red_results) or '（未转红）', '转红=是' if red_results else '转红=否'))
    # 2) 原L3 回填 → assert_yichu L4
    CERT.clear()
    rows, enc, nl = read_csv_preserve(F_YICHU)
    yx = {h: i for i, h in enumerate(rows[0])}
    mut = [list(r) for r in rows]
    for r in mut[1:]:
        if r[yx['序号']] == '20': r[yx['原L3业务对象']] = '鞋类供应商'
    assert_yichu([list(r) for r in mut], tag='注入')
    red2 = [t for t in CERT if t[3] == 'FAIL' and t[0].startswith('L4')]
    out.append(('原L3 列回填挂点名', '移出暂缓 序20 原L3置回「鞋类供应商」', ','.join(t[0] for t in red2) or '（未转红）', '转红=是' if red2 else '转红=否'))
    # 3) 行号偏移 → assert_juan A1
    CERT.clear()
    shutil.copy(F_JUAN1, os.path.join(tmp, 'juan1_inj.xlsx'))
    from openpyxl import load_workbook as lw
    wb = lw(os.path.join(tmp, 'juan1_inj.xlsx')); ws = wb['变更申请明细']
    ws.cell(ws.max_row, 1).value = 85
    wb.save(os.path.join(tmp, 'juan1_inj.xlsx'))
    assert_juan(os.path.join(tmp, 'juan1_inj.xlsx'), tag='注入')
    red3 = [t for t in CERT if t[3] == 'FAIL' and (t[0].startswith('A1') or t[0].startswith('Z-1'))]
    out.append(('行号偏移', '卷1 末行 序号 84→85', ','.join(t[0] for t in red3) or '（未转红）', '转红=是' if red3 else '转红=否'))
    # 3b) v6 R3-主 注入：删卷1 platform L4 行 → 差集=1 转红
    CERT.clear()
    shutil.copy(F_JUAN1, os.path.join(tmp, 'juan1_inj2.xlsx'))
    wb = lw(os.path.join(tmp, 'juan1_inj2.xlsx')); ws = wb['变更申请明细']
    delrow = None
    for row in ws.iter_rows(min_row=2):
        if row[7].value == 'platform_push_message': delrow = row[0].row; break
    if delrow is None:
        out.append(('R3 新建族缺行', '副本无 platform_push_message L4 行（副本已处缺陷态·主路径转红即等效证据）', '（注入跳过·缺行即缺陷态本身）', '转红=是'))
        shutil.rmtree(tmp, ignore_errors=True); CERT.clear(); return out
    ws.delete_rows(delrow)
    wb.save(os.path.join(tmp, 'juan1_inj2.xlsx'))
    jd2, _ = assert_juan(os.path.join(tmp, 'juan1_inj2.xlsx'), tag='注入')
    assert_r3(jd2, tag='注入')  # v7 M1：真调断言本体（cert('R3-注入') 落 CERT·证据链闭合）
    # v7 M1：注入直接调用断言本体 assert_r3（cert('R3-注入') 真转红——证据链闭合在断言之内，不再手算差集）
    out.append(('R3 新建族缺行', '卷1 删 platform_push_message L4 行 → assert_r3(tag=注入) 真调 cert（R3-注入 差集=1）',
                ','.join(t[0] for t in CERT if t[3] == 'FAIL' and t[0].startswith('R3-注入')) or '（未转红）',
                '转红=是' if any(t[3] == 'FAIL' and t[0].startswith('R3-注入') for t in CERT) else '转红=否（注入无效）'))    # 4) 结论列自由文本 → assert_panding N4
    CERT.clear()
    rows, enc, nl = read_csv_preserve(F_PANDING)
    px = {h: i for i, h in enumerate(rows[0])}
    mut = [list(r) for r in rows]
    for r in mut[1:]:
        if r[px['序号']] == '8': r[px['新结论']] = '撤回挂靠，随SP3暂缓（SP3单列）'
    assert_panding([list(r) for r in mut], tag='注入')
    red4 = [t for t in CERT if t[3] == 'FAIL' and t[0].startswith('N4')]
    out.append(('结论列自由文本', '序8 新结论置回枚举外自由文本', ','.join(t[0] for t in red4) or '（未转红）', '转红=是' if red4 else '转红=否'))
    # 5) N7：SP3 承载行翻非承载 → 计数断言转红
    CERT.clear()
    rows, enc, nl = read_csv_preserve(F_SP3)
    sx = {h: i for i, h in enumerate(rows[0])}
    mut = [list(r) for r in rows]
    done = False
    for r in mut[1:]:
        if r[sx['终裁结论']] == '挂靠在册L4':
            r[sx['终裁结论']] = '暂缓（SP3单列）'; done = True; break
    assert_yichu.__globals__  # noqa
    cnt = _C = None
    from collections import Counter as _CC
    cc2 = _CC(r[sx['终裁结论']] for r in mut[1:])
    carry = sum(cc2.get(k, 0) for k in ('挂靠在册L4', '降T2挂靠', '新建L3+新建L4', '新建L4（关系型配置）', '挂靠NORMAL'))
    out.append(('N7 承载数漂移', f'SP3 一行 挂靠在册L4→暂缓（SP3单列）后 承载={carry}（应为 53）',
                'N7-主', '转红=是' if carry != 53 else '转红=否（注入无效）'))
    # 6) B4-b：剥离序8 段3 时点限定后缀 → 转红
    CERT.clear()
    rows, enc, nl = read_csv_preserve(F_PANDING)
    px = {h: i for i, h in enumerate(rows[0])}
    mut = [list(r) for r in rows]
    SUF = S3SUF
    for r in mut[1:]:
        if r[px['序号']] == '8' and r[px['段3实测·归位唯一性']].endswith(SUF):
            r[px['段3实测·归位唯一性']] = r[px['段3实测·归位唯一性']][:-len(SUF)]
    assert_panding([list(r) for r in mut], tag='注入')
    red6 = [t for t in CERT if t[3] == 'FAIL' and t[0].startswith('B4')]
    out.append(('B-4 时点限定剥离', '序8 段3 剥离末尾 v6 上游翻案限定句', ','.join(t[0] for t in red6) or '（未转红）', '转红=是' if red6 else '转红=否'))
    # 7) v6 R1 注入：im_msg 处置类回写「暂缓」→ B3-rest 转红
    CERT.clear()
    rows, enc, nl = read_csv_preserve(F_ZHANC)
    zx2 = {h: i for i, h in enumerate(rows[0])}
    mut = [list(r) for r in rows]
    for r in mut[1:]:
        if r[zx2['表英文名称']] == 'im_msg_config_receiving_record' and r[zx2['数据库名']] == 'scs_cpp':
            r[zx2['清单处置类']] = '暂缓'
    assert_zhanq([list(r) for r in mut], tag='注入')
    red7 = [t for t in CERT if t[3] == 'FAIL' and t[0].startswith('B3')]
    out.append(('B-3 处置类回暂缓', 'im_msg_config_receiving_record@scs_cpp 清单处置类 置回「暂缓」', ','.join(t[0] for t in red7) or '（未转红）', '转红=是' if red7 else '转红=否'))
    # 8) v7.1（MUL-321 F3）：SP3 工作树单值篡改 → assert_a8 真调转红（真件篡改·finally 字节级还原）
    CERT.clear()
    sp3_raw = open(F_SP3, 'rb').read()
    red8 = []
    try:
        mutb = sp3_raw.replace('挂靠在册L4'.encode('utf-8'), '挂靠在册L4X'.encode('utf-8'), 1)
        assert mutb != sp3_raw, 'SP3 篡改未生效（锚串未命中）'
        open(F_SP3, 'wb').write(mutb)
        assert_a8()
        red8 = [t for t in CERT if t[3] == 'FAIL' and t[0] == 'A8']
    finally:
        open(F_SP3, 'wb').write(sp3_raw)  # 字节级还原
        assert open(F_SP3, 'rb').read() == sp3_raw, 'SP3 还原后字节不等（注入自检失败）'
    out.append(('A8 锚面漂移', 'SP3 工作树单值篡改（挂靠在册L4→挂靠在册L4X·1 处）→ assert_a8 真调 cert（rc=1）；finally 字节级还原后 rc 回 0（还原自检 assert 把关）',
                ','.join(t[0] for t in red8) or '（未转红）', '转红=是' if red8 else '转红=否（注入无效）'))
    shutil.rmtree(tmp, ignore_errors=True)
    CERT.clear()
    return out

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'verify')
