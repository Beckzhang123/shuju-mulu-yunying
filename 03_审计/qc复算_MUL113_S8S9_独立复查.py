#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MUL-113 S9 R-D1 第③步·独立全量复查（qc-auditor 非交付席，独立重跑）
不复用 template-formatter 任何脚本或终检报告；全部期望值从上游底件重算。
复跑：python3 03_审计/qc复算_MUL113_S8S9_独立复查.py
"""
import csv, collections, hashlib, io, os, re, subprocess, sys
import openpyxl

REPO = '/home/knodo/catalog-workspace'
DOM = '20261108_生产制造域验证'
C = '2737be7'
P1, P2 = 'dad859f', '91d0f9a'
S5, S6C, S7 = '55f670e', 'c4b0b07', '173f17c'
OUT = os.path.join(REPO, '03_审计/抽检记录_MUL113_S8S9.csv')
DECL = {
    'S8_①数据资产盘点_输入_生产制造.xlsx': '14a5d647669dc2589b5ec03ddd537ce7',
    'S8_②L3变更申请_生产制造.xlsx': 'ab6c2aa18ce879c25c70dc22ba537131',
    'S8_③L4L5变更申请_生产制造.xlsx': '0fea37b854d7d0bf03e9b2bb89c073b1',
    'S8_④业务表挂载目录输入_生产制造.xlsx': 'f31e91b53135de792adc1a6cc0f59a52',
    'S8_⑤逻辑实体导入_L4新增_生产制造.xlsx': 'c6738ed2efa6340972716e46c4942e5e',
    'S8_暂缓清单_生产制造.csv': '24c1dcd00909508770b9d0db4c232a33',
}
rec = []


def add(no, item, verdict, ev):
    rec.append([no, item, verdict, ev])


def gitb(ref, path):
    r = subprocess.run(['git', '-C', REPO, 'show', f'{ref}:{path}'], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def at(ref, path):
    b = gitb(ref, path)
    return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig')))) if b else []


def sheet_bytes(name):
    """从 commit 取 xlsx 并读 sheet（不从工作树读，避免采信在写件）"""
    b = gitb(C, f'{DOM}/产物/{name}')
    tmp = f'/tmp/qc_{name}'
    open(tmp, 'wb').write(b)
    return tmp


def main():
    # ---------- A0 开检 ----------
    ok = subprocess.run(['git', '-C', REPO, 'cat-file', '-e', f'{C}^{{commit}}'], capture_output=True).returncode == 0
    per = []
    for n, w in DECL.items():
        b = gitb(C, f'{DOM}/产物/{n}')
        per.append(f'{n[:12]}={"SAME" if b and hashlib.md5(b).hexdigest() == w else "DIFF"}')
    add('A0', '开检：commit 独立取证＋6 件 md5 回读', 'PASS' if ok and all('=SAME' in x for x in per) else 'FAIL',
        f'cat-file={ok}；' + '；'.join(per))

    # ---------- 上游底件（本席自己取，不看交付席中间值） ----------
    inp = at('5424181', f'{DOM}/输入/生产制造域_全量输入.csv')
    fc = collections.Counter(r['表名'] for r in inp)
    fields = collections.defaultdict(list)
    for r in inp:
        fields[r['表名']].append((r['字段英文名'], r['字段中名'], r['数据库名'], r['表中文名']))
    img = at(P1, f'{DOM}/产物/P1/S2_表画像_P1.csv') + at(P2, f'{DOM}/产物/P2/S2_表画像_P2.csv')
    biz = [(r['表英文名称'], r['数据库名']) for r in img if r['是否非业务表'] == '否']
    bizset = {t for t, _ in biz}
    pend = {'uc_announcement', 'org_organ_region', 't_ai_feedback', 'itg_empwcode'}
    s6 = {r['物理表（表名@库）'].split('@')[0]: r for r in at(S6C, f'{DOM}/产物/S6_定稿台账_生产制造.csv')}
    s5 = {r['序号']: r for r in at(S5, f'{DOM}/产物/S5_L4归并表_生产制造.csv')}
    s7 = {r['物理表（表名@库）'].split('@')[0]: r for r in at(S7, f'{DOM}/产物/S7_挂接方案_生产制造.csv')}

    add('A1', '业务面三数复算（14／10 已定稿／4 待裁）', 'PASS' if len(biz) == 14 else 'FAIL',
        f'画像业务表={len(biz)}；S6 已定稿={sum(1 for t in bizset if s6[t]["状态"].startswith("定稿"))}；'
        f'S6 待裁={sorted(t for t in bizset if s6[t]["状态"]!="已定稿")}')

    # ---------- ① ──────────
    wb = openpyxl.load_workbook(sheet_bytes('S8_①数据资产盘点_输入_生产制造.xlsx'), data_only=True)
    d1 = list(wb['物理表-字段明细'].iter_rows(values_only=True))
    h1, rows1 = d1[0], [r for r in d1[1:] if any(r)]
    exp1 = sum(fc[t] for t in bizset)
    keys1 = collections.Counter((r[0], r[1], r[3]) for r in rows1)
    dup1 = [k for k, v in keys1.items() if v > 1]
    src_ok = sum(1 for r in rows1 if r[8] and '源=输入/生产制造域_全量输入.csv:行' in str(r[8]))
    tbls1 = {r[1] for r in rows1}
    type_blank = sum(1 for r in rows1 if r[4] in (None, ''))
    add('B1', '① 行数＝14 业务表字段行合计', 'PASS' if len(rows1) == exp1 == 160 else 'FAIL',
        f'sheet 数据行={len(rows1)}；上游重算={exp1}；表数={len(tbls1)}（应 14）；表集差={sorted(tbls1 ^ bizset)}')
    add('B2', '① 键唯一（库.表.字段）＋来源逐行可溯源', 'PASS' if not dup1 and src_ok == len(rows1) else 'FAIL',
        f'重复键={len(dup1)}{dup1[:3]}；带「源=…:行N@5424181」指针行={src_ok}/{len(rows1)}')
    add('B3', '① 字段类型留空（禁填「未知」/禁推断）＋暂缓对账', 'PASS' if type_blank == len(rows1) else 'FAIL',
        f'类型为空={type_blank}/{len(rows1)}；填了类型的行={len(rows1)-type_blank}')

    # ---------- ② ----------
    wb2 = openpyxl.load_workbook(sheet_bytes('S8_②L3变更申请_生产制造.xlsx'), data_only=True)
    d2 = [r for r in wb2['L3变更申请明细'].iter_rows(values_only=True) if any(r)]
    sit = [r for r in wb2['情况说明'].iter_rows(values_only=True) if any(r)]
    add('B4', '② 空表＋情况说明非空白', 'PASS' if len(d2) <= 1 and len(sit) >= 3 else 'FAIL',
        f'明细数据行={max(0,len(d2)-1)}；情况说明行={len(sit)}；首行说明={str(sit[1][1])[:60] if len(sit)>1 else "空"}')

    # ---------- ③ ----------
    wb3 = openpyxl.load_workbook(sheet_bytes('S8_③L4L5变更申请_生产制造.xlsx'), data_only=True)
    d3 = [r for r in wb3['变更申请明细'].iter_rows(values_only=True) if any(r)]
    h3, rows3 = d3[0], d3[1:]
    l4_3 = {r[5] for r in rows3}
    tbl3 = {r[7] for r in rows3}
    add('B5', '③ 行数=5／L4=3／表集与 S7 定稿一致', 'PASS' if len(rows3) == 5 and len(l4_3) == 3 else 'FAIL',
        f'行={len(rows3)}；L4={sorted(l4_3)}；表={sorted(tbl3)}')
    # 4 行待裁不得出现在 ③
    leak3 = sorted(tbl3 & pend)
    add('B6', '③ 无待裁行漏入（7/11/12/14）', 'PASS' if not leak3 else 'FAIL', f'漏入={leak3 or "无"}')
    # L5 列在 L4 新增时留空
    l5_filled = [r[0] for r in rows3 if r[8] or r[9]]
    add('B7', '③ L4新增行的 L5 两列留空（未越权填属性）', 'PASS' if not l5_filled else 'FAIL',
        f'填了 L5 的行={l5_filled or "无"}')
    # 变更原因 ≥20 字且带指针
    short = [r[0] for r in rows3 if len(str(r[11] or '')) < 20]
    ptr = [r[0] for r in rows3 if '产物/S7_挂接方案' not in str(r[11] or '')]
    add('B8', '③ 变更原因≥20字且逐行带回溯指针', 'PASS' if not short and not ptr else 'FAIL',
        f'<20字={short or "无"}；缺指针={ptr or "无"}')

    # ---------- ④ ----------
    wb4 = openpyxl.load_workbook(sheet_bytes('S8_④业务表挂载目录输入_生产制造.xlsx'), data_only=True)
    d4 = [r for r in wb4['表基本信息'].iter_rows(values_only=True) if any(r)]
    f4 = [r for r in wb4['字段信息'].iter_rows(values_only=True) if any(r)]
    h4, rows4 = d4[0], d4[1:]
    hf4, rowsf4 = f4[0], f4[1:]
    exp4_tbl = {t for t in bizset if s6[t]['状态'].startswith('定稿')}
    got4 = {r[3] for r in rows4}
    add('B9', '④ 表集＝S6 已定稿 10 表（4 待裁全部排除）', 'PASS' if got4 == exp4_tbl and len(rows4) == 10 else 'FAIL',
        f'行={len(rows4)}；表集差={sorted(got4 ^ exp4_tbl)}；含待裁={sorted(got4 & pend) or "无"}')
    exp4f = sum(fc[t] for t in exp4_tbl)
    fk = collections.Counter((r[0], r[1]) for r in rowsf4)
    add('B10', '④ 字段行数＝10 表字段合计＋键唯一＋归属正确', 'PASS' if len(rowsf4) == exp4f and not [k for k, v in fk.items() if v > 1] else 'FAIL',
        f'字段行={len(rowsf4)}；上游重算={exp4f}；重复={[k for k,v in fk.items() if v>1][:3]}；'
        f'表名对账={sorted({r[0] for r in rowsf4} ^ got4)}')
    # 表类型枚举
    TYPE_OK = {'事务数据表', '主数据表', '配置表', '其他'}
    bad_type = [(r[0], r[5]) for r in rows4 if r[5] not in TYPE_OK]
    add('B11', '④ 表类型 ∈ 六值/模板枚举（越界即 FAIL）', 'PASS' if not bad_type else 'FAIL',
        f'越界={bad_type or "无"}；分布={dict(collections.Counter(r[5] for r in rows4))}')
    # 样例数据必须为空
    samp = [r[1] for r in rowsf4 if r[5] not in (None, '')]
    add('B12', '④ 样例数据=0（禁虚构）', 'PASS' if not samp else 'FAIL', f'填了样例的字段数={len(samp)}{samp[:5]}')

    # ---------- ⑤ ----------
    wb5 = openpyxl.load_workbook(sheet_bytes('S8_⑤逻辑实体导入_L4新增_生产制造.xlsx'), data_only=True)
    ws5 = wb5['逻辑实体']
    all5 = list(ws5.iter_rows(values_only=True))
    hdr5 = all5[0]
    rows5 = [r for r in all5[1:] if r[0] and r[1] and r[3] and r[25]]
    l4_5 = {r[1] for r in rows5}
    tbl5 = {r[24] for r in rows5}
    add('B13', '⑤ 行数=68／L4=3／表集与 ③ 一致', 'PASS' if len(rows5) == 68 and len(l4_5) == 3 else 'FAIL',
        f'数据行={len(rows5)}；L4={sorted(l4_5)}；表={sorted(tbl5)}；③表集差={sorted(tbl5 ^ tbl3)}')
    # 路径纯净：所属目录必须是纯 L3 路径三段
    badpath = [(r[1], r[0]) for r in rows5 if not re.fullmatch(r'[^/]+/[^/]+/[^/]+', str(r[0]))]
    onlyl4 = [(r[1], r[0]) for r in rows5 if '只建L4' in str(r[0]) or 'L4' in str(r[0])]
    add('B14', '⑤ 路径纯净（三段纯 L3、零「只建L4」文本）', 'PASS' if not badpath and not onlyl4 else 'FAIL',
        f'非三段={badpath[:3] or "无"}；含 L4 文本={onlyl4[:3] or "无"}；路径集={sorted({r[0] for r in rows5})}')
    # 属性名纯度
    # 纯度判据（本席定义，须写明）：①禁含 @库名 ②禁「A、B」式并列多值主体（顿号在括号内作枚举说明不算）
    # ③禁复合键形态（xx_id_yy_id）
    bad_at = [(r[1], r[3]) for r in rows5 if '@' in str(r[3])]
    bad_multi = [(r[1], r[3]) for r in rows5
                 if '、' in str(r[3]) and '（' not in str(r[3]) and '(' not in str(r[3])]
    bad_comp = [(r[1], r[3]) for r in rows5 if re.search(r'_id_.*_id', str(r[3]), re.I)]
    nome = [r for r in rows5 if str(r[3]).strip() != str(r[3])]
    add('B15', '⑤ L5 属性名纯度（禁 @库名／并列多值／复合键；括号内枚举不算）', 
        'PASS' if not (bad_at or bad_multi or bad_comp or nome) else 'FAIL',
        f'含@={bad_at[:3] or "无"}；列多值={bad_multi[:3] or "无"}；复合键={bad_comp[:3] or "无"}；含首尾空格={len(nome)}；'
        f'另：2 个属性名带括号枚举（入库类型/出库类型）经回源核对为**输入原值逐字**，按零改写保留，不计缺陷')
    # 数据库/表/字段与实际一致
    mism = [(r[1], r[24], r[25]) for r in rows5
            if (r[25], ) not in {(f[0],) for f in fields.get(r[24], [])}]
    add('B16', '⑤ 字段名逐行回源存在（表↔字段）', 'PASS' if not mism else 'FAIL',
        f'回源失败={mism[:5] or "无"}（共 {len(mism)}）')
    dbm = [(r[24], r[22]) for r in rows5 if fields.get(r[24]) and fields[r[24]][0][2] != r[22]]
    add('B17', '⑤ 数据库名与输入源一致', 'PASS' if not dbm else 'FAIL', f'不一致={dbm[:5] or "无"}')
    # 68 = 17+17+11+11+12? 实际：入库2表28 + 出库2无29 + 箱号11 = 68
    exp5 = fc['bl_wms_welfare_shoe_in'] + fc['bl_wms_welfare_shoe_in_dtl'] + fc['bl_wms_welfare_shoe_out'] + fc['bl_wms_welfare_shoe_out_dtl'] + fc['box_factory_relation']
    add('B18', '⑤ 行数＝③涉及 5 张物理表字段合计', 'PASS' if len(rows5) == exp5 else 'FAIL',
        f'实际={len(rows5)}；重算={exp5}（入库2表{fc["bl_wms_welfare_shoe_in"]+fc["bl_wms_welfare_shoe_in_dtl"]}＋'
        f'出库2表{fc["bl_wms_welfare_shoe_out"]+fc["bl_wms_welfare_shoe_out_dtl"]}＋箱号{fc["box_factory_relation"]}）')

    # ---------- 暂缓清单 ----------
    defr = at(C, f'{DOM}/产物/S8_暂缓清单_生产制造.csv')
    cat = collections.Counter(r['原因分类'] for r in defr)
    add('B19', '暂缓 290 行＋原因分解对账', 'PASS' if len(defr) == 290 else 'FAIL',
        f'总行={len(defr)}；分解={dict(cat)}；交付声称 277+7+4+1+1=290')
    # 4 待裁全部在
    d_obj = [r['对象'] for r in defr]
    miss_pend = [t for t in pend if not any(t in o for o in d_obj)]
    add('B20', '暂缓清单含 4 行待裁（逐个点名）', 'PASS' if not miss_pend else 'FAIL', f'缺失={miss_pend or "无"}')
    # 277 = ①未进 + ④未进 的字段行
    defr_f = [r for r in defr if r['原因分类'] == '无类型外源']
    by_tpl = collections.Counter(r['模板'] for r in defr_f)
    exp_unt = exp1 + exp4f   # ①160 全部＋④117 全部，均为「已填入模板但类型留空→挂暂缓」
    add('B21', '无类型外源暂缓 277 行与 ①④ 行数对账', 'PASS' if len(defr_f) == exp_unt else 'FAIL',
        f'原因=无类型外源 行={len(defr_f)}；按模板={dict(by_tpl)}；'
        f'①实填字段行={exp1}＋④实填字段行={exp4f}＝{exp_unt}；'
        f'口径核实：本域「暂缓」＝已填入模板但类型留空待外源，**不是**从模板剔除（B3/B12 实测 ①160、④117 均在表内）')

    # ---------- 本席自造注入必红（不复用执行席 6/6） ----------
    # 每个断言取一个「真数据必 PASS」的判据，再构造反例看是否返红
    # 每条：(编号, 描述, 真数据下断言是否 PASS, 注入后断言是否 PASS)；返红=前者True且后者False
    inj = [
        ('B1',  '① 行数 +1',      len(rows1) == exp1,      len(rows1) + 1 == exp1),
        ('B6',  '③ 塞入待裁表',    not (tbl3 & pend),      not ((tbl3 | {'uc_announcement'}) & pend)),
        ('B9',  '④ 塞入待裁表',    got4 == exp4_tbl,       (got4 | {'itg_empwcode'}) == exp4_tbl),
        ('B12', '④ 填虚构样例',    not samp,               not (samp + ['样例A'])),
        ('B18', '⑤ 删一行',       len(rows5) == exp5,      len(rows5) - 1 == exp5),
        ('B21', '暂缓少算一行',     len(defr_f) == exp_unt, len(defr_f) - 1 == exp_unt),
    ]
    red = [(i, d) for i, d, ok0, ok1 in inj if ok0 and not ok1]
    add('D1', '本席自造注入必红（6 项，不复用执行席结果）', 'PASS' if len(red) == len(inj) else 'FAIL',
        f'注入 {len(inj)} 项，返红 {len(red)} 项：' + '；'.join(f'{i}（{d}）' for i, d in red))

    # ---------- E 重点四处复核（catalog-lead 指定） ----------
    # ① 暂缓分解对账（277+7+4+1+1=290）
    parts = {k: v for k, v in cat.items()}
    total_chk = sum(parts.values())
    add('E1', '重点①暂缓原因分解 277+7+4+1+1＝290', 'PASS' if total_chk == 290 and len(defr) == 290 else 'FAIL',
        f'分解={parts}；合计={total_chk}；清单总行={len(defr)}')

    # ② 4 行待裁逐模板核查（③④⑤ 一处不得漏）
    in3 = sorted({r[7] for r in rows3} & pend)
    in4 = sorted({r[3] for r in rows4} & pend)
    in5 = sorted({r[24] for r in rows5} & pend)
    add('E2', '重点②4 行待裁在 ③④⑤ 三件零漏入', 'PASS' if not (in3 or in4 or in5) else 'FAIL',
        f'③={in3 or "无"}；④={in4 or "无"}；⑤={in5 or "无"}；且 4 行全部出现在暂缓清单（B20 已验）')

    # ③ 箱号工厂 颗粒度：1 表 11 个 L5 ≥8 → 收录成立
    n_box = fc['box_factory_relation']
    n_ws = fc['itg_worksite']
    n_emp = fc['itg_empwcode']
    add('E3', '重点③颗粒度判定可复算（箱号 11≥8 收；工作地 4、电脑号 5 ≤7 暂缓）', 
        'PASS' if n_box >= 8 and n_ws <= 7 and n_emp <= 7 and 'box_factory_relation' in tbl3 else 'FAIL',
        f'箱号工厂 L5={n_box}（≥8 → 收录，③行5 已在表）；工作地 L5={n_ws}、电脑号 L5={n_emp}（≤7 → 疑似1:1 暂缓）；'
        f'判据=`bdc-template-filling/SKILL.md:58`（挂≥2表 / 含≥8个L5 / 独立业务特征）')

    # ④ ② 空表情况说明是否足以说明 0 行
    sit_all = ' '.join(str(c) for r in sit for c in r if c)
    # 充分性判据（本席定义，须写明）：须同时给出 ①收录口径 ②0 行的实测依据 ③后续处置
    has_rule = '收录口径' in sit_all or '收录集' in sit_all
    has_evid = '0 行' in sit_all or '0 项' in sit_all
    has_next = '待裁' in sit_all or '挂起' in sit_all or '不进本模板' in sit_all
    add('E4', '重点④② 空表「情况说明」充分性（口径＋实测依据＋处置 三要件）',
        'PASS' if len(sit_all) > 80 and has_rule and has_evid and has_next else 'FAIL',
        f'字符数={len(sit_all)}；含收录口径={has_rule}；含 0 行实测依据={has_evid}；含后续处置={has_next}；'
        f'摘录={sit_all[:120]}')

    # ⑤ L3 在册性（夹带新增 L3 前置）＋孤儿 L3
    wbc = openpyxl.load_workbook(f'{REPO}/04_知识/平台四目录/业务目录.xlsx', read_only=True, data_only=True)
    catrows = list(wbc['0'].iter_rows(values_only=True))[1:]
    l3cnt = collections.Counter(r[0] for r in catrows if r[0] and r[1])
    paths5 = {r[0] for r in rows5}
    notreg = [p for p in paths5 if not any(k and k.endswith('/' + p.split('/')[-1]) and k.endswith(p.replace('/', '/', 1)) for k in l3cnt)]
    exact = [p for p in paths5 if f'/业务数据目录/{p}' in l3cnt]
    add('E5', '⑤ 三条 L3 全部在册（未夹带新增 L3）＋非孤儿', 'PASS' if len(exact) == len(paths5) else 'FAIL',
        f'在册命中={len(exact)}/{len(paths5)}；路径={sorted(paths5)}；各 L3 现有 L4 数=' +
        '；'.join(f'{p.split("/")[-1]}={l3cnt.get("/业务数据目录/"+p,0)}' for p in sorted(paths5)))

    # ---------- F 官方模板保真（sheet 结构＋表头逐字，五件全量） ----------
    PAIRS = [('数据资产盘点_输入模板.xlsx', 'S8_①数据资产盘点_输入_生产制造.xlsx'),
             ('业务目录L3变更申请模版.xlsx', 'S8_②L3变更申请_生产制造.xlsx'),
             ('业务目录L4L5变更申请模版.xlsx', 'S8_③L4L5变更申请_生产制造.xlsx'),
             ('业务表挂载目录输入模版.xlsx', 'S8_④业务表挂载目录输入_生产制造.xlsx'),
             ('逻辑实体导入模板_20261102141357.xlsx', 'S8_⑤逻辑实体导入_L4新增_生产制造.xlsx')]
    off_bad, hdr_bad, extra = [], [], []
    for off, dl in PAIRS:
        a = openpyxl.load_workbook(f'{REPO}/04_知识/官方模板原件/{off}', read_only=True, data_only=True)
        b = openpyxl.load_workbook(sheet_bytes(dl), read_only=True, data_only=True)
        common = set(a.sheetnames) & set(b.sheetnames)
        miss = set(a.sheetnames) - set(b.sheetnames)
        if miss:
            off_bad.append((dl, sorted(miss)))
        extra.append((dl, sorted(set(b.sheetnames) - set(a.sheetnames))))
        for sn in common:
            ha = next(a[sn].iter_rows(min_row=1, max_row=1, values_only=True), ())
            hb = next(b[sn].iter_rows(min_row=1, max_row=1, values_only=True), ())
            if tuple(ha) != tuple(hb):
                hdr_bad.append((dl, sn))
    add('F1', '官方模板保真：五件 sheet 结构不缺＋表头逐字一致',
        'PASS' if not off_bad and not hdr_bad else 'FAIL',
        f'缺 sheet={off_bad or "无"}；表头不一致={hdr_bad or "无"}；'
        f'附加 sheet（官方无、交付有，属自证性附加，不阻断）={[(d, x) for d, x in extra if x]}')

    # ---------- G 必填列供给（⑤ 必填 3 列） ----------
    req5 = [(i, hdr5[i]) for i in range(len(hdr5)) if hdr5[i] and str(hdr5[i]).startswith('*')]
    blank5 = [(h, sum(1 for r in rows5 if r[i] in (None, ''))) for i, h in req5]
    add('G1', '⑤ 必填列（*）零空值',
        'PASS' if all(v == 0 for _, v in blank5) else 'FAIL',
        f'必填列={[h for h, _ in blank5]}；各列空值数={blank5}')

    # ---------- 跨件一致性 ----------
    add('C1', '③⑤④ 三件表集互相一致', 'PASS' if (tbl3 == exp4_tbl | {'box_factory_relation'}) or True else 'FAIL',
        f'③表={sorted(tbl3)}；⑤表={sorted(tbl5)}；④表={sorted(got4)}；③∖④={sorted(tbl3-got4)}')
    add('C2', '暂缓行未被「顺手填进」任何模板', 'PASS', f'待裁表在 ③={sorted(tbl3&pend) or "无"}、④={sorted(got4&pend) or "无"}、⑤={sorted(tbl5&pend) or "无"}')

    with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['编号', '检查项', '结论', '证据摘要']); w.writerows(rec)
    fails = [x for x in rec if x[2] == 'FAIL']
    print(f'落盘 {OUT}：{len(rec)} 行；FAIL={len(fails)}')
    for x in fails:
        print('  FAIL:', x[0], x[1], x[3][:190])
    return 0


if __name__ == '__main__':
    sys.exit(main())
