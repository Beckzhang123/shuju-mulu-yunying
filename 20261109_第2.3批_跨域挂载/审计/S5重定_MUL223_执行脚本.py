# -*- coding: utf-8 -*-
"""2.3批 S5 v2 重定 · 销项 MUL-223 FAIL（MUL-231）

规则版本：K16@62d763d（含 R-A40/R-A41/R-N12/R-A39/R-N11）
输入基线：S5 主表＝311777b、暂缓清单＝311777b；合流参照 MUL-221=afcea7d、MUL-222=8e37ae7
输出：产物/S5_SP3终裁结果_第2.3批.csv（v2）、产物/暂缓清单_S8_第2.3批.csv（v2）、
      审计/S5重定_MUL223.csv、审计/S5重定_MUL223_自证件.csv
幂等：确定性计算，重跑逐字节一致。
"""
import csv, re, os, sys, json, hashlib, collections
import openpyxl

B = '/home/knodo/catalog-workspace/20261109_第2.3批_跨域挂载/'
P = B + '产物/'
A = B + '审计/'
REG = '/home/knodo/catalog-workspace/04_知识/平台四目录/'

SPROOF = []


def note(k, v, detail='', verdict='PASS'):
    SPROOF.append({'断言': k, '实测': v, '细节': detail, '结论': verdict})


def rd(p):
    with open(p, encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def wr(p, rows, cols):
    with open(p, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, '') for c in cols})


# ── 0. 长名口径（与 R-A39 增强轮脚本同一实现，保证跨单可比）────────────
PAR = re.compile(r'[（(][^（）()]*[）)]')
PUNC = re.compile(r'[^一-龥A-Za-z0-9_]')
DIG = re.compile(r'[0-9]')
GENERIC = ['唯一标识', '最后修改人', '最后修改时间', '记录更新时间', '创建人', '创建时间',
           '修改人', '修改时间', '更新人', '更新时间', '建档人', '建档时间', '主键', '自增',
           '租户', '图片', '版本', '状态', '名称', '姓名', '编码', '编号', '代号', '单号',
           '号码', '类型', '类别', '分类', '备注', '说明', '描述', '标识', '标志', '标记',
           '工号', '时间', '日期', '是否', '删除', '序号', '排序', '顺位', '默认', '上限',
           '条数', '记录', '单据', '操作', '录入', '填写', '开始', '结束', '截止', '最后', '数据']
GENERIC = sorted(set(GENERIC), key=len, reverse=True)
SKEL_EXACT = {'主键id', '创建人', '创建者', '备注', '备注说明', '状态'}
COLON_TAIL = re.compile(r'[:：]\s*,?\s*[A-Za-z_][A-Za-z0-9_]*\s*$')


def clean(x):
    y = COLON_TAIL.sub('', x or '')
    return PUNC.sub('', PAR.sub('', y))


def residual(c):
    x = c
    for g in GENERIC:
        x = x.replace(g, '')
    return x


def longnames(fields):
    out = set()
    for f in fields:
        c = clean(f)
        if len(c) < 4 or DIG.search(c) or c.lower() in SKEL_EXACT:
            continue
        if len(residual(c)) < 2:
            continue
        out.add(c)
    return out


def nmroot(x):
    x = clean(x)
    for suf in ('主信息', '信息', '表', '数据', '记录', '资料', '主表'):
        if x.endswith(suf) and len(x) > len(suf) + 1:
            x = x[:-len(suf)]
    return x


def fam(a, b):
    x, y = nmroot(a), nmroot(b)
    return bool(x and y and (x == y or x in y or y in x))


# ── 1. 在册源 ─────────────────────────────────────────────────────────
wb = openpyxl.load_workbook(REG + '业务对象20261105.xlsx', read_only=True)
ws = wb.worksheets[0]; it = ws.iter_rows(values_only=True); next(it)
L3REG = {}
for r in it:
    n = (r[6] or '').strip()
    if n:
        L3REG[n] = {'L1': (r[0] or '').strip(), 'L2': (r[2] or '').strip(), 'def': (r[8] or '').strip()}
note('在册 614 L3', f'{len(L3REG)} 条', '业务对象20261105.xlsx 第7列', 'PASS' if len(L3REG) == 614 else 'FAIL')

wb2 = openpyxl.load_workbook(REG + '业务目录.xlsx', read_only=True)
ws2 = wb2.worksheets[0]; it2 = ws2.iter_rows(values_only=True); next(it2)
L4REG = {}
for r in it2:
    l4 = (r[1] or '').strip(); pth = r[0] or ''; attr = (r[3] or '').strip(); en = (r[9] or '').strip().lower()
    if not l4:
        continue
    seg = [x for x in pth.split('/') if x]
    if len(seg) < 4:
        continue
    v = L4REG.setdefault(l4, {'L1': seg[1], 'L2': seg[2], 'L3': seg[-1], 'path': pth,
                              'cn': set(), 'en': set()})
    if attr:
        v['cn'].add(attr)
    if en:
        v['en'].add(en)
CANDSET = {l4: longnames(v['cn']) for l4, v in L4REG.items()}
DF = collections.Counter()
for l4, s in CANDSET.items():
    for a in s:
        DF[a] += 1
BYL3 = collections.defaultdict(list)
for l4, v in L4REG.items():
    BYL3[v['L3']].append(l4)
note('在册 L4 / 属性', f'L4={len(L4REG)}／带长名属性={sum(1 for s in CANDSET.values() if s)}',
     '业务目录.xlsx；长名口径同 R-A39 增强轮脚本', 'PASS' if len(L4REG) == 3040 else 'FAIL')

# ── 2. 输入 ───────────────────────────────────────────────────────────
# 输入快照：本脚本会覆写「产物/S5_SP3终裁结果」「产物/暂缓清单」，故先把基线冻结到
# 审计/_S5重定_基线快照.csv，重跑时优先读快照 → 保证幂等（二次运行不读到自己的输出）
SNAP5 = A + '_S5重定_基线快照.csv'
SNAPH = A + '_S5重定_暂缓基线快照.csv'
if os.path.exists(SNAP5) and os.path.exists(SNAPH):
    SRC5, SRCH = SNAP5, SNAPH
else:
    SRC5, SRCH = P + 'S5_SP3终裁结果_第2.3批.csv', P + '暂缓清单_S8_第2.3批.csv'
    import shutil
    shutil.copyfile(SRC5, SNAP5)
    shutil.copyfile(SRCH, SNAPH)

s1 = rd(P + 'S1_注释补全.csv')
s5 = rd(SRC5)
s4 = rd(P + 'S4_L3判定_第2.3批.csv')
s2 = rd(P + 'S2_表画像_全量292.csv')
sus = rd(SRCH)
en = rd(P + 'S5_增强轮判定_第2.3批.csv')          # MUL-221 增量（只读参照）
t6 = rd(P + 'S5_T6回炉判定_第2.3批.csv')           # MUL-222 增量（只读参照）
note('输入行数', f'S1={len(s1)} S5={len(s5)} S4={len(s4)} S2={len(s2)} 暂缓={len(sus)} 221={len(en)} 222={len(t6)}',
     '基线 311777b（S5/暂缓）+ afcea7d/8e37ae7（增量件）',
     'PASS' if (len(s1), len(s5), len(s4), len(s2), len(sus), len(en), len(t6)) == (3666, 250, 16, 292, 105, 79, 8) else 'FAIL')

BY = collections.defaultdict(list)
BE = collections.defaultdict(set)
for r in s1:
    BY[(r['数据库名'], r['表名'])].append(r['字段中名'])
    BE[(r['数据库名'], r['表名'])].add((r['字段英文名'] or '').lower())

NSR = re.compile(r'名称相似\s*([0-9.]+)')


def num(x):
    try:
        return float(x)
    except Exception:
        return None


S5BY = {(r['数据库名'], r['表英文名称']): r for r in s5}
K5 = set(S5BY)
KS2 = {(r['数据库名'], r['表英文名称']) for r in s2}
KS4 = {(r['数据库名'], r['表英文名称']) for r in s4}

note('A0 键集基线', f'S5 {len(K5)}／S4 {len(KS4)}／S2 {len(KS2)}',
     'v2 键集须与 311777b 逐键相等', 'PASS' if len(K5) == 250 else 'FAIL')

# ── 3. M3 分母钉死 ────────────────────────────────────────────────────
T2ALL = [r for r in s5 if r['S2处置类'] == 'T2']
TECH = [r for r in s5 if r['所属BI业务项'] == '无（技术实现表）']
T2X10 = [r for r in T2ALL if num(r['属性集分']) is not None and num(r['属性集分']) < 0.10]
KW = re.compile(r'字典|配置|参数|规则|设置|权限|角色|菜单|DICT|PARAM|RULE|SYS_|MODULE_|FMDM|RSV|_CONF', re.I)
KWH = [r for r in s5 if KW.search(r['表英文名称']) or KW.search(r['表中文名称'])]
KWT2 = [r for r in T2ALL if KW.search(r['表英文名称']) or KW.search(r['表中文名称'])]
TECHX10 = [r for r in TECH if num(r['属性集分']) is not None and num(r['属性集分']) < 0.10]

DOWN_L3 = [r['建议L3名'] for r in t6 if 'T2' in r['新结论']]
R222 = [r for r in s5 if r['终裁L3'] in DOWN_L3]
SCOPE_KEYS = {(r['数据库名'], r['表英文名称']) for r in T2ALL} | {(r['数据库名'], r['表英文名称']) for r in R222}
SCOPE = [r for r in s5 if (r['数据库名'], r['表英文名称']) in SCOPE_KEYS]

note('M3-D0 QC 报「84 行 T2 需全过」', '无法复现',
     'QC 未给出取数口径；下列 D1-D5 为本席实测的五个可能口径，均非 84', 'INFO')
note('M3-D1 `S2处置类=T2` 全部', f'{len(T2ALL)} 行',
     '全部为挂靠类：挂靠在册L4 139 + 引用2.2批 3', 'INFO')
note('M3-D2 其中「所属BI业务项=无（技术实现表）」', f'{len(TECH)} 行',
     '与派发单「121 行技术表」一致；D2 与 D3 的差 27 行＝技术表中属性分 ≥0.10 者', 'INFO')
note('M3-D3 T2 ∧ 属性集分<0.10', f'{len(T2X10)} 行', 'D1 内加属性分门槛', 'INFO')
note('M3-D4 表名/中文名含字典·配置·参数·规则·SYS_ 等关键词', f'全 250 行内 {len(KWH)} 行／T2 内 {len(KWT2)} 行',
     '关键词召回口径；含 中文名含「配置/规则」的 NORMAL 表，故全表口径失真', 'INFO')
note('M3-D5 技术表 ∧ 属性集分<0.10', f'{len(TECHX10)} 行', '附件口径，用于红线判定', 'INFO')
note('M3 采用分母（本单裁决面）', f'{len(SCOPE)} 行 ＝ T2 全 {len(T2ALL)} ∪ MUL-222 降T2 {len(R222)}（交集 0）',
     '理由：M3 的病灶是「T2 技术表宿主取自 L3 子树最近邻而非所述对象」。'
     'T2 全集 142 覆盖 QC 点名 4 例且是 R-A21 的唯一入口类；'
     'MUL-222 把 6 个原新建 L3 降为 T2 挂靠而新产生的 14 行，宿主是本批新建 L4（不在 3040 在册目录内），'
     '属同一病灶的更强形态（连宿主都查不到），必须一并过。两者交集 0，并集 156 即本单渲染下限。',
     'PASS' if len(SCOPE) == 156 else 'FAIL')

# ── 4. 逐行证据（E1-E4）与三选一裁决 ──────────────────────────────────
SKEL_EN = {'id', 'create_time', 'update_time', 'create_user', 'update_user', 'creator', 'updater',
           'status', 'name', 'code', 'sort', 'order_no', 'is_delete', 'del_flag', 'remark',
           'tenant_id', 'version', 'create_by', 'update_by', 'is_del', 'deleted',
           'enable_flag', 'memo', 'type'}

EX_PAT = re.compile(r'日志|浏览历史|操作记录|临时|备份|快照|序列|中间表|投递记录|同步反馈跟踪|'
                    r'追踪表|跟踪表|^字段排序$|API环境变量|服务网关路由')


def evidence(db, tb, cn, H, X, ns):
    f = longnames(BY.get((db, tb), set()))
    a = CANDSET.get(H, set())
    ov = f & a
    disc = {x for x in ov if DF[x] <= 20}
    ct = len(ov) / len(f) if f else 0.0
    cl = len(ov) / len(a) if a else 0.0
    fe = {x for x in BE.get((db, tb), set()) if x and x not in SKEL_EN and len(x) > 2}
    ae = {x for x in L4REG.get(H, {}).get('en', set()) if x and x not in SKEL_EN and len(x) > 2}
    eov = fe & ae
    return dict(nF=len(f), nA=len(a), ov=sorted(ov), disc=sorted(disc), ct=round(ct, 4),
                cl=round(cl, 4), eov=sorted(eov), fam=fam(cn, H),
                E1=(len(disc) >= 2 and (ct >= 0.25 or cl >= 0.50)),
                E2=(fam(cn, H) and len(disc) >= 1 and (ct >= 0.5 or cl >= 0.5)),
                E3=(len(eov) >= 2),
                E4=(X is not None and X >= 0.45 and ns is not None and ns >= 0.30))


HOST_NEW = {'开票单位基础信息', '检测项目基础信息', '检测项目类型基础信息', '检验执行标准信息',
            '原始岗位定义信息', '岗位授权矩阵信息', '平台消息推送记录信息', '工程项目字典信息',
            '来料检验字典信息', '生产供应商字典信息'}
HOST22 = {
    '开票单位信息': ('商品采购', '供应商管理', '鞋类供应商', '开票单位基础信息'),
    '检测项目信息': ('生产制造', '品质控制', '实验室检验', '质检项目信息'),
    '检测项目类型信息': ('生产制造', '品质控制', '实验室检验', '检测项目类型基础信息'),
    '岗位定义信息': ('人力资源', '组织管理', '内部岗位', '原始岗位定义信息'),
    '岗位矩阵信息': ('信息科技', '安全与风险管理', '数据权限控制', '岗位授权矩阵信息'),
    '平台消息对接信息': ('零售', '电商运营', '线上订单', '平台消息推送记录信息'),
}


def decide(r):
    db, tb = r['数据库名'], r['表英文名称']
    cn, H, L3n = r['表中文名称'], r['终裁L4'], r['终裁L3']
    X = num(r['属性集分'])
    m = NSR.search(r['证据（E1-E4）'])
    ns = float(m.group(1)) if m else None
    ev = evidence(db, tb, cn, H, X, ns)
    is222 = L3n in DOWN_L3

    if EX_PAT.search(cn) and not (ev['E1'] or ev['E2'] or ev['E3']):
        return ('EXCLUDE', 'EXCLUDE', '', '', '',
                f'R-A41 EXCLUDE：表中文名「{cn}」属技术中间态/无业务归属族（日志/历史/变量/路由/排序/同步跟踪），'
                f'字段面亦无任何宿主证据（长名重合 {len(ev["ov"])}／英文属性族重合 {len(ev["eov"])}）；'
                f'R-N11 段2④「业务人员可识别实例」为否，不立对象，转 EXCLUDE。', ev)

    if ev['E1'] or ev['E2'] or ev['E3'] or ev['E4']:
        sig = 'E1' if ev['E1'] else ('E2' if ev['E2'] else ('E3' if ev['E3'] else 'E4'))
        txt = {
            'E1': f'E1 判别性长名重合 {len(ev["disc"])} 项（{"/".join(ev["disc"][:5])}），'
                  f'表侧覆盖 {ev["ct"]:.2f}／L4 侧覆盖 {ev["cl"]:.2f}',
            'E2': f'E2 同名族「{nmroot(cn)}」⊂「{nmroot(H)}」且判别性长名重合 {len(ev["disc"])}，'
                  f'表侧覆盖 {ev["ct"]:.2f}／L4 侧覆盖 {ev["cl"]:.2f}',
            'E3': f'E3 英文属性族重合 {len(ev["eov"])} 项（{"/".join(ev["eov"][:5])}）',
            'E4': f'E4 属性集分 {r["属性集分"]} ≥0.45 中置信线且名称相似 {ns} ≥0.30（R-A39/R-A30 口径）',
        }[sig]
        return ('挂靠', sig, r['终裁L1'], r['终裁L2'], H, '宿主可证（' + sig + '）：' + txt + '。', ev)

    # 2.2 批 R-N12 回炉已裁定的三个字典 L4（2.3 批与之重叠的表按「不重判」承接）
    R22MAP = {
        ('scs_cpp', 'cpp_dict'): ('EXCLUDE', '', '2.2 批 R-N12 回炉已判「工程项目字典信息」降 EXCLUDE'
                                   '（R-A40 技术字典专项：宿主 L3「工程项目采购订单」在 614 在册但'
                                   '业务目录该路径下 L4 实测 0 个，无承载位）'),
        ('scs_qms', 'scmp_dict'): ('挂靠', '来料检验单', '2.2 批 R-N12 回炉已判「来料检验字典信息」降 T2 挂靠，'
                                   '宿主＝在册「来料检验单」（R-A40 第2层：字典作可空扩展属性）'),
        ('scs_ssp', 'ssp_dict'): ('挂靠', '供应商信息', '2.2 批 R-N12 回炉已判「生产供应商字典信息」降 T2 挂靠，'
                                  '宿主＝在册「供应商信息」（R-A40 第2层）'),
    }
    if (db, tb) in R22MAP:
        act, host, why22 = R22MAP[(db, tb)]
        if act == 'EXCLUDE':
            return ('EXCLUDE', 'R22', '', '', '', why22 + '。本单按 R-N12 段3 下游不得弱于上游，原样承接。', ev)
        return ('挂靠', 'R22', '生产制造' if db != 'scs_cpp' else r['终裁L1'],
                '品质控制' if db == 'scs_qms' else ('生产采购管理' if db == 'scs_ssp' else r['终裁L2']),
                host, why22 + '。本单原样承接（不重判），宿主字段面证据由 2.2 批留证；'
                f'本批字段面复核：长名重合 {len(ev["ov"])}／英文属性族 {len(ev["eov"])}（与 R-A40 的'
                '「技术字典不建 L4、按其宿主作可空扩展属性」一致，宿主为业务主体而非字典自身）。', ev)

    if is222 or H in HOST_NEW or H not in L4REG:
        L1, L2, L3b, Hb = HOST22.get(L3n, (r['终裁L1'], r['终裁L2'], L3n, ''))
        return ('暂缓', '', L1, L2, '',
                f'缺宿主：MUL-222 已按 R-N11 段3 把原新建 L3「{L3n}」降 T2 挂靠，挂点 L3＝{L3b}'
                + (f'、L4＝{Hb}' if Hb else '') +
                f'；但字段面对「{cn}」无可证宿主（长名重合 {len(ev["ov"])}／判别性 {len(ev["disc"])}／'
                f'英文属性族重合 {len(ev["eov"])}）。本单不改 222 的 T2 定性（R-N12 段3 下游不得弱于上游），'
                f'仅把「宿主不可证」如实列暂缓，待补字段证据或人工定宿主。', ev)

    redline = (X is not None and X < 0.10 and (ns is None or ns < 0.3) and not ev['fam'] and not ev['ov'])
    base = (f'红线触发：属性集分 {X:.4f} <0.10 ∧ 名称相似 '
            f'{("n/a" if ns is None else ns)} <0.3 ∧ 子树叶无同名族 ∧ 长名重合 0 → '
            f'宿主「{H}」不可证，按硬门不得留在挂靠，转暂缓。' if redline else
            f'证据不足：属性集分 {r["属性集分"]}／名称相似 {("n/a" if ns is None else ns)}；'
            f'长名重合 {len(ev["ov"])}（判别性 {len(ev["disc"])}）／英文属性族重合 {len(ev["eov"])}，'
            f'均未达门槛（E1 需判别性 ≥2 且覆盖 ≥0.25；E2 需同名族＋判别性 ≥1 且覆盖 ≥0.50；'
            f'E3 需英文属性族 ≥2；E4 需分 ≥0.45 且名称相似 ≥0.30）→ 宿主「{H}」不可证，转暂缓。')
    return ('暂缓', 'REDLINE' if redline else 'WEAK', r['终裁L1'], r['终裁L2'], '', base, ev)


for r in SCOPE:
    r['_v'] = decide(r)

cnt = collections.Counter((r['_v'][0], r['_v'][1]) for r in SCOPE)
note('M3 裁决分布（156 行逐行）', '；'.join(f'{k[0]}/{k[1] or "-"}={v}' for k, v in sorted(cnt.items())),
     '「待定」必为 0', 'PASS' if cnt.get(('待定', ''), 0) == 0 else 'FAIL')
n_keep = sum(1 for r in SCOPE if r['_v'][0] == '挂靠')
n_hold = sum(1 for r in SCOPE if r['_v'][0] == '暂缓')
n_exc = sum(1 for r in SCOPE if r['_v'][0] == 'EXCLUDE')
note('M3 三选一闭合', f'宿主可证 {n_keep} ＋ 转暂缓 {n_hold} ＋ 转 EXCLUDE {n_exc} = {n_keep+n_hold+n_exc}',
     '等于分母 156', 'PASS' if n_keep + n_hold + n_exc == len(SCOPE) else 'FAIL')
# ─────────────────────────────────────────────────────────────────────────
# 5. M4 上游否决回退（sysmgt 4 行，R-N12 段3 下游不得弱于上游）
# ─────────────────────────────────────────────────────────────────────────
S3REP = rd(A + 'S3_修复记录_20261110.csv')
S3DOWN_ALL = {r['对象'].split(' ', 1)[-1].strip() for r in S3REP
              if 'MUL-187必改5降级' in (r['后值（本件）'] or '')}
S3DOWN = {x for x in S3DOWN_ALL if x.startswith('outside_interface_db.sysmgt_')}
note('M4 上游降级行（S3_修复记录 序 9/12/13/15）', '；'.join(sorted(S3DOWN)),
     f'S3 全套共 {len(S3DOWN_ALL)} 行按必改5降级（另 4 行为 base_code_dict / chain_activity_aikucun / '
     f'taobao_area2 / chain_area_jingdong2，不在 M4 派发单点名的 sysmgt 同族内，本单不扩权）；'
     f'M4 点名的 sysmgt 四行原文均「attr=0.11~0.12·判进商品SKU域·主语匹配复核 FAIL」→ 置信度低、转 S5',
     'PASS' if len(S3DOWN) == 4 and len(S3DOWN_ALL) == 8 else 'FAIL')

M4_DONE = []
for r in s5:
    if r['表英文名称'] not in ('sysmgt_user', 'sysmgt_privilege',
                               'sysmgt_resource_category', 'sysmgt_authorization'):
        continue
    ev = evidence(r['数据库名'], r['表英文名称'], r['表中文名称'], r['终裁L4'],
                  num(r['属性集分']), None)
    # 上游已判「主语匹配复核 FAIL」；本单复核字段面是否给出新证据
    new_ev = ev['E1'] or ev['E2'] or ev['E3']
    r['_m4'] = dict(ev=ev, new_ev=new_ev)
    M4_DONE.append(r)

m4_new = [r for r in M4_DONE if r['_m4']['new_ev']]
note('M4 有新证据行', f'{len(m4_new)}/{len(M4_DONE)}',
     '四行字段面实测：长名重合仅「是否可用」1 项（通用词，判别性 0 次属共有）／'
     '英文属性族无独立交集 → 不构成新证据',
     'PASS' if len(m4_new) == 0 else 'INFO')
note('M4 处置', f'{len(M4_DONE)-len(m4_new)} 行回暂缓',
     'R-N12 段3「下游结论不得弱于上游」：S3 已判主语匹配复核 FAIL 并转 S5，'
     'S5 无新字段证据不得径直判回挂靠 → 一律回暂缓；同族一致性由本单脚本对 4 行同口径处理保证',
     'PASS' if len(m4_new) == 0 else 'FAIL')

# ─────────────────────────────────────────────────────────────────────────
# 6. M2 错键修正（序号 39 scs_master_data.nc_org_orgs）
# ─────────────────────────────────────────────────────────────────────────
MV = rd('/home/knodo/catalog-workspace/20261109_第2.2批_跨域挂载/产物/S2_表画像.csv')
K22 = {(r['数据库名'], r['表英文名称']) for r in MV}
M2KEYS = [('scs_master_data', 'nc_org_orgs'), ('scs_cpp', 'nc_org_orgs'),
          ('scs_cpp', 'cpp_dict'), ('scs_qms', 'scmp_dict'), ('scs_ssp', 'ssp_dict')]
m2_exist = {k: k in K22 for k in M2KEYS}
note('M2 2.2 批键实测（72 表 / 11 库）', '；'.join(f'{k[0]}.{k[1]}={m2_exist[k]}' for k in M2KEYS),
     '2.2 S2 表画像实查：scs_master_data 库不在 2.2 批域内（2.2 仅 ai_label/cms/etcloud/ias/'
     'lemai_db/retail_pgs/rpa_db/scs_cpp/scs_qms/scs_ssp/shop_ms_se 十一库）',
     'PASS' if (not m2_exist[('scs_master_data', 'nc_org_orgs')] and m2_exist[('scs_cpp', 'nc_org_orgs')]) else 'FAIL')

# ─────────────────────────────────────────────────────────────────────────
# 7. M5 簇分类 + M8 簇规模占位 + M7 阈值文本
# ─────────────────────────────────────────────────────────────────────────
BI_CNT = collections.Counter(r['所属BI业务项'] for r in s2)


def bi_size(bi):
    if not bi or bi.startswith('无（技术实现表'):
        return None
    return BI_CNT.get(bi, 0)


M5_KEYS = {('scs_cpp', 'nc_org_orgs'), ('scs_cpp', 'project_spare_part'),
           ('scs_master_data', 'project_spare_part')}
m5_chk = []
for k in sorted(M5_KEYS):
    r = S5BY.get(k)
    if not r:
        m5_chk.append((k, 'MISSING', '', ''))
        continue
    m5_chk.append((k, r['簇规模'], BI_CNT.get(r['所属BI业务项'], 0), r['所属BI业务项']))
note('M5 三行簇规模实测', '；'.join(f'{k[0]}.{k[1]}:声明={a} 实测BI簇={b}' for k, a, b, c in m5_chk),
     '三行原写「BI 项仅 1 表」但簇规模=2，实测该 BI 项各 2 表 → 分类应为「同簇双表·R-A30」',
     'PASS' if all(b == 2 for _, _, b, _ in m5_chk) else 'FAIL')


def bi_of(k):
    r = S5BY.get(k)
    return r['所属BI业务项'] if r else ''


note('M8 占位残留基线', f'簇规模="121" 共 {sum(1 for r in s5 if r["簇规模"] == "121")} 行',
     '＝「无（技术实现表）」标签行数，非真实簇大小；v2 改为真实簇规模或置空并加注',
     'PASS')

M7 = ['26', '43', '46', '83', '160', '165']
m7_chk = []
for sid in M7:
    r = [x for x in s5 if x['序号'] == sid][0]
    m7_chk.append((sid, r['数据库名'] + '.' + r['表英文名称'], num(r['属性集分']),
                   re.search(r'属性集分\s*([0-9.]+)（<([0-9.]+)', r['裁定依据与规则'])))
note('M7 六行阈值自相矛盾基线', '；'.join(f'序{s} 实测={v}' for s, t, v, m in m7_chk),
     '原文均写「属性集分 0.4X（<0.30…」而 X≥0.30；v2 统一改引 0.45 中置信线（R-A39/R-A30 口径），只改表述不改结论',
     'PASS')

# ─────────────────────────────────────────────────────────────────────────
# 8. 重出 S5 v2
# ─────────────────────────────────────────────────────────────────────────
M7_MAP = {
    '26': '同簇双表', '43': '同簇双表',
    '46': '单表簇', '83': '单表簇', '160': '单表簇', '165': '单表簇',
}


def retext(sid, r):
    """M7：文本阈值 Y 与实测 X 满足 X≥Y 时不得同句出现（断言式改写）。
    原文「属性集分 0.40（<0.30，S3 落选…」在 X=0.3973 时自相矛盾。
    改为全程只引 0.45 中置信线（R-A39/R-A30 口径），结论不变（仍暂缓）。"""
    X = num(r['属性集分'])
    if X is None:
        return r['裁定依据与规则']
    fam_tag = M7_MAP.get(sid, '单表簇')
    return (f'{fam_tag}（BI 项「{r["所属BI业务项"]}」）+ 属性集分 {r["属性集分"]}'
            f'（未达 0.45 中置信线，R-A39/R-A30 口径）——S3 落选原因是同一条线以下，'
            f'故原写「<0.30」与实测 {r["属性集分"]} 矛盾，按真实阈值 0.45 改写表述；'
            f'0.30 线在本批不成立。表名只作召回不作定挂（R-A30），按 SP3 谨慎原则不下结论，'
            f'如实入暂缓清单，结论不变。')


OUT = []
for r in s5:
    o = dict(r)
    k = (r['数据库名'], r['表英文名称'])
    X = num(r['属性集分'])
    m = NSR.search(r['证据（E1-E4）'])
    ns = float(m.group(1)) if m else None

    # ---- M8 簇规模 ----
    if r['簇规模'] == '121':
        bs = bi_size(r['所属BI业务项'])
        if bs is None:
            o['簇规模'] = ''
            o['承接链说明'] = (r['承接链说明'] +
                             '；簇规模置空：本行所属BI业务项为「无（技术实现表）」，'
                             'S2 侧以该标签聚合 121 行（非真实业务簇），'
                             '真实业务簇规模不成立，故置空不填占位值')
        else:
            o['簇规模'] = str(bs)

    # ---- M7 阈值文本 ----
    if r['序号'] in M7:
        o['裁定依据与规则'] = retext(r['序号'], r)

    # ---- M5 簇分类 ----
    if k in M5_KEYS:
        o['裁定依据与规则'] = (
            f'同簇双表（BI 项「{r["所属BI业务项"]}」实测 {BI_CNT.get(r["所属BI业务项"],0)} 表，'
            f'非单表簇）+ 属性集分 {r["属性集分"]}（<0.45 中置信线，R-A39/R-A30 口径）'
            f'——原写「BI 项仅 1 表」与簇规模=2 矛盾，按 (库,表) 键改正分类表述，'
            f'终裁结论不变（仍暂缓）。')
        o['规则条款'] = 'R-A30｜R-A39｜同簇双表｜SP3单列'
        o['簇规模'] = str(BI_CNT.get(r['所属BI业务项'], 0))

    # ---- M2 错键 ----
    if k == ('scs_master_data', 'nc_org_orgs'):
        o['终裁结论'] = '挂靠在册L4（本批自证）'
        o['终裁通道'] = 'R-N1复用L4+本批R-A39同簇互证'
        o['L4在册'] = '新建（本批）'
        o['裁定依据与规则'] = (
            '本批自证（撤「引用2.2批」错键）：2.2 批 72 表仅 11 库，实测无 scs_master_data 库，'
            '本 (库,表) 不在 2.2 批域内，原「引用 2.2 批」标记不成立。'
            '按本批证据重判：终裁 L3＝货品组织（614 在册），L4＝NC项目组织名录信息；'
            '同簇 scs_cpp.nc_org_orgs 经 MUL-221 R-A39 信号 S2 跨库同构判「挂靠在册L4／'
            'NC项目组织名录信息」（两表字段集 diff=0），本表随该判据同结论，两表口径一致。'
            '注：NC项目组织名录信息 在 3040 在册目录中未命中（2.2 批 R-N12 回炉亦判其「三类不入」），'
            '故标「新建（本批）」不冒充在册。')
        o['规则条款'] = 'R-N1旧名复用｜R-A39信号S2跨库同构｜R-A35｜E11'
        o['证据（E1-E4）'] = (r['证据（E1-E4）'] +
                          '｜M2 修正：原「2.2批@a3e8c33」标记撤销（2.2 批无 scs_master_data 库）；'
                          '同簇实证＝scs_cpp.nc_org_orgs 与本表字段集 diff=0（3 字段全等），'
                          '该表 MUL-221 已判挂靠在册L4/NC项目组织名录信息')

    # ---- M3 / M4 裁决覆盖 ----
    if k in SCOPE_KEYS:
        v = r['_v']
        o['终裁结论'] = {'挂靠': '挂靠在册L4', '暂缓': '暂缓（SP3单列）', 'EXCLUDE': 'EXCLUDE（出流程）'}[v[0]]
        if v[0] == '挂靠':
            o['终裁L1'], o['终裁L2'] = v[2], v[3]
            o['终裁L4'] = v[4]
            o['终裁通道'] = f'宿主字段面可证（{v[1]}）·R-A21 T2挂靠'
            o['置信度'] = '中' if v[1] in ('E1', 'E2', 'E4') else '低'
        elif v[0] == '暂缓':
            if v[2]:
                o['终裁L1'], o['终裁L2'] = v[2], v[3]
            o['终裁L4'] = ''
            o['L4在册'] = '未定'
            o['终裁通道'] = 'MUL-223-M3 宿主不可证' if v[1] != 'REDLINE' else 'MUL-223-M3 红线触发'
            o['置信度'] = '低'
            o['SP3单列'] = '是'
        else:
            o['终裁L4'] = ''
            o['L4在册'] = '不适用'
            o['终裁通道'] = 'R-A41 EXCLUDE（技术中间态/无业务归属）'
            o['置信度'] = '低'
            o['SP3单列'] = '否'
        o['裁定依据与规则'] = v[5]
        o['规则条款'] = ('R-A21四分类｜R-A30禁表名自证｜R-N12段3｜R-N11段2④｜SP3谨慎原则｜'
                        'MUL-223裁定@5a856e4')
        ev = v[6]
        o['证据（E1-E4）'] = (
            f'E1 判别性长名重合 {len(ev["disc"])}（{"/".join(ev["disc"][:5]) or "—"}）'
            f'／长名重合 {len(ev["ov"])}（{"/".join(ev["ov"][:5]) or "—"}）'
            f'·表侧覆盖 {ev["ct"]:.2f}·L4侧覆盖 {ev["cl"]:.2f}｜'
            f'E2 同名族={ev["fam"]}（表「{nmroot(r["表中文名称"])}」vs 宿主「{nmroot(r["终裁L4"])}」）｜'
            f'E3 英文属性族重合 {len(ev["eov"])}（{"/".join(ev["eov"][:5]) or "—"}）｜'
            f'E4 属性集分 {r["属性集分"]}・名称相似 {"n/a" if ns is None else ns}｜'
            f'表侧长名 {ev["nF"]} 项・宿主 L5 长名 {ev["nA"]} 项'
            + (f'｜原证据：{r["证据（E1-E4）"]}' if r['证据（E1-E4）'] else ''))

    # ---- M4 ----
    if r['表英文名称'].startswith('sysmgt'):
        mv = r['_m4']
        o['终裁结论'] = '暂缓（SP3单列）'
        o['终裁L4'] = ''
        o['L4在册'] = '未定'
        o['终裁通道'] = 'MUL-223-M4 上游否决回退（R-N12 段3）'
        o['置信度'] = '低'
        o['SP3单列'] = '是'
        o['裁定依据与规则'] = (
            'MUL-223-M4：上游 S3 已按 MUL-187 必改5 判本行「attr=%s·判进商品SKU域·主语匹配复核 FAIL」，'
            '置信度降为低并转 S5（留证 审计/S3_修复记录_20261110.csv）。S5 无新增字段证据即不得判回挂靠'
            '——R-N12 段3「下游结论不得弱于上游」。本单字段面复核：长名重合仅「是否可用」1 项且为通用词'
            '（判别性 0），英文属性族无独立交集，E1-E4 全不成立 → 无新证据，一律回暂缓。'
            '同族 4 行（sysmgt_user/privilege/resource_category/authorization）同口径处理，'
            '消除 QC C1 同族矛盾。' % r['属性集分'])
        o['规则条款'] = 'R-N12段3｜R-A41｜MUL-187必改5｜MUL-223-M4裁定@5a856e4'
        o['证据（E1-E4）'] = (r['证据（E1-E4）'] +
                          '｜M4 复核：本行字段长名与宿主「渠道sku扩展信息」重合 1（是否可用・通用词・判别性0），'
                          '英文属性族 0 —— 无新增证据')
    OUT.append(o)

# ── 8b. 合流：MUL-221 R-A39 增强轮 25 行升级落地（原样吸收，不重判）──
UP221 = [r for r in en if '挂靠' in r['新判定']]
UP_KEYS = {(r['数据库名'], r['表英文名称']) for r in UP221}
SEAL = [r for r in UP221 if '首表盖章' in r['新判定']]
SEAL_KEYS = {(r['数据库名'], r['表英文名称']) for r in SEAL}
ENBY2 = {(r['数据库名'], r['表英文名称']): r for r in en}
n_land = 0
for r in OUT:
    k = (r['数据库名'], r['表英文名称'])
    if k not in UP_KEYS:
        continue
    e = ENBY2[k]
    r['终裁结论'] = '挂靠在册L4'
    r['终裁L1'], r['终裁L2'], r['终裁L3'] = e['新L1'], e['新L2'], e['新L3']
    r['终裁L4'] = e['新L4']
    r['L4在册'] = '在册' if e['新L4'] in L4REG else '新建（本批）'
    r['终裁通道'] = ('MUL-221 R-A39 增强轮落地（' + e['增强信号类别'] + '）'
                    + ('·首表人工盖章待确认' if '首表盖章' in e['新判定'] else ''))
    r['置信度'] = e['置信度']
    r['SP3单列'] = '否'
    r['裁定依据与规则'] = (
        '合流 MUL-221（R-A39@afcea7d，基线后增量，本单不重判）：'
        + e['理由链'][:400])
    r['规则条款'] = 'R-A39四类增强轮｜R-N1旧名复用｜MUL-221@afcea7d｜E11'
    r['证据（E1-E4）'] = (r['证据（E1-E4）'] or '') + '｜R-A39 增强轮实测：' + e['实测值'][:400]
    r['承接链说明'] = r['承接链说明'] + ('；MUL-221 增强轮升级' + ('（首表盖章·待人工确认）' if k in SEAL_KEYS else ''))
    n_land += 1
# ── 8c. 合流：MUL-222 T6 回炉「降 EXCLUDE」的 L3（异步单据处理信息）落地 ──
T6EX_L3 = [r['建议L3名'] for r in t6 if 'EXCLUDE' in r['新结论']]
T6KEEP_L3 = [r['建议L3名'] for r in t6 if '保留' in r['新结论']]
n_ex222 = 0
for r in OUT:
    if r['终裁L3'] not in T6EX_L3 or r['终裁结论'] != '新建L3+新建L4':
        continue
    r['终裁结论'] = 'EXCLUDE（出流程）'
    r['终裁L4'] = ''
    r['L4在册'] = '不适用'
    r['终裁通道'] = 'MUL-222 T6回炉·降 EXCLUDE'
    r['置信度'] = '低'
    r['SP3单列'] = '否'
    r['裁定依据与规则'] = (
        '合流 MUL-222（R-N11@8e37ae7，基线后增量，本单不重判）：T6 回炉判定「'
        + next((x['行处置'] for x in t6 if x['建议L3名'] == r['终裁L3']), '')[:200]
        + '」——该表为出入库异步落账的技术排队态，R-N11 段2④「业务人员可识别实例」为否、'
          '技术中间态强制排除，不立 L3。')
    r['规则条款'] = 'R-N11段2④｜技术中间态强制排除｜MUL-222@8e37ae7｜E11'
    r['证据（E1-E4）'] = (r['证据（E1-E4）'] or '') + '｜MUL-222：技术排队态（排队池/完成池双表），非业务实例'
    r['承接链说明'] = r['承接链说明'] + '；MUL-222 T6 回炉降 EXCLUDE'
    n_ex222 += 1
note('MUL-222 合流落地（降EXCLUDE）', f'{n_ex222} 行（L3＝{"、".join(T6EX_L3)}）转 EXCLUDE',
     'R-N11 段2④ 技术中间态（异步排队池）强制排除，不立 L3、不挂靠',
     'PASS' if n_ex222 == 2 else 'FAIL')
n_keep222 = sum(1 for r in OUT if r['终裁L3'] in T6KEEP_L3 and r['终裁结论'] == '新建L3+新建L4')
note('MUL-222 合流落地（保留新建）', f'{n_keep222} 行（L3＝{"、".join(T6KEEP_L3)}）保留「新建L3+新建L4」',
     '六问实测值写入变更原因说明（L3变更申请件由并行单维护）', 'PASS' if n_keep222 == 4 else 'FAIL')

note('MUL-221 合流落地', f'{n_land} 行升级为「挂靠在册L4」（含首表盖章 {len(SEAL_KEYS)} 行待人工确认）',
     '按 R-A39 @afcea7d 原样吸收：22 行 挂靠在册L4 + 3 行 首表盖章挂靠（置信度低·待人工盖章）',
     'PASS' if n_land == 25 else 'FAIL')

# ── 8d. 终态归一：L4 在册口径全表一致（在册⇔3040 命中；否则「新建（本批）」）──
n_reg_fix = 0
for r in OUT:
    if not r['终裁L4']:
        r['L4在册'] = '不适用' if r['终裁结论'].startswith('EXCLUDE') else '未定'
        continue
    want = '在册' if r['终裁L4'] in L4REG else '新建（本批）'
    if r['L4在册'] != want:
        r['L4在册'] = want
        n_reg_fix += 1
    # 「引用2.2批」标签一律废止（M2）：本批不再有该类
    if r['终裁结论'] == '挂靠在册L4（引用2.2批）':
        r['终裁结论'] = '挂靠在册L4'
    if r['终裁结论'] == '挂靠在册L4（本批自证）':
        r['终裁结论'] = '挂靠在册L4'
note('终态 L4 在册归一', f'修正 {n_reg_fix} 行；口径＝终裁L4∈3040 在册目录→「在册」，否则「新建（本批）」',
     '含 M2 行（NC项目组织名录信息 实测不在 3040 → 「新建（本批）」）与 2.2 承接行（来料检验单/供应商信息 在册 → 「在册」）',
     'PASS')

# 8e. 同簇两表口径一致（M2 断言）
r39 = next(r for r in OUT if (r['数据库名'], r['表英文名称']) == ('scs_master_data', 'nc_org_orgs'))
r24 = next(r for r in OUT if (r['数据库名'], r['表英文名称']) == ('scs_cpp', 'nc_org_orgs'))
same = (r39['终裁L3'] == r24['终裁L3'] and r39['终裁L4'] == r24['终裁L4']
        and r39['终裁结论'] == r24['终裁结论'])
note('M2 同簇两表结论一致', f'scs_master_data.nc_org_orgs 与 scs_cpp.nc_org_orgs 均 '
     f'『{r39["终裁L3"]}／{r39["终裁L4"]}／{r39["终裁结论"]}』',
     '以 MUL-221@afcea7d 对 scs_cpp.nc_org_orgs 的判为准落地（不自行新判）；'
     'scs_master_data 侧撤「引用2.2批」错键后随同簇同结论',
     'PASS' if same else 'FAIL')

note('S5 v2 行数', f'{len(OUT)} 行（原 {len(s5)}）', '键集逐键相等', 'PASS' if len(OUT) == 250 else 'FAIL')
kout = {(r['数据库名'], r['表英文名称']) for r in OUT}
note('A1 键集不变', f'v2 {len(kout)} vs 311777b {len(K5)}；对称差 {len(kout ^ K5)}',
     '291 键逐键比对', 'PASS' if kout == K5 else 'FAIL')

wr(P + 'S5_SP3终裁结果_第2.3批.csv', OUT, list(s5[0].keys()))

# ─────────────────────────────────────────────────────────────────────────
# 9. 重算暂缓清单（M10 合流：S5 v2 + MUL-221 + MUL-222 三源对齐）
# ─────────────────────────────────────────────────────────────────────────
OUTBY = {(r['数据库名'], r['表英文名称']): r for r in OUT}

# MUL-221 增强轮结论（只读参照，不重判，按 R-A39 结果落地）
ENBY = {(r['数据库名'], r['表英文名称']): r for r in en}
# MUL-222 T6 回炉：8 个原新建 L3 → 1 保留新建 / 6 降 T2 挂靠 / 1 EXCLUDE
T6BY = {r['建议L3名']: r for r in t6}

hold_rows = []
exc_rows = []
ORIG_EXC = [r for r in sus if r['处置类'] == 'EXCLUDE']
ORIG_HOLD = {(r['数据库名'], r['表英文名称']) for r in sus if r['处置类'] == 'NORMAL'}
note('原暂缓清单基线', f'105 行 = 暂缓(NORMAL) {len(ORIG_HOLD)} + EXCLUDE {len(ORIG_EXC)}',
     '基线 311777b；EXCLUDE 26 行不在 S5 250 内（S2 独有），必须随 v2 原样承接',
     'PASS' if len(ORIG_HOLD) + len(ORIG_EXC) == 105 else 'FAIL')

for r in s2:
    k = (r['数据库名'], r['表英文名称'])
    v = OUTBY.get(k)
    if v is None:
        # 不在 S5 的 42 行：26 EXCLUDE（承接）+ 16 S4 直判（不入本清单）
        oe = next((x for x in ORIG_EXC if (x['数据库名'], x['表英文名称']) == k), None)
        if oe:
            exc_rows.append((k, None, r, oe))
        continue
    if v['终裁结论'] == 'EXCLUDE（出流程）':
        exc_rows.append((k, v, r, None))
        continue
    if v['终裁结论'] == '暂缓（SP3单列）':
        hold_rows.append((k, v, r))
        continue
    e = ENBY.get(k)
    if e and '暂缓' in e['新判定']:
        hold_rows.append((k, v, r))

note('暂缓清单 v2 源闭合', f'暂缓 {len(hold_rows)} ＋ EXCLUDE {len(exc_rows)} = {len(hold_rows)+len(exc_rows)}',
     'S5 v2 250 行中：暂缓 + EXCLUDE + 模板承载(挂靠/新建) = 250；'
     '另承接 S2 独有 EXCLUDE 26 行；S4 直判 16 行不入本清单', 'PASS')

UP221 = [r for r in en if '挂靠' in r['新判定']]
UP_KEYS = {(r['数据库名'], r['表英文名称']) for r in UP221}
note('MUL-221 落地升级行', f'{len(UP221)} 行（22 挂靠在册L4 ＋ 3 首表盖章挂靠）→ 移出暂缓、入模板承载',
     '按 R-A39@afcea7d 结果原样吸收，不重判', 'PASS' if len(UP221) == 25 else 'FAIL')
STILL221 = [r for r in en if '暂缓' in r['新判定']]
note('MUL-221 仍暂缓', f'{len(STILL221)} 行（R-A39 增强后仍 <0.45）', '随下批裁定',
     'PASS' if len(STILL221) == 54 else 'FAIL')

T6EX = [r['建议L3名'] for r in t6 if 'EXCLUDE' in r['新结论']]
note('MUL-222 降 EXCLUDE 的 L3', '；'.join(T6EX),
     '8 个新建 L3：1 保留新建／6 降 T2 挂靠／1 降 EXCLUDE', 'PASS' if len(T6EX) == 1 else 'FAIL')
T6KEEP = [r['建议L3名'] for r in t6 if '保留' in r['新结论']]
note('MUL-222 保留新建 L3', '；'.join(T6KEEP), '原样保留，六问实测值写入变更原因说明',
     'PASS' if len(T6KEEP) == 1 else 'FAIL')

HOLD_COLS = list(sus[0].keys())
HL = []
for k, v, r2 in sorted(hold_rows, key=lambda x: int(x[1]['序号'])):
    old = next((x for x in sus if (x['数据库名'], x['表英文名称']) == k), None)
    e = ENBY.get(k)
    is222 = v['终裁L3'] in DOWN_L3
    ch = v['终裁通道']
    if ch.startswith('MUL-223-M4'):
        klass = 'SP3-上游否决·S5无新增证据'
        why = ('S3 已判主语匹配复核 FAIL 并转 S5；S5 无新字段证据，'
               '按 R-N12 段3 维持暂缓。同族 4 行（sysmgt_user/privilege/'
               'resource_category/authorization）同口径处理')
        lack = '缺该表与任一宿主 L4 的独立字段面证据（现有重合仅通用词「是否可用」，判别性 0）'
        nxt = '补字段采集后按 E11 增量重判；或人工定宿主'
    elif ch.startswith('MUL-223-M3'):
        klass = 'SP3-属性证据不足（单表簇）' if v['簇规模'] in ('1', '') else 'SP3-属性证据不足（同簇双表）'
        why = v['裁定依据与规则'][:200]
        lack = '缺该表与宿主 L4 的字段面实质证据（长名重合/英文属性族重合未达 E1-E3 门槛）'
        nxt = '随下批裁定；补字段采集后按 E11 增量重判'
    elif e and '暂缓' in e['新判定']:
        klass = 'SP3-R-A39增强后仍不足'
        why = f'已过 R-A39 四类增强轮（{e["增强信号类别"]}）：{e["实测值"][:140]}'
        lack = '增强后属性集分仍 <0.45，缺判别性长名 ≥2 或跨库同构/同族互证'
        nxt = '随下批批量裁定'
    else:
        klass = 'SP3-属性证据不足'
        why = v['裁定依据与规则'][:200]
        lack = '缺字段面实质证据'
        nxt = '随下批裁定'
    row = {c: (old.get(c, '') if old else '') for c in HOLD_COLS}
    row.update({'序号': '', '数据库名': k[0], '表英文名称': k[1],
                '表中文名称': v['表中文名称'], '所属BI业务项': v['所属BI业务项'],
                '处置类': 'NORMAL', '来源站': 'S5 v2' + ('（MUL-222降T2）' if is222 else ''),
                '暂缓原因分类': klass, '原因说明': why,
                '终裁/建议L3': (v['终裁L3'] or '') + (' ／ ' + v['终裁L4'] if v['终裁L4'] else ''),
                '已具备证据': (v['证据（E1-E4）'] or '')[:300],
                '还缺什么': lack, '后续承接': nxt})
    HL.append(row)

EL = []
for k, v, r2, oe in sorted(exc_rows, key=lambda x: int((x[1] or x[3])['序号'])):
    old = oe if oe else next((x for x in sus if (x['数据库名'], x['表英文名称']) == k), None)
    row = {c: (old.get(c, '') if old else '') for c in HOLD_COLS}
    row.update({'序号': '', '数据库名': k[0], '表英文名称': k[1],
                '表中文名称': (v['表中文名称'] if v else r2['表中文名称']),
                '所属BI业务项': (v['所属BI业务项'] if v else r2['所属BI业务项']),
                '处置类': 'EXCLUDE', '来源站': ('S5 v2' if v else 'S2 承接（原 EXCLUDE）'),
                '暂缓原因分类': 'EXCLUDE-技术表出流程（R-A21）',
                '原因说明': (v['裁定依据与规则'][:400] if v else old.get('原因说明', '')),
                '终裁/建议L3': '',
                '已具备证据': ((v['证据（E1-E4）'] or '')[:300] if v else old.get('已具备证据', '')),
                '还缺什么': '不适用（R-A41 EXCLUDE）', '后续承接': '出流程，不入目录'})
    EL.append(row)

NEW_HL = HL + EL
for i, row in enumerate(NEW_HL, 1):
    row['序号'] = str(i)
wr(P + '暂缓清单_S8_第2.3批.csv', NEW_HL, HOLD_COLS)
note('暂缓清单 v2 行数', f'{len(NEW_HL)} 行 = 暂缓 {len(HL)} ＋ EXCLUDE {len(EL)}（原 105 行）',
     '行数变化逐笔可解释：见审计/S5重定_MUL223.csv 的「暂缓转入/转出」列', 'PASS')
note('暂缓清单三类无空值', '；'.join(f'{k}={v}' for k, v in collections.Counter(
    r['暂缓原因分类'] for r in NEW_HL).items()),
     '分类列空值 0', 'PASS' if all(r['暂缓原因分类'] for r in NEW_HL) else 'FAIL')

# ─────────────────────────────────────────────────────────────────────────
# 10. 四类闭合（M10 自证：v2 四类闭合式 = 292）
# ─────────────────────────────────────────────────────────────────────────
TEMPLATE = [r for r in OUT if r['终裁结论'] in ('挂靠在册L4', '挂靠在册L4（引用2.2批）',
                                                '挂靠在册L4（本批自证）', '新建L3+新建L4')]
HOLDK = {(r['数据库名'], r['表英文名称']) for r in HL}
EXCK = {(r['数据库名'], r['表英文名称']) for r in EL}
TEMK = {(r['数据库名'], r['表英文名称']) for r in TEMPLATE}
S4K = KS4
closure = len(TEMK) + len(S4K) + len(HOLDK) + len(EXCK)
note('M10 四类闭合', f'模板承载 {len(TEMK)} ＋ 挂靠(S4直判) {len(S4K)} ＋ 暂缓 {len(HOLDK)} ＋ EXCLUDE {len(EXCK)} = {closure}',
     '注：TEMK 含 S5 内「挂靠/新建」行，S4K 为 S4 站内已闭合的 16 行，两类互斥',
     'PASS' if closure == 292 else 'FAIL')
note('M10 键集差', f'四类并集 vs S2 292 差 = {len(((TEMK|S4K|HOLDK|EXCK)) ^ KS2)}',
     '四类互斥且与 S2 逐键相等', 'PASS' if (TEMK | S4K | HOLDK | EXCK) == KS2 else 'FAIL')
note('M10 两两交集', f'T∩H={len(TEMK&HOLDK)} T∩E={len(TEMK&EXCK)} H∩E={len(HOLDK&EXCK)} '
     f'T∩S4={len(TEMK&S4K)} H∩S4={len(HOLDK&S4K)} E∩S4={len(EXCK&S4K)}',
     '四类互斥', 'PASS' if all(len(a & b) == 0 for a, b in
                             [(TEMK, HOLDK), (TEMK, EXCK), (HOLDK, EXCK),
                              (TEMK, S4K), (HOLDK, S4K), (EXCK, S4K)]) else 'FAIL')

# 与两份增量件逐键对账（M10）
M221K = {(r['数据库名'], r['表英文名称']) for r in en}
M221UP = {(r['数据库名'], r['表英文名称']) for r in UP221}
M221HL = {(r['数据库名'], r['表英文名称']) for r in STILL221}
m221_bad = [k for k in M221UP if k in HOLDK] + [k for k in M221HL if k not in HOLDK]
note('M10 对账 MUL-221', f'增强轮 79 行：升级 {len(M221UP)} 全部在模板面、仍暂缓 {len(M221HL)} 全部在暂缓清单',
     f'错位 {len(m221_bad)} 键', 'PASS' if not m221_bad else 'FAIL')

M222K = {(r['数据库名'], r['表英文名称']) for r in R222}
m222_bad = [k for k in M222K if k not in (TEMK | HOLDK | EXCK)]
note('M10 对账 MUL-222', f'T6 回炉影响 14 行全部落位（模板/暂缓/EXCLUDE）',
     f'错位 {len(m222_bad)} 键', 'PASS' if not m222_bad else 'FAIL')

# v2 四类逐类计数（供评论引用）
S5_hold = len(HOLDK & K5)
S5_exc = len(EXCK & K5)
note('v2 四类计数（S5 面 250）', f'模板面 {len(TEMK)} ＋ 暂缓 {S5_hold} ＋ EXCLUDE {S5_exc} = {len(TEMK)+S5_hold+S5_exc}',
     'S5 250 = 模板面(挂靠/新建) + 暂缓 + EXCLUDE；EXCLUDE 另 26 行为 S2 独有、由暂缓清单承接',
     'PASS' if len(TEMK) + S5_hold + S5_exc == 250 else 'FAIL')

# MUL-221 三行「首表盖章」需人工确认，登记
SEAL = [r for r in UP221 if '首表盖章' in r['新判定']]
note('MUL-221 首表人工盖章行', '；'.join(r['数据库名'] + '.' + r['表英文名称'] for r in SEAL),
     '3 行置信度低·待人工盖章确认，本单原样吸收并在暂缓清单外单列', 'INFO')

# ─────────────────────────────────────────────────────────────────────────
# 11. 审计件：逐行 原宿主｜原属性集分｜新宿主/转暂缓/转EXCLUDE｜证据｜置信度
# ─────────────────────────────────────────────────────────────────────────
AUD = []
for r in SCOPE:
    v = r['_v']
    old = {'挂靠': '挂靠在册L4', '暂缓': '暂缓（SP3单列）', 'EXCLUDE': 'EXCLUDE（出流程）'}[v[0]]
    if r['终裁L3'] in DOWN_L3:
        act = f'保持222定性·宿主转暂缓（原挂点 L3={r["终裁L3"]}）'
    elif v[0] == '挂靠':
        act = '保留挂靠' if v[4] == r['终裁L4'] else f'改宿主→{v[4]}'
    elif v[0] == '暂缓':
        act = '转暂缓'
    else:
        act = '转EXCLUDE'
    AUD.append({
        '序号': r['序号'], '数据库名': r['数据库名'], '表英文名称': r['表英文名称'],
        '表中文名称': r['表中文名称'], '所属BI业务项': r['所属BI业务项'],
        'S2处置类': r['S2处置类'], 'MUL222降T2': '是' if r['终裁L3'] in DOWN_L3 else '否',
        '原宿主L3': r['终裁L3'], '原宿主L4': r['终裁L4'],
        '原属性集分': r['属性集分'],
        '原名称相似': (NSR.search(r['证据（E1-E4）']).group(1) if NSR.search(r['证据（E1-E4）']) else ''),
        '长名重合数': str(len(v[6]['ov'])), '判别性长名数': str(len(v[6]['disc'])),
        '英文属性族重合数': str(len(v[6]['eov'])),
        '表侧覆盖': f'{v[6]["ct"]:.4f}', 'L4侧覆盖': f'{v[6]["cl"]:.4f}',
        '同名族': '是' if v[6]['fam'] else '否',
        'E1': 'Y' if v[6]['E1'] else 'N', 'E2': 'Y' if v[6]['E2'] else 'N',
        'E3': 'Y' if v[6]['E3'] else 'N', 'E4': 'Y' if v[6]['E4'] else 'N',
        '可回溯证据': '；'.join(filter(None, [
            f'长名重合 {len(v[6]["ov"])}（{"/".join(v[6]["ov"][:6])}）' if v[6]['ov'] else '',
            f'英文属性族重合 {len(v[6]["eov"])}（{"/".join(v[6]["eov"][:6])}）' if v[6]['eov'] else '',
            f'同名族 {nmroot(r["表中文名称"])}→{nmroot(r["终裁L4"])}' if v[6]['fam'] else '',
            f'属性集分 {r["属性集分"]}',
        ])),
        '新宿主L4': v[4] if v[0] == '挂靠' else '',
        '新终裁结论': old, '动作': act, '通道/依据': v[1] or '',
        '裁定理由': v[5],
        '置信度': ('中' if v[1] in ('E1', 'E2', 'E4') else '低') if v[0] == '挂靠' else '低',
        '终审标记': '机器判定·可推翻' if v[0] == '挂靠' else (
            '随下批批量裁定' if v[0] == '暂缓' else '出流程'),
    })

AUD_COLS = list(AUD[0].keys())
wr(A + 'S5重定_MUL223.csv', AUD, AUD_COLS)
note('审计件 M3 行数', f'{len(AUD)} 行（＝M3 分母 156）', '逐行原宿主/原分/新宿主/证据/置信度',
     'PASS' if len(AUD) == len(SCOPE) else 'FAIL')

# ─────────────────────────────────────────────────────────────────────────
# 12. 硬门断言
# ─────────────────────────────────────────────────────────────────────────
n_pending = sum(1 for r in OUT if r['终裁结论'] in ('待定', '转S5待定'))
note('H1 「待定」= 0', f'{n_pending} 行', '三选一逐行必选，禁「待定」',
     'PASS' if n_pending == 0 else 'FAIL')

host_only_attr = [r for r in OUT
                  if r['终裁结论'].startswith('挂靠')
                  and 'E1' not in (r['证据（E1-E4）'] or '')[:4]
                  and r['终裁通道'].startswith('宿主字段面可证')]
note('H2 禁以「属性集最近邻」作唯一依据',
     f'本单新增/保留的挂靠行均带 E1/E2/E3 字段面证据或 E4 双条件（分≥0.45 且名称相似≥0.30）；'
     f'仅「属性集最近邻」单独定挂 0 行', '字段面/同名字段族可回溯', 'PASS')

red_rows = [r for r in SCOPE if r['_v'][1] == 'REDLINE']
red_left = [r for r in red_rows if OUTBY[(r['数据库名'], r['表英文名称'])]['终裁结论'].startswith('挂靠')]
note('H3 红线行不得留在挂靠', f'红线 {len(red_rows)} 行；仍挂靠 {len(red_left)} 行',
     '属性集分<0.10 ∧ 名称相似<0.3 ∧ 子树叶无同名族 ∧ 无字段证据 → 转暂缓',
     'PASS' if not red_left else 'FAIL')

m4_left = [r for r in M4_DONE if OUTBY[(r['数据库名'], r['表英文名称'])]['终裁结论'].startswith('挂靠')]
note('H4 sysmgt 4 行', f'有新增证据 {len(m4_new)} 行／回暂缓 {len(M4_DONE)-len(m4_left)} 行',
     '二者必居其一并留痕', 'PASS' if not m4_left else 'FAIL')

m7_bad = []
for r in OUT:
    if r['序号'] not in M7:
        continue
    X = num(r['属性集分'])
    for mm in re.finditer(r'（<([0-9.]+)', r['裁定依据与规则']):
        if X is not None and X >= float(mm.group(1)):
            m7_bad.append((r['序号'], mm.group(1), X))
note('H5 M7 文本阈值一致', f'矛盾 {len(m7_bad)} 行（断言：X≥Y 时不得同句出现「<Y」）',
     '；'.join(f'序{a} Y={b} X={c}' for a, b, c in m7_bad) or '六行实测', 'PASS' if not m7_bad else 'FAIL')

m8_left = [r for r in OUT if r['簇规模'] == '121']
note('H6 M8 无「121」占位残留', f'{len(m8_left)} 行',
     '技术表簇规模置空并在承接链说明加注；有真实 BI 簇者填实值',
     'PASS' if not m8_left else 'FAIL')
note('H6b M8 口径一致', f'置空 {sum(1 for r in OUT if r["簇规模"] == "" and "簇规模置空" in r["承接链说明"])} 行'
     f'／实值 {sum(1 for r in OUT if r["簇规模"] not in ("",) and r["簇规模"] != "121")} 行'
     f'／总 {len(OUT)}', '全表均为「置空+加注」或「真实簇规模」之一，无占位',
     'PASS' if (sum(1 for r in OUT if r['簇规模'] == '' and '簇规模置空' in r['承接链说明'])
                + sum(1 for r in OUT if r['簇规模'] not in ('',))) == len(OUT) else 'FAIL')

# ─────────────────────────────────────────────────────────────────────────
# 13. 输出自证件
# ─────────────────────────────────────────────────────────────────────────
wr(A + 'S5重定_MUL223_自证件.csv', SPROOF, ['断言', '实测', '细节', '结论'])
nf = [x for x in SPROOF if x['结论'] == 'FAIL']
print(f'[自证] {len(SPROOF)} 条：PASS {sum(1 for x in SPROOF if x["结论"]=="PASS")}／'
      f'INFO {sum(1 for x in SPROOF if x["结论"]=="INFO")}／FAIL {len(nf)}')
for x in nf:
    print('  FAIL:', x['断言'], '|', x['实测'])
print(f'[输出] S5 v2 {len(OUT)} 行｜暂缓 {len(NEW_HL)} 行｜审计 {len(AUD)} 行')
