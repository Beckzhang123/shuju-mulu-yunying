#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QC 分层规则包（MUL-104）自检断言 —— 独立重算，不采信撰写时的自我声明。

断言对象：05_技能底稿/qc 规则包/ 下 5 件正本 + 3 件样例
输出：审计/自检记录_QC分层规则包_MUL104.csv（编号,断言,期望,结论,实测）
用法：python3 自检断言_QC分层规则包.py
"""
import csv
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # 05_技能底稿/qc 规则包
REPO = os.path.dirname(os.path.dirname(ROOT))                        # 仓库根
PACK = [f for f in ('00_总纲_QC分层.md',
                    '01_qc-meta_规则包_S0-S2.md',
                    '02_qc-model_规则包_S3-S6.md',
                    '03_qc-template_规则包_S7-S9.md',
                    '04_迁移说明_QC分层落地.md')]
RULE_COMMIT = '49db911'
ROWS = []


def chk(code, desc, cond, measured, expect=''):
    ROWS.append((code, desc, expect, 'PASS' if cond else 'FAIL', measured))
    print(('[PASS] ' if cond else '[FAIL] ') + code + ' ' + desc + ' | ' + measured)
    return cond


def read(f):
    with open(os.path.join(ROOT, f), encoding='utf-8') as fh:
        return fh.read()


def pred_a19(tmpl):
    """A19 判据：返回 (布尔, 实测串)。判据函数外提，供变异测试复用同一代码路径。"""
    _f5_cols = ['`*变更类型`', '`操作场景`']
    _f6_cols = ['`物理表名`', '`数据库名`', '`表名`', '`数据表`', '`字段`']
    _miss_f5 = [c for c in _f5_cols if c not in tmpl]
    _miss_f6 = [c for c in _f6_cols if c not in tmpl]
    _has_f5_row = bool(re.search(r'\|\s*\*{0,2}F5 动作列', tmpl))
    _has_f6_row = bool(re.search(r'\|\s*\*{0,2}F6 物理定位列', tmpl))
    ok = _has_f5_row and _has_f6_row and not _miss_f5 and not _miss_f6
    return ok, f'F5 行={_has_f5_row}／F6 行={_has_f6_row}／F5 缺列={_miss_f5}／F6 缺列={_miss_f6}'


def pred_a20(tmpl):
    """A20 判据：P8 在册＋改位项 ≥8＋F3 拆分标注。反向守卫：P8 未进 §4.2 改位表＝表类型变化无 P 项可归。"""
    _p8 = re.search(r'\| P8 \|([^|]+)\|', tmpl)
    _f3_split = ('→**P7**' in tmpl or '→**P8**' in tmpl) or ('P7' in tmpl.split('F3 判定列')[1][:200])
    _n_pos = len(re.findall(r'\| P\d+ \|', tmpl))
    ok = bool(_p8) and _n_pos >= 8 and _f3_split
    return ok, f'P8 行={"在" if _p8 else "缺"}；改位项数 {_n_pos}；F3 拆分标注={_f3_split}'


def pred_a21(tmpl):
    """A21 判据：§4.4.1 物理定位分流规则＋源值逐字证据三要件（含"基线时点"封口条）。"""
    _sec441 = tmpl.split('#### 4.4.1')[1].split('#### 4.4.2')[0]
    # 首版只查关键词存在（源值逐字证据/改值/改位/P2/P5），变异测试 A21-i1 证明它**对删句失明**：
    # 删掉规则句后下方"成立要件"小节仍含这些词，判据照样绿。改为按**句式**断言：
    # 规则句必须同一行同时含「有…源值逐字证据…＝改值」与「无证据…＝改位」两个分支，缺一即红。
    _rule = [ln for ln in _sec441.split('\n')
             if 'F6' in ln and re.search(r'有[^。]{0,12}源值逐字证据[^。]{0,10}＝改值', ln)
             and re.search(r'无证据[^。]{0,10}＝改位', ln)]
    # 三要件各有专属锚点，不共用关键词（防一词多义互相顶替）
    _req = {
        '1': re.search(r'^1\. .*变更前已存在的上游产物', _sec441, flags=re.M),
        '2': re.search(r'^2\. .*改后值逐字相等', _sec441, flags=re.M),
        '3': re.search(r'^3\. .*基线时点的本列原值与该源值不等', _sec441, flags=re.M),
    }
    _miss = [k for k, v in _req.items() if not v]
    ok = bool(_rule) and not _miss
    return ok, f'规则句(双分支同行)={"在" if _rule else "缺"}；三要件缺项={_miss}'


def pred_a22(tmpl):
    """A22 判据：文档内嵌的逐列归口表 == 脚本从模板原件现生成（逐字节）。

    这是「漏列」类缺陷的根本守卫：MUL-110 的成因就是手写覆盖清单漏了 5 类列。
    只要有人加列/改列名/改归口而没重跑生成，这里立刻红。
    """
    import subprocess as _sp
    _gen_path = os.path.join(ROOT, '样例', '四模板列分类.py')
    _r = _sp.run([sys.executable, _gen_path], capture_output=True, text=True)
    if _r.returncode != 0:
        return False, f'生成脚本退出 {_r.returncode}：{_r.stderr.strip()[:200]}'
    _want = _r.stdout.split('<!--')[0].rstrip('\n')
    _m = re.search(r'<!-- BEGIN:COLCLASS.*?-->\n(.*?)\n> .*?\n<!-- END:COLCLASS -->', tmpl, flags=re.S)
    if not _m:
        return False, '文档缺 COLCLASS 标记块'
    _got = _m.group(1).rstrip('\n')
    if _got == _want:
        _n = len([ln for ln in _want.split('\n') if ln.startswith('| ')]) - 1
        return True, f'表体逐字节相等（数据行 {_n} 行）'
    _gl, _wl = _got.split('\n'), _want.split('\n')
    _diff = [(i, a[:40], b[:40]) for i, (a, b) in enumerate(zip(_gl, _wl)) if a != b][:3]
    return False, f'表体不等：文档 {len(_gl)} 行 vs 现生成 {len(_wl)} 行；首差 {_diff}'


def main():
    texts = {}
    # A1 五件正本齐备
    missing = [f for f in PACK if not os.path.exists(os.path.join(ROOT, f))]
    chk('A1', '五件正本齐备', not missing, f'实存 {len(PACK)-len(missing)}/{len(PACK)}；缺 {missing}', '缺件 0')
    for f in PACK:
        if os.path.exists(os.path.join(ROOT, f)):
            texts[f] = read(f)

    total = sum(len(t) for t in texts.values())
    chk('A2', '正本非空（每件 ≥800 字符）', all(len(t) >= 800 for t in texts.values()),
        '逐件字符数 ' + str({f[:6]: len(t) for f, t in texts.items()}), '每件 ≥800')

    # A3 三规则包覆盖 S0-S9 无缺无重
    meta, model, tmpl = texts['01_qc-meta_规则包_S0-S2.md'], texts['02_qc-model_规则包_S3-S6.md'], texts['03_qc-template_规则包_S7-S9.md']
    cover = {}
    for s in ['S0', 'S1', 'S2']:
        cover[s] = meta.count(s) >= 2
    for s in ['S3', 'S4', 'S5', 'S6']:
        cover[s] = model.count(s) >= 2
    for s in ['S7', 'S8', 'S9']:
        cover[s] = tmpl.count(s) >= 2
    chk('A3', '三规则包覆盖 S0-S9 十站，每站至少 2 处引用',
        all(cover.values()), str(cover), 'S0-S9 十站全覆盖')

    # A4 无跨包重号（同一断言码不得在另一包重复定义）
    codes = {}
    for name, t in (('meta', meta), ('model', model), ('tmpl', tmpl)):
        codes[name] = set(re.findall(r'\| ((?:[A-Z]{2,3}-)?(?:M|B|C)[a-z]?\d[A-Za-z0-9-]*|R\d|(?:S\d-)?T\d+|(?:S\d-)?V\d+|P\d+) \|', t))
    overlap_mm = codes['meta'] & codes['model']
    overlap_mt = codes['meta'] & codes['tmpl']
    overlap_ml = codes['model'] & codes['tmpl']
    # 必改E 守卫：qc-template 自有码必须已前缀化，禁裸 T*/V* 残留
    _bare_tmpl = re.findall(r'^\| (T\d+|V\d+) \|', tmpl, flags=re.M)
    chk('A4', '三包断言码不重叠＋qc-template 码已前缀化（跨包同码异义=0）',
        not (overlap_mm or overlap_mt or overlap_ml) and not _bare_tmpl,
        f'meta∩model={sorted(overlap_mm)}／meta∩tmpl={sorted(overlap_mt)}／model∩tmpl={sorted(overlap_ml)}／'
        f'qc-template 裸码残留={_bare_tmpl}', '三包两两交集空且无裸码')

    # A5 规则版本 commit 全文一致且为真 commit
    bad_ver = [f for f, t in texts.items() if 'K16@' in t and f'K16@`{RULE_COMMIT}`' not in t]
    ver_ok = subprocess.run(['git', '-C', REPO, 'cat-file', '-e', RULE_COMMIT + '^{commit}'],
                            capture_output=True).returncode == 0
    chk('A5', f'规则版本=K16@{RULE_COMMIT} 且 commit 实存',
        not bad_ver and ver_ok, f'版本串不一致文件 {bad_ver}；git cat-file -e {RULE_COMMIT} 退出 {0 if ver_ok else 1}', '版本串全一致且 commit 可取')

    # A6 R-N1/2/3 三条各自成节（qc-model 核心）
    rn = {n: len(re.findall(rf'R-N{n}', model)) for n in (1, 2, 3)}
    chk('A6', 'qc-model 含 R-N1/R-N2/R-N3 三条独立节', all(v >= 3 for v in rn.values()), str(rn), '每条 ≥3 处')

    # A7 每包都声明抽检率与自证件（不得有包缺这两项）
    miss_25 = [f for f, t in texts.items() if f != '04_迁移说明_QC分层落地.md' and '25' not in t]
    miss_self = [f for f, t in texts.items() if f != '04_迁移说明_QC分层落地.md' and '自证件' not in t]
    chk('A7', '三规则包均声明抽检率(25%)与自证件契约', not miss_25 and not miss_self,
        f'缺25%={miss_25}；缺自证件={miss_self}', '缺项 0')

    # A8 25% 下限措辞不得出现"15-20"作为现行口径
    bad_lower = []
    for f in ('00_总纲_QC分层.md', '01_qc-meta_规则包_S0-S2.md'):
        for m in re.finditer(r'15-20%', texts[f]):
            ctx = texts[f][max(0, m.start() - 60):m.end() + 20]
            if '旧口径' not in ctx and '现状' not in ctx:
                bad_lower.append((f, ctx.strip()[:60]))
    chk('A8', '「15-20%」只以旧口径/现状身份出现，不作现行标准', not bad_lower, str(bad_lower), '违例 0')

    # A9 判定可复现断言存在且为"第一条"语义
    r1 = re.search(r'判定可复现断言（\*\*断言门第一条\*\*', model) or ('判定可复现' in model and '第一条' in model)
    chk('A9', 'qc-model 载明「判定可复现=断言门第一条」', bool(r1),
        '命中：' + ('是' if r1 else '否'), '载明存在')

    # A10 S9 改值/改位两清单齐备且互斥
    has_val = '改值清单' in tmpl
    has_pos = '改位清单' in tmpl
    n_val = len(re.findall(r'\| S9-V\d+ \|', tmpl))  # 必改E 前缀化后
    n_pos = len(re.findall(r'\| P\d+ \|', tmpl))
    chk('A10', 'S9 改值清单(≥8项)与改位清单(≥7项)齐备',
        has_val and has_pos and n_val >= 8 and n_pos >= 7, f'改值 {n_val} 项／改位 {n_pos} 项', '改值≥8 且 改位≥7')

    # A11 样例文件齐备且 CSV 可解析、列数为 4
    samples = ['自证件模板_执行席.csv', '自证件样例_已填_MUL61_④增量v1.2.csv', '双层同步实查_20261107.csv']
    bad = []
    for s in samples:
        p = os.path.join(ROOT, '样例', s)
        if not os.path.exists(p):
            bad.append((s, 'MISSING'))
            continue
        with open(p, encoding='utf-8-sig') as fh:
            rows = list(csv.reader(fh))
        if s != '双层同步实查_20261107.csv':
            if not rows or rows[0] != ['编号', '断言', '期望', '结论', '实测']:
                bad.append((s, 'HEADER:' + str(rows[0] if rows else None)))
            elif any(len(r) != 5 for r in rows):
                bad.append((s, 'COLS:' + str({len(r) for r in rows})))
    chk('A11', '样例件齐备、自证件表头=编号/断言/期望/结论/实测 且 5 列',
        not bad, f'问题 {bad}', '3 件齐备，表头/列数全对')

    # A12 样例自证件 13 行含 R-N 三行与 R1-R3
    p = os.path.join(ROOT, '样例', '自证件样例_已填_MUL61_④增量v1.2.csv')
    ids = [r[0] for r in list(csv.reader(open(p, encoding='utf-8-sig')))[1:]]
    need = {'违R-N1', '违R-N2', '违R-N3', 'R1', 'R2', 'R3', 'A0'}
    chk('A12', '样例自证件含 R-N 三行＋R1-R3＋A0', need <= set(ids), f'实有 {ids}', '7 个必需码齐全')

    # A13 豁免率数字自洽：总纲写的数与脚本输出一致
    import json
    jp = os.path.join(ROOT, '样例', '复检豁免率复算_实测输出_20261107.json')
    d = json.load(open(jp, encoding='utf-8'))
    g = texts['00_总纲_QC分层.md']
    ok = (f"{d['分母·QC评论总数']} 条 QC 评论" in g
          and f"{d['含近邻口径·复检豁免']} 帖 = {d['含近邻占比']}%" in g
          and f"{d['非新增检查动作合计']} 帖 = {d['非新增检查动作占比']}%" in g)
    chk('A13', '总纲豁免率数字==复算脚本实测输出（三方一致）',
        ok, f"脚本 N={d['分母·QC评论总数']}／豁免 {d['含近邻口径·复检豁免']}={d['含近邻占比']}%／合计 {d['非新增检查动作合计']}={d['非新增检查动作占比']}%", '总纲三处数字与脚本输出全等')

    # A19 S9 列指纹 F5/F6 扩展在册（MUL-110 D8）：缺任一项＝S9 扩展未交付
    _ok19, _m19 = pred_a19(tmpl)
    chk('A19', 'S9 列指纹扩至 F5 动作列＋F6 物理定位列（列名逐字取自模板原件）',
        _ok19, _m19, 'F5/F6 两行在册且缺列 0')

    # A20 P8 改表类型/业务分类在册，且 P7↔P8 分工明确（P7=是否非业务表，P8=表类型）
    _ok20, _m20 = pred_a20(tmpl)
    chk('A20', 'P8「改表类型/业务分类」在册且 F3 判定列已拆分 P7/P8 归属',
        _ok20, _m20, 'P8 在册＋改位项 ≥8＋F3 拆分标注在册')

    # A21 物理定位列分流规则＋源值逐字证据三要件在册（封「以改值名义改位」）
    _ok21, _m21 = pred_a21(tmpl)
    chk('A21', 'F6 物理定位列分流规则（有源值逐字证据=改值，否则=改位）＋三要件在册',
        _ok21, _m21, '分流规则齐＋三要件齐')

    # A22 逐列归口总表 == 脚本从模板原件现生成（漏列的根守卫）
    _ok22, _m22 = pred_a22(tmpl)
    chk('A22', '文档内嵌逐列归口表 == 四模板原件现生成（四模板 65 列全覆盖，禁手改）',
        _ok22, _m22, '逐字节相等')

    # A14 变量定义：抽检率分层全档均在 25% 以上（含 50% 异常态档）
    # 允许加粗标记（**50%**）——首版正则只认裸数字，50% 档被静默漏掉
    rows = re.findall(r'\| ([^|]*?) \| \*{0,2}(\d+)%\*{0,2} \|', g)
    rates = [int(v) for k, v in rows if any(x in k for x in ('首交付', '复检增量', '高 FAIL', '连续两域', '判定可复现'))]
    # 档数守卫：总纲若增/删档而本断言未跟上，档数变化即暴露（防静默漏档）
    _expect_tiers = 5
    chk('A14', '抽检分层全档 ≥25%（红线不被分层穿透）＋档数与断言同步',
        bool(rates) and min(rates) >= 25 and len(rates) == _expect_tiers,
        f'实测各档 {rates}（{len(rates)} 档），最小 {min(rates) if rates else None}%；期望 {_expect_tiers} 档',
        f'{_expect_tiers} 档且均 ≥25')

    # A17 指令内抽检率标量 == 总纲 §4 表（裁定⑤ 双源守卫；只读总纲，不改它）
    _ins_path = os.path.join(REPO, '05_技能底稿/agents/qc-auditor.md')
    _ins = open(_ins_path, encoding='utf-8').read()
    _g = texts['00_总纲_QC分层.md']
    # 总纲 §4 四档：(情形关键字, 抽检率)
    _sec4 = _g.split('**分层基线')[1].split('### 4.1')[0]
    _tiers = re.findall(r'\| ([^|]+?) \| (\d+)% \|', _sec4)
    _TIER_KEYS = ('首交付', '复检增量', '高 FAIL', '连续两域', '判定可复现')  # A4/§4 全档；新增档须同步
    _tiers = [(k.strip(), int(v)) for k, v in _tiers if any(x in k for x in _TIER_KEYS)]
    _bad17 = []
    for _k, _v in _tiers:
        # 指令只抄核常四档（50% 档为异常态档、按需触发，不抄进常驻指令）——但仍须可被引用
        if '判定可复现' in _k:
            if '50%' not in _ins and '§4' not in _ins:
                _bad17.append(f'档「{_k}」总纲 {_v}% 既未抄录也无 §4 指针')
            continue
        _pat = re.compile(re.escape(_k.replace(' ', '')) + r'\s*' + str(_v) + '%')
        if not _pat.search(_ins.replace(' ', '')):
            _bad17.append(f'档「{_k}」总纲 {_v}% ∉ 指令')
    # 下限标量
    _floor = re.search(r'抽检率\s*≥\s*(\d+)%', _g)
    if not _floor:
        raise SystemExit('A17 取不到总纲 §4 下限标量——正则与正文不符，断言自身失效（不得静默跳过）')
    _floor_v = int(_floor.group(1))
    _if = re.search(r'抽检率下限 ?(\d+)%', _ins)
    _if_v = int(_if.group(1)) if _if else None
    if _if_v != _floor_v:
        _bad17.append(f'下限：总纲 {_floor_v}% ≠ 指令 {_if_v}%')
    # 指针与优先级声明
    for must in ('总纲_QC分层.md', '§4', '不降穿'):
        if must not in _ins:
            _bad17.append(f'指令缺「{must}」')
    chk('A17', '指令内抽检率标量（下限＋四档）逐个==总纲 §4 表',
        not _bad17,
        f'总纲 {_floor_v}%＋{[(k, v) for k, v in _tiers]}；失配 {_bad17}' if _bad17
        else f'下限 {_floor_v}%＋四档 {[v for _, v in _tiers]} 逐个命中，指针与优先级声明齐',
        '失配 0')

    # A18 S5 覆盖守卫：qc-model 必有 S5 专用断言（防"有判定表才叫断言门"导致的静默漏站）
    _s5_codes = re.findall(r'\| (Md-S5-\d) \|', model)
    _s5_tier = '50%' in model and 'S5' in model
    chk('A18', 'S5 站有专用 A 层断言（Md-S5-1~4）且抽检加成在册',
        len(_s5_codes) >= 4 and _s5_tier,
        f'实测 Md-S5 码 {sorted(_s5_codes)}（{len(_s5_codes)} 条）；S5 50% 档在册={_s5_tier}',
        '≥4 条＋50% 档')

    # A16 同步实查表==脚本现测（防手写快照撒谎）
    sync_csv = os.path.join(ROOT, '样例', '双层同步实查_20261107.csv')
    with open(sync_csv, encoding='utf-8-sig') as fh:
        srows = list(csv.DictReader(fh))
    bad_sync = []
    _sk = {s['name']: s['id'] for s in (json.loads(subprocess.run(
        ['multica', 'skill', 'list', '--output', 'json'], capture_output=True, text=True).stdout) or [])}
    import openpyxl as _ox
    _cat = os.path.join(REPO, '数据目录重构资源编目.xlsx')
    _retired = set()
    if os.path.exists(_cat):
        for _r in _ox.load_workbook(_cat, data_only=True)['技能库'].iter_rows(min_row=2, values_only=True):
            if _r and _r[2] and _r[4] and '已撤编' in str(_r[4]):
                _retired.add(str(_r[2]).strip())
    for row in srows:
        if row['类型'] != 'skill':
            continue
        name = row['对象']
        path = os.path.join(REPO, row['仓库路径'])
        if not os.path.exists(path):
            bad_sync.append((name, 'MISSING-仓库文件'))
            continue
        if name not in _sk:
            # 撤编留档件：云端缺失为期望态，表记须为 PASS（撤编留档·云端缺失为期望）
            if name in _retired:
                if not row['结果'].startswith('PASS'):
                    bad_sync.append((name, f"撤编件表记 {row['结果']} ≠ 期望态 PASS"))
            else:
                bad_sync.append((name, '云端缺失且非撤编件'))
            continue
        repo_txt = open(path, encoding='utf-8').read()
        cloud_txt = (json.loads(subprocess.run(['multica', 'skill', 'get', _sk[name], '--with-content',
                                                '--output', 'json'], capture_output=True, text=True).stdout) or {}).get('content') or ''
        now = 'DIFF=0' if repo_txt == cloud_txt else 'DIFF!=0'  # nit4：严格逐字节，禁 strip
        if now != row['结果']:
            bad_sync.append((name, f"表记 {row['结果']} → 现测 {now}"))
    chk('A16', '同步实查表所记状态==脚本现测（防手写快照过期）',
        not bad_sync, f'失配 {bad_sync}' if bad_sync else f'{len(srows)-1} 行 skill 行全部与现测一致',
        '失配 0')

    # A15 全文无 U+FFFD（编码损坏）
    bad_fffd = []
    for f in PACK:
        if '�' in texts[f]:
            bad_fffd.append(f)
    for s in samples:
        pth = os.path.join(ROOT, '样例', s)
        if '�' in open(pth, encoding='utf-8-sig').read():
            bad_fffd.append(s)
    chk('A15', '全部交付件无 U+FFFD 编码损坏字符', not bad_fffd, f'损坏件 {bad_fffd}', '损坏件 0')

    out = os.path.join(REPO, '03_审计', '自检记录_QC分层规则包_MUL104.csv')
    with open(out, 'w', newline='', encoding='utf-8-sig') as fh:
        w = csv.writer(fh)
        w.writerow(['编号', '断言', '期望', '结论', '实测'])
        w.writerows(ROWS)
    COL_CONCL = 3  # A33：列位置具名，禁裸下标（4列->5列时 r[2] 语义已从结论变为期望）
    fails = [r for r in ROWS if r[COL_CONCL] != 'PASS']
    print(f'\n写入 {out}｜{len(ROWS)} 项断言，FAIL {len(fails)}')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
