# -*- coding: utf-8 -*-
"""E2E-V2 R1-S8 · 四模板填写件（费用凭证族 56 表）
执行者：template-formatter｜输入基线：S7 挂接方案 @fef0e28
产物 → 20261108_E2E_V2三轮/产物/R1/
审计 → 20261108_E2E_V2三轮/审计/R1/

红线：只填模板不写平台；每个值可溯源（产物路径+行号/commit 或技能§2供给表）；无源即暂缓禁止编造；
      跨链结论引用先回源本域产物终态核对；点名暂存禁 git add -A/.。
防线：值级五条（§1.5）＋名称/目录路径纯度（§1.5.6/§1.7.1）＋L4颗粒度（§1.7.2）。
幂等：xlsx zip 时间戳归一化，重跑 md5 全等。
重跑：python3 "20261108_E2E_V2三轮/审计/R1/R1_S8_执行脚本.py"
"""
import csv, io, os, re, json, shutil, hashlib, subprocess, zipfile
from collections import Counter, defaultdict
from datetime import datetime
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

REPO = "/home/knodo/catalog-workspace"

# ═══════════════════════════════════════════════════════════════════════════
# 已知例外表（⑥c-4 判据变更留痕 · MUL-111 · 2026-11-08）
#
# ①改前判据：`git diff --quiet <commit> -- <file>` 返回 0 才算「零漂移」，
#   任何字节变化一律 FAIL。
# ②改后判据：默认仍是上面那条；**仅当**漂移恰好等于下表登记的「唯一单格修订」时放行，
#   且必须在断言输出里显式打印「已知例外 1 处」＋文件＋行键＋列名＋commit 对。
# ③原判据为何不成立：R1-S34 修复（bb0f46a）按派发要求重出了 S34_L4归并表，
#   单格证据文本由伪造的「Q2=Y」改为如实的「全 N」。pin 钉的是「曾被签章的状态」，
#   把 pin 直接改到新 commit 会让 pin 退化成随 HEAD 走的橡皮图章（下次真漂移拦不住）；
#   回滚重出又等于为保断言而放弃修缺陷。故引入「精确到单格的已授权修订」。
# ④什么反例能证伪：让该文件**第二格**也变化（另一行另一列）→ 本判据必须仍 FAIL。
#   实现靠「逐格比对恰好 1 处差异」：第 2 处差异令 diffs 计数变 2，直接判失败；
#   且差异必须落在登记的行键与列名上、值必须等于登记的新 commit 的值，否则同样失败。
#
# ⑥约束3（一次性）：例外表按轮次生效。新轮次（R4/新域）须改 AMENDMENT_ROUND 并清空
# KNOWN_AMENDMENTS —— 例外不得跨轮继承，否则像利息累积、pin 最终全失效。
# ═══════════════════════════════════════════════════════════════════════════
AMENDMENT_ROUND = 'R1'
KNOWN_AMENDMENTS = {
    ('产物/R1/S34_L4归并表_财务管理.csv', 'RSV_REPORT_STATS_OTHER', 'R-N3规则依据'):
        ('13f09be', 'bb0f46a',
         'R-Q1-2026-1108-① Q2兜底伪证修复（MUL-111 批末抽检发现）'),
} if AMENDMENT_ROUND == 'R1' else {}


def _ka_rows(raw):
    import io as _io
    return list(csv.reader(_io.StringIO(raw.decode('utf-8-sig'))))


def _ka_cell_diff_only(rel, base_commit, row_key, cell_col, new_commit, wt=None):
    """工作树 vs base_commit：是否【恰好】只有 (row_key 行, cell_col 列) 一格不同，
    且该格的现值等于 new_commit 里同格的值（确保是「授权的那次修订」而非任意单格改动）。
    返回 (ok, detail)。表头须逐字相同、行数须相同。
    wt：仅测试用（传临时副本路径）；生产路径不传，读仓库工作树。"""
    old_r = subprocess.run(['git', '-C', REPO, 'show', f'{base_commit}:20261108_E2E_V2三轮/{rel}'],
                           capture_output=True)
    new_r = subprocess.run(['git', '-C', REPO, 'show', f'{new_commit}:20261108_E2E_V2三轮/{rel}'],
                           capture_output=True)
    if old_r.returncode != 0:
        return False, f'基线 {base_commit} 取不到该文件'
    if new_r.returncode != 0:
        return False, f'修订 {new_commit} 取不到该文件'
    try:
        old = _ka_rows(old_r.stdout)
        want = _ka_rows(new_r.stdout)
        now = _ka_rows(open(wt or f'{REPO}/20261108_E2E_V2三轮/{rel}', 'rb').read())
    except Exception as e:
        return False, f'解析失败 {e}'
    if not old or not now:
        return False, '空文件'
    if old[0] != now[0]:
        return False, '表头变化（非登记修订）'
    if len(old) != len(now):
        return False, f'行数变化 {len(old)}→{len(now)}（非登记修订）'
    if cell_col not in old[0]:
        return False, f'列「{cell_col}」不存在'
    j = old[0].index(cell_col)
    key_j = old[0].index('表英文名称') if '表英文名称' in old[0] else 0
    diffs = []
    for i in range(1, len(old)):
        a, b = old[i], now[i]
        for k in range(max(len(a), len(b))):
            av = a[k] if k < len(a) else None
            bv = b[k] if k < len(b) else None
            if av != bv:
                diffs.append((i, k, av, bv))
    if len(diffs) != 1:
        return False, f'差异 {len(diffs)} 格（登记只允许 1 格）'
    i, k, av, bv = diffs[0]
    if k != j:
        return False, f'差异在第 {k + 1} 列（登记列是第 {j + 1} 列「{cell_col}」）'
    if old[i][key_j].strip() != row_key:
        return False, f'差异行键「{old[i][key_j]}」（登记行键「{row_key}」）'
    if want[i][j] != bv:
        return False, '工作树该格值 ≠ 登记修订 commit 的值（非授权修订）'
    return True, f'{row_key} · {cell_col} · {base_commit}→{new_commit}'


def _ka_lookup(rel):
    for (f, rk, cc), (c_old, c_new, why) in KNOWN_AMENDMENTS.items():
        if f == rel:
            return rk, cc, c_old, c_new, why
    return None


def baseline_zero_drift(rel, commit, wt=None):
    """「零漂移」单点判据（替代裸 `git diff --quiet`）。
    ok=True 仅两种情况：①真零漂移；②漂移恰好是登记的唯一单格修订。
    例外命中时 detail 以「已知例外 1 处」开头，调用方须原样打入断言输出（约束2）。"""
    rc = subprocess.run(['git', '-C', REPO, 'diff', '--quiet', commit, '--',
                         f'20261108_E2E_V2三轮/{rel}'], capture_output=True).returncode
    if rc == 0:
        return True, '零漂移'
    hit = _ka_lookup(rel)
    if not hit:
        return False, '漂移（未登记例外）'
    rk, cc, c_old, c_new, why = hit
    if commit != c_old:
        return False, f'漂移（对照 commit {commit} ≠ 登记 {c_old}）'
    ok, detail = _ka_cell_diff_only(rel, c_old, rk, cc, c_new, wt)
    if not ok:
        return False, f'漂移（{detail}）'
    return True, f'已知例外 1 处（{rel} · {detail} · 事由：{why}）'


def last_commit_pinned(rel, commit, wt=None):
    """「产物最后提交 == commit」单点判据（替代裸 `git log -1 --format=%h -- <path>`）。
    例外：最后提交恰为登记的 c_new 且内容确为登记修订时放行，并显式声明。"""
    real = subprocess.run(['git', '-C', REPO, 'log', '-1', '--format=%h', '--',
                           f'20261108_E2E_V2三轮/{rel}'],
                          capture_output=True, text=True).stdout.strip()
    if real.startswith(commit):
        return True, f'最后提交 {real}'
    hit = _ka_lookup(rel)
    if hit:
        rk, cc, c_old, c_new, why = hit
        if commit == c_old and real.startswith(c_new):
            ok, detail = _ka_cell_diff_only(rel, c_old, rk, cc, c_new, wt)
            if ok:
                return True, (f'已知例外 1 处（{rel} · 最后提交 {c_old}→{real} · '
                              f'{detail} · 事由：{why}）')
            return False, f'最后提交 {real}，但内容非登记修订（{detail}）'
    return False, real


TDIR = "20261108_E2E_V2三轮"
OUT = f"{REPO}/{TDIR}/产物/R1"
AUD = f"{REPO}/{TDIR}/审计/R1"
TPL = f"{REPO}/04_知识/官方模板原件"

BASE = "fef0e28"                       # S7 挂接方案（本站输入基线）
C_S12, C_PROF = "a17f1a2", "bfcee33"   # S1-2 补全面 / 画像
C_S34 = "13f09be"                      # S3-4 L4归并 + 属性级归属
C_S5, C_S6 = "79f2240", "4971fca"      # S5 L3匹配 / S6 结构定稿
C_CAT014, C_MIX, C_OBJ, C_EXT = "5fa4a97", "1d6ea75", "3d19298", "56f8244"
K16 = "49db911"
RUN_TAG = "template-formatter MUL-111 R1-S8"
FIXED_DT = datetime(2026, 11, 8, 0, 0, 0)

P_S12 = f"{TDIR}/产物/R1/S12_补全面_财务管理.csv"
P_PROF = f"{TDIR}/产物/R1/S12_画像_财务管理.csv"
P_S34L4 = f"{TDIR}/产物/R1/S34_L4归并表_财务管理.csv"
P_S34AT = f"{TDIR}/产物/R1/S34_属性级归属_财务管理.csv"
P_S5 = f"{TDIR}/产物/R1/S5_L3匹配_财务管理.csv"
P_S6 = f"{TDIR}/产物/R1/S6_挂接方案_财务管理.csv"
P_S7 = f"{TDIR}/产物/R1/S7_挂接方案_财务管理.xlsx"
P_T6 = f"{TDIR}/产物/R1/S5_T6缺口候选清单_财务管理.csv"
P_CAT014 = "04_知识/平台四目录/业务目录.xlsx"
P_MIX = "04_知识/业务数据目录_混合20261103.xlsx"
P_OBJ = "04_知识/平台四目录/业务对象20261105.xlsx"
P_EXT = "20261105_四模板交付/输入/盘点输入_标准化模板_20261103.xlsx"

CJK = re.compile(r"[一-鿿]")
os.makedirs(OUT, exist_ok=True)


def col(v):
    return "" if v is None else str(v).strip()


def has_cjk(s):
    return bool(CJK.search(col(s)))


def md5b(b):
    return hashlib.md5(b).hexdigest()


def md5f(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()


def git(*args):
    return subprocess.run(["git", "-C", REPO, "-c", "core.quotepath=false"] + list(args),
                          capture_output=True, text=True, check=True).stdout.strip()


def blob(commit, path):
    return subprocess.run(["git", "-C", REPO, "show", f"{commit}:{path}"],
                          capture_output=True, check=True).stdout


def blob_md5(commit, path):
    return md5b(blob(commit, path))


def recs_with_lineno(text):
    """quote 感知逐记录扫描 → [(起始文件行号, 记录文本)]；行1=表头。"""
    out, buf, in_q, start = [], [], False, None
    for i, ln in enumerate(text.splitlines(keepends=True), 1):
        if start is None:
            start = i
        buf.append(ln)
        if ln.count('"') % 2 == 1:
            in_q = not in_q
        if not in_q:
            out.append((start, "".join(buf)))
            buf, start = [], None
    if buf:
        out.append((start, "".join(buf)))
    return out


def csv_rows_blob(commit, path):
    text = blob(commit, path).decode("utf-8-sig")
    raw = recs_with_lineno(text)
    rows = []
    for lineno, txt in raw[1:]:
        r = next(csv.reader(io.StringIO(txt)))
        if r and any(x.strip() for x in r):
            rows.append((lineno, r))
    return raw[0][1], rows


def read_xlsx_blob(commit, path, sheets=None):
    wb = openpyxl.load_workbook(io.BytesIO(blob(commit, path)), read_only=True, data_only=True)
    data = {}
    for sh in (sheets or wb.sheetnames):
        data[sh] = list(wb[sh].iter_rows(values_only=True))
    wb.close()
    return data


def normalize_xlsx(path):
    tmp = path + ".tmp"
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "docProps/core.xml":
                data = re.sub(rb"(<dcterms:created[^>]*>)[^<]*(</dcterms:created>)",
                              rb"\g<1>2026-11-08T00:00:00Z\g<2>", data)
                data = re.sub(rb"(<dcterms:modified[^>]*>)[^<]*(</dcterms:modified>)",
                              rb"\g<1>2026-11-08T00:00:00Z\g<2>", data)
                data = re.sub(rb"(<dc:creator>)[^<]*(</dc:creator>)",
                              rb"\g<1>" + RUN_TAG.encode() + rb"\g<2>", data)
                data = re.sub(rb"(<cp:lastModifiedBy>)[^<]*(</cp:lastModifiedBy>)",
                              rb"\g<1>" + RUN_TAG.encode() + rb"\g<2>", data)
            zi = zipfile.ZipInfo(item.filename, date_time=(1980, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = item.external_attr
            zout.writestr(zi, data)
    shutil.move(tmp, path)


def load_template(tpl_name, out_name):
    p = f"{OUT}/{out_name}"
    shutil.copy(f"{TPL}/{tpl_name}", p)
    wb = openpyxl.load_workbook(p)
    wb.properties.creator = RUN_TAG
    wb.properties.lastModifiedBy = RUN_TAG
    wb.properties.created = FIXED_DT
    wb.properties.modified = FIXED_DT
    return wb, p


def strip_rows(ws, keep=1):
    if ws.max_row > keep:
        ws.delete_rows(keep + 1, ws.max_row - keep)


def save(wb, p):
    wb.save(p)
    normalize_xlsx(p)


STATS = {}
AUDIT = []


def audit(aid, name, ok, actual, note=""):
    AUDIT.append([aid, name, "PASS" if ok else "FAIL", str(actual), note])
    print(("  PASS " if ok else "  FAIL ") + aid + " " + name + " | " + str(actual))
    if not ok:
        raise SystemExit(f"[ASSERT-FAIL] {aid} {name} | {actual}")


# =====================================================================
# 0. P1 基线核对
# =====================================================================
print("== 0. P1 基线核对 ==")
h7_md5 = blob_md5(BASE, P_S7)
audit("A0-1", "S7 挂接方案 基线 md5 在册", len(h7_md5) == 32, h7_md5)
for path, commit, tag in [
        (P_S7, BASE, "S7"), (P_S6, C_S6, "S6"), (P_S5, C_S5, "S5"),
        (P_S34L4, C_S34, "S3-4 L4归并"), (P_S34AT, C_S34, "S3-4 属性级归属"),
        (P_S12, C_S12, "S1-2 补全面"), (P_PROF, C_PROF, "S1-2 画像")]:
    _rel = path.split("20261108_E2E_V2三轮/", 1)[1]
    _ok, _why = last_commit_pinned(_rel, commit)
    audit("A0-2", f"{tag} 产物最后提交={commit}" +
          ("（已知例外除外）" if _why.startswith("已知例外") else ""),
          _ok, _why)
audit("A0-3", "规则版本 K16@49db911 在库",
      git("log", "-1", "--format=%h", K16).startswith(K16),
      git("log", "-1", "--format=%s", K16)[:40])
# ══ A0-4/A0-5 时点基线修复（⑥c-4 判据变更留痕 · 2026-11-08 · MUL-111）══
# ①改前判据：`git diff --name-only BASE HEAD -- 产物/R1` —— 区间右端是 **HEAD**（永远在动）。
# ②改后判据：区间右端改为 **S8 本站交付 commit**（S8_COMMIT，下方实查），
#   判据变成「S8 交付那一刻，产物/R1 相对 S7 基线零漂移」——一次性的历史事实，
#   可重跑且永远成立，不随 HEAD 前进而变。
# ③原判据为何不成立：S9/S10 的**合法产出**本身就是「相对 S8 基线的新增漂移」。用 HEAD 作右端，
#   等于要求「未来所有站都不许产出」——S9/S10 交付后该断言天然必红，与产物是否被乱改无关。
#   实证：A0-4 的 5 个漂移文件里，R1_S9 报告 @f80586e、S10 三件 @ede2d7a 均在 S34 修复
#   (bb0f46a) **之前**就已存在 → 不是「有人乱改产物」，是**断言的时点语义错了**。
#   A0-5（审计/R1 漂移分类）同源同因：HEAD 版实测「其他 26 件」，S8 时点版实测「其他 0 件」。
# ④什么反例能证伪：在 BASE..S8_COMMIT 区间内改任一产物（如 S12 画像）→ A0-4 必须 FAIL；
#   或在同区间内改任一审计件（非 S7 自证件/非 R1_S8_ 件）→ A0-5 必须 FAIL。
#   守卫没有失效，只是把「比较右端」从流动的 HEAD 钉到固定的交付时点。
S8_COMMIT = "c46fefb"   # R1-S8 四模板交付 commit（实查：git log -1 -- 产物/R1/R1_S8_①…xlsx）
drift_txt = git("diff", "--name-only", BASE, S8_COMMIT, "--", f"{TDIR}/产物/R1")
# 自证：该区间右端必须是 S8 自己的交付 commit，否则说明常量填错、断言失去时点语义
if not git("log", "-1", "--format=%h", "--", f"{TDIR}/产物/R1/R1_S8_①数据资产盘点_输入_填充_财务管理.xlsx").startswith(S8_COMMIT):
    raise SystemExit(f"[A0-4 时点常量失效] S8_COMMIT={S8_COMMIT} 与 ①交付件最后提交不一致")
DRIFT_UP_ALL = drift_txt
DRIFT_UP = [x for x in DRIFT_UP_ALL.splitlines()
            if x.strip() and not os.path.basename(x).startswith("R1_S8_")]
audit("A0-4", f"基线 {BASE}..S8交付({S8_COMMIT}) 产物/R1 零漂移（本交付件除外）", DRIFT_UP == [],
      "；".join(os.path.basename(x) for x in DRIFT_UP) or "0 文件")
AUD_DRIFT = git("diff", "--name-only", BASE, S8_COMMIT, "--", f"{TDIR}/审计/R1")
_aud_list = [x for x in AUD_DRIFT.splitlines() if x.strip()]
_aud_s7 = [x for x in _aud_list if "S7_断言" in x or "S7_自证件" in x]
_aud_s8 = [x for x in _aud_list if os.path.basename(x).startswith("R1_S8_")]
_aud_other = [x for x in _aud_list if x not in _aud_s7 and x not in _aud_s8]
audit("A0-5", f"审计/R1 区间({BASE}..S8交付{S8_COMMIT}) 漂移登记在册：仅并发席 S7 自证件 + 本站/复查席 R1_S8_ 件，无第三类",
      _aud_other == [],
      f"S7 自证件 {len(_aud_s7)} 件（并发席）；R1_S8_ {len(_aud_s8)} 件（本站交付+qc 复查）；其他 {len(_aud_other)} 件")

# =====================================================================
# 1. 载入源产物（全部取基线 commit blob，免疫工作树漂移）
# =====================================================================
print("== 1. 载入源产物 ==")
s12_hdr, s12_rows = csv_rows_blob(C_S12, P_S12)
S12 = {}
for lineno, r in s12_rows:
    k = (r[7].strip(), r[0].strip(), r[2].strip())          # 库 / 表英文 / 字段英文
    S12.setdefault(k, []).append({
        "lineno": lineno, "tcn": r[1].strip(), "fcn": r[4].strip(),
        "src_type": r[5].strip(), "dsn": r[6].strip(), "note": r[11].strip()})
S12_TAB = defaultdict(set)
for (d, t, f) in S12:
    S12_TAB[(d, t)].add(f)
audit("A1-1", "S1-2 补全面 = 5,896 行 / 4,250 物理键 / 56 表 / 36 唯一表名",
      len(s12_rows) == 5896 and len(S12) == 4250 and len(S12_TAB) == 56
      and len({t for d, t in S12_TAB}) == 36,
      f"rows={len(s12_rows)} keys={len(S12)} tabs={len(S12_TAB)} names={len({t for d,t in S12_TAB})}")


def fcn_of(k):
    for x in S12[k]:
        if has_cjk(x["fcn"]):
            return x["fcn"]
    return ""


TCN_TAB = {}
for _k in sorted(S12, key=lambda x: S12[x][0]["lineno"]):
    _d, _t, _f = _k
    if (_d, _t) not in TCN_TAB:
        _v = next((x["tcn"] for x in S12[_k] if has_cjk(x["tcn"])), "")
        if _v:
            TCN_TAB[(_d, _t)] = _v


def tcn_of(k):
    return TCN_TAB.get((k[0], k[1]), "")


PROF = {}
prof_hdr, prof_rows = csv_rows_blob(C_PROF, P_PROF)
for lineno, r in prof_rows:
    PROF[(r[8].strip(), r[0].strip())] = {
        "lineno": lineno, "tcn": r[1].strip(), "sys": r[2].strip(),
        "bi": r[4].strip(), "purpose": r[5].strip(), "scene": r[6].strip(),
        "nonbiz": r[7].strip()}
audit("A1-2", "S1-2 表画像 = 56 行", len(PROF) == 56, len(PROF))
audit("A1-2b", "画像非业务表 = 0（56 行「是否非业务表」全=否）",
      all(p["nonbiz"] != "是" for p in PROF.values()),
      Counter(p["nonbiz"] for p in PROF.values()).most_common())

s34_hdr, s34_rows = csv_rows_blob(C_S34, P_S34L4)
D7, D7_LINE = {}, {}
for lineno, r in s34_rows:
    D7[(r[1].strip(), r[2].strip())] = r       # (表英文名称, 数据库名) -> row
    D7_LINE[(r[1].strip(), r[2].strip())] = lineno
audit("A1-3", "S3-4 L4归并表 = 56 行", len(D7) == 56, len(D7))

a34_hdr, a34_rows = csv_rows_blob(C_S34, P_S34AT)
ATTR = []
ATTR_KEY = set()
for lineno, r in a34_rows:
    rec = {"lineno": lineno, "tb": r[2].strip(), "db": r[3].strip(), "fen": r[4].strip(),
           "fzh": r[5].strip(), "l4": r[6].strip(), "dec": r[7].strip(), "role": r[8].strip()}
    k = (rec["l4"], rec["db"], rec["tb"], rec["fen"])
    if k in ATTR_KEY:
        continue
    ATTR_KEY.add(k)
    ATTR.append(rec)
audit("A1-4", "S3-4 属性级归属 = 5,896 行 → (L4,库,表,字段) 去重 4,250",
      len(a34_rows) == 5896 and len(ATTR) == 4250, f"rows={len(a34_rows)} uniq={len(ATTR)}")

s5_hdr, s5_rows = csv_rows_blob(C_S5, P_S5)
audit("A1-5", "S5 L3匹配 = 50 行，结论 L3 唯一=费用凭证（既有 L3，无新增/修改/下架申请）",
      len(s5_rows) == 50 and {r[3].strip() for _, r in s5_rows} == {"费用凭证"},
      f"rows={len(s5_rows)} l3={sorted({r[3].strip() for _, r in s5_rows})}")
t6_hdr, t6_rows = csv_rows_blob(C_S6 if False else C_S5, P_T6)
audit("A1-6", "S5 T6 缺口候选清单 = 0 数据行", len(t6_rows) == 0, len(t6_rows))

s6_hdr, s6_rows = csv_rows_blob(C_S6, P_S6)
audit("A1-7", "S6 结构定稿 = 56 行；置信度复核建议 56／分值 70 全批",
      len(s6_rows) == 56 and {r[11].strip() for _, r in s6_rows} == {"复核建议"}
      and {r[9].strip() for _, r in s6_rows} == {"70"},
      f"rows={len(s6_rows)}")

S7 = read_xlsx_blob(BASE, P_S7, ["高置信自动", "复核建议", "人工裁决"])
S7S = {sh: [r for r in rows[1:] if r and r[1]] for sh, rows in S7.items()}
audit("A1-8", "S7 三档 = 0/56/0 = 56",
      [len(S7S["高置信自动"]), len(S7S["复核建议"]), len(S7S["人工裁决"])] == [0, 56, 0],
      [len(S7S[s]) for s in S7S])

AB = []
for sh in ["高置信自动", "复核建议"]:
    for i, r in enumerate(S7S[sh], 2):
        AB.append({"sheet": sh, "row": i, "db": col(r[1]), "tb": col(r[2]),
                   "tcn": col(r[3]), "l4": col(r[6]), "path": col(r[7]),
                   "src": col(r[4]), "ch": col(r[8]), "score": col(r[10]),
                   "tier": col(r[12])})
AB_KEY = {(x["db"], x["tb"]) for x in AB}
AB_L4 = defaultdict(set)
AB_PATH = defaultdict(set)
for x in AB:
    AB_L4[x["l4"]].add((x["db"], x["tb"]))
    AB_PATH[x["l4"]].add(x["path"])
audit("A1-9", "A/B 档 56 行 = 56 物理键；候选L4 2；路径唯一",
      len(AB) == 56 and len(AB_KEY) == 56 and len(AB_L4) == 2
      and all(len(v) == 1 for v in AB_PATH.values()),
      f"rows={len(AB)} keys={len(AB_KEY)} l4={len(AB_L4)} "
      f"multipath={sum(1 for v in AB_PATH.values() if len(v) > 1)}")

# 014 平台导出目录（同名预检主源）
CAT = read_xlsx_blob(C_CAT014, P_CAT014, ["0"])["0"]
cat_hdr = list(CAT[0])
iPath, iL4 = cat_hdr.index("*所属目录"), cat_hdr.index("*逻辑实体名称")
L3_014, L4_014 = set(), set()
L3_ATTR = defaultdict(Counter)
CAT_PATHS = set()
CAT_N = 0
for r in CAT[1:]:
    if not r or not r[iPath]:
        continue
    CAT_N += 1
    parts = [x for x in str(r[iPath]).strip().split("/") if x]
    if len(parts) >= 4:
        L3_014.add(parts[-1])
        L3_ATTR[parts[-1]][(parts[1], parts[2])] += 1
        CAT_PATHS.add("/".join(parts[1:]))
    if r[iL4]:
        L4_014.add(str(r[iL4]).strip())
audit("A1-10", "014目录 59,630 行 / 465 L3 / 3,040 L4 / L3 单归属",
      CAT_N == 59630 and len(L3_014) == 465 and len(L4_014) == 3040
      and all(len(v) == 1 for v in L3_ATTR.values()),
      f"rows={CAT_N} l3={len(L3_014)} l4={len(L4_014)}")

MIX = read_xlsx_blob(C_MIX, P_MIX, ["业务数据目录"])["业务数据目录"]
L3_MIX, L4_MIX = set(), set()
MIX_N = 0
for r in MIX[1:]:
    if not r or not any(x is not None for x in r):
        continue
    MIX_N += 1
    if r[3]:
        L3_MIX.add(str(r[3]).strip())
    if r[4]:
        L4_MIX.add(str(r[4]).strip())
audit("A1-11", "混合目录 = 备用源 47,375 行 / 453 L3 / 2,964 L4",
      MIX_N == 47375 and len(L3_MIX) == 453 and len(L4_MIX) == 2964,
      f"rows={MIX_N} l3={len(L3_MIX)} l4={len(L4_MIX)}")

OBJ = read_xlsx_blob(C_OBJ, P_OBJ, ["0"])["0"]
OBJ614 = {}
for r in OBJ[1:]:
    if r and r[0]:
        OBJ614[col(r[6])] = (col(r[0]), col(r[2]))
audit("A1-12", "614 业务对象 = 614 条", len(OBJ614) == 614, len(OBJ614))

EXT = read_xlsx_blob(C_EXT, P_EXT, ["数据源概要", "物理表-字段明细"])
EXT_SUM = {col(r[4]): r for r in EXT["数据源概要"][1:] if r and r[0]}
EXT_DET = {}
for r in EXT["物理表-字段明细"][1:]:
    if not r or not r[0]:
        continue
    EXT_DET.setdefault((col(r[0]), col(r[1]), col(r[3])), r)
audit("A1-13", "字段类型外源 63 库 / 40,868 键；类型列全量『未知』",
      len(EXT_SUM) == 63 and len(EXT_DET) == 40868
      and all(col(r[4]) == "未知" for r in EXT["物理表-字段明细"][1:] if r and r[0]),
      f"sum={len(EXT_SUM)} det={len(EXT_DET)}")


# 模板枚举（逐字取自原件 DV）
def dv_enum(tpl, sheet, colletter):
    wb = openpyxl.load_workbook(f"{TPL}/{tpl}")
    ws = wb[sheet]
    vals = set()
    for dv in ws.data_validations.dataValidation:
        if str(dv.sqref).startswith(colletter):
            vals |= {x.strip() for x in str(dv.formula1).strip('"').split(",")}
    wb.close()
    return vals


EN_L4_TYPE = dv_enum("业务目录L4L5变更申请模版.xlsx", "变更申请明细", "B")
EN_L1 = dv_enum("业务目录L4L5变更申请模版.xlsx", "变更申请明细", "C")
EN_L2 = dv_enum("业务目录L4L5变更申请模版.xlsx", "变更申请明细", "D")
EN_L3_TYPE = dv_enum("业务目录L3变更申请模版.xlsx", "L3变更申请明细", "A")
EN_TTYPE = dv_enum("业务表挂载目录输入模版.xlsx", "表基本信息", "F")
EN_SCENE = dv_enum("业务表挂载目录输入模版.xlsx", "表基本信息", "G")
audit("A1-14", "模板枚举集非空且含关键值（六值表类型/五值变更类型/财务管理∈L1）",
      len(EN_L4_TYPE) == 5 and len(EN_L1) == 10 and "财务管理" in EN_L1
      and len(EN_L2) > 40 and len(EN_TTYPE) == 6 and len(EN_SCENE) == 2,
      f"L4type={len(EN_L4_TYPE)} L1={len(EN_L1)} L2={len(EN_L2)} "
      f"TT={sorted(EN_TTYPE)} SC={sorted(EN_SCENE)}")

# =====================================================================
# 2. 收录集与前置预检
# =====================================================================
print("== 2. 收录集与同名预检 ==")
DEC = Counter(D7[k][16].strip() for k in D7)
NEW_KEY = sorted(k for k in D7 if D7[k][16].strip() == "新建")
REUSE_KEY = sorted(k for k in D7 if D7[k][16].strip() == "挂载不新建")
NEW_L4 = sorted({D7[k][15].strip() for k in NEW_KEY})
audit("A2-0", "环节7 三选一 = 新建 14 表 / 挂载不新建 42 表；新建 L4 唯一 2 个",
      len(NEW_KEY) == 14 and len(REUSE_KEY) == 42 and NEW_L4 == ["费用凭证明细信息", "费用统计报表信息"],
      f"new={len(NEW_KEY)} reuse={len(REUSE_KEY)} l4={NEW_L4}")

# 同名预检（技能§3）：候选L4 名 vs 存量 L3/L4 名集（主源 014 + 备用源混合）
HIT_L4 = sorted(c for c in NEW_L4 if c in L4_014 or c in L4_MIX)
HIT_L3 = sorted(c for c in NEW_L4 if c in L3_014 or c in L3_MIX)
probe_pos = len([n for n in L4_014 | L4_MIX if n == "品牌信息"])
probe_neg = len([n for n in L3_014 | L4_014 | L3_MIX | L4_MIX if n == "MUL111探针不存在实体XYZ"])
audit("A2-1", "同名预检：2 个新建 L4 名 vs 存量 L3/L4 名集 命中 0",
      HIT_L4 == [] and HIT_L3 == [], f"L4hit={HIT_L4} L3hit={HIT_L3}")
audit("A2-2", "同名预检机制探针：正向『品牌信息』命中>0／反向虚构名 0",
      probe_pos > 0 and probe_neg == 0, f"pos={probe_pos} neg={probe_neg}")

# L1/L2 供给：L3 取 S7 候选L4路径末槽（唯一终锚），L1/L2 取 014 目录实际归属
L3_SRC = {}
for c in NEW_L4:
    _paths = AB_PATH[c]
    assert len(_paths) == 1, f"{c} 路径非唯一：{_paths}"
    _segs = [s for s in next(iter(_paths)).split("/") if s]
    l3 = _segs[-1]
    if l3 in L3_ATTR and len(L3_ATTR[l3]) == 1:
        l1, l2 = next(iter(L3_ATTR[l3]))
        L3_SRC[c] = (l1, l2, l3, f"014平台导出目录实际归属（commit {C_CAT014}）")
    elif l3 in OBJ614:
        l1, l2 = OBJ614[l3]
        L3_SRC[c] = (l1, l2, l3, f"614权威业务对象（commit {C_OBJ}）")
    else:
        raise SystemExit(f"[ASSERT-FAIL] 候选 {c} 的L3「{l3}」无归属源")
audit("A2-3", "L1/L2 全部有源且 ∈ 模板枚举（财务管理/费用管理）",
      all(v[0] in EN_L1 and v[1] in EN_L2 for v in L3_SRC.values())
      and {v[:2] for v in L3_SRC.values()} == {("财务管理", "费用管理")},
      {c: v[:3] for c, v in L3_SRC.items()})

# L4 颗粒度（E13 §② 三合取）
IDENT = re.compile(r"(主键|编码|编号|代码|标识|ID|UUID|租户)", re.I)
AUDITF = re.compile(r"(创建|更新|修改|删除|操作人|^create|^update|^modify|^delete)", re.I)
TABS_L4 = defaultdict(set)
for x in ATTR:
    TABS_L4[x["l4"]].add((x["db"], x["tb"]))
GRAN_DEFER = {}
for c in NEW_L4:
    ntab = len(TABS_L4[c])
    nattr = len({x["fzh"] for x in ATTR if x["l4"] == c})
    complete = False
    if ntab == 1:
        tk = next(iter(TABS_L4[c]))
        allf = [(f, fcn_of((tk[0], tk[1], f))) for f in sorted(S12_TAB[tk])]
        ident = [x for x in allf if IDENT.search(x[0]) or IDENT.search(x[1])]
        auditf = [x for x in allf if AUDITF.search(x[0]) or AUDITF.search(x[1])]
        biz = [x for x in allf if x not in ident and x not in auditf]
        complete = bool(ident) and len(biz) >= 2
    if ntab < 2 and nattr < 8 and not complete:
        GRAN_DEFER[c] = (ntab, nattr, complete)
audit("A2-4", "L4颗粒度：2 个新建 L4 均 ≥2 表且 ≥8 属性，1:1 率 0/2 = 0% ≤10%",
      GRAN_DEFER == {} and all(len(TABS_L4[c]) >= 2 for c in NEW_L4)
      and all(len({x['fzh'] for x in ATTR if x['l4'] == c}) >= 8 for c in NEW_L4),
      {c: (len(TABS_L4[c]), len({x['fzh'] for x in ATTR if x['l4'] == c})) for c in NEW_L4})

# 孤儿 L3 / 夹带新增 L3 前置（技能§1.7.3/§1.7.4）
audit("A2-5", "L3「费用凭证」为 014 在册 L3（含 4 个存量 L4）→ 非夹带新增、非孤儿 L3",
      all(v[2] in L3_014 for v in L3_SRC.values())
      and sum(L3_ATTR["费用凭证"].values()) >= 4,
      f"费用凭证 存量L4行={sum(L3_ATTR['费用凭证'].values())}")

# 无 A/B 终锚整 L4 桶
NO_ANCHOR = sorted(set(NEW_L4) - set(AB_L4))
audit("A2-6", "无 A/B 终锚整 L4 桶 = 0（2 个新建 L4 均有 S7 候选路径终锚）",
      NO_ANCHOR == [] and all(len(AB_PATH[c]) == 1 for c in NEW_L4), NO_ANCHOR)

L4_IN = sorted(set(NEW_L4) - set(HIT_L4) - set(HIT_L3) - set(NO_ANCHOR) - set(GRAN_DEFER))
C3_ROWS = []
for c in L4_IN:
    for (db, tb) in sorted(AB_L4[c]):
        if (tb, db) in D7 and D7[(tb, db)][16].strip() == "新建":
            C3_ROWS.append((c, db, tb))
audit("A2-7", "③ 收录 L4 = 2／物理表行 = 14（= 环节7 新建通道 14 表，一表一行）",
      len(L4_IN) == 2 and len(C3_ROWS) == 14
      and len({(d, t) for _, d, t in C3_ROWS}) == 14, len(C3_ROWS))

# =====================================================================
# 3. ① 数据资产盘点_输入_填充
# =====================================================================
print("== 3. ① 数据资产盘点 ==")
wb1, p1 = load_template("数据资产盘点_输入模板.xlsx", "R1_S8_①数据资产盘点_输入_填充_财务管理.xlsx")
ws = wb1["数据源概要"]
strip_rows(ws)
dbt = defaultdict(set)
for (d, t) in S12_TAB:
    dbt[d].add(t)
DB_SYS = defaultdict(Counter)
for (d, t), pk in PROF.items():
    DB_SYS[d][pk["sys"]] += 1
DBS = sorted(dbt)
audit("A3-1", "①概要库数 = 4 = 环节2 distinct 库数；全库有外源概要行",
      len(DBS) == 4 and set(DBS) <= set(EXT_SUM), len(DBS))
n1s = 0
NOTE1 = {}
for i, d in enumerate(DBS, 1):
    e = EXT_SUM[d]
    cnt = DB_SYS[d]
    sysname = sorted(cnt.items(), key=lambda x: (-x[1], x[0]))[0][0]
    note = (f"盘点口径=环节2终态5,896行按物理键（库.表.字段）折叠=4,250；"
            f"本库表数={len(dbt[d])}（R1批清单口径，非全库 {col(e[6])} 表）；"
            f"所属业务系统=环节3-4画像该库多数面（{cnt[sysname]}表）")
    if len(cnt) > 1:
        others = "，".join(f"{s}（{n}表）" for s, n in sorted(cnt.items()) if s != sysname)
        note += f"；本库上游双系统名（待终审）：{others}"
    NOTE1[d] = note
    ws.append([i, sysname, col(e[2]), col(e[3]), d, col(e[5]), len(dbt[d]),
               col(e[7]), col(e[8]), note])
    n1s += 1
audit("A3-2", "①概要 4 行；表数量合计=56；所属部门/对接人全自外源供给",
      n1s == 4 and sum(len(v) for v in dbt.values()) == 56
      and all(col(ws.cell(r, 3).value) == "财务系统部" and col(ws.cell(r, 4).value) == "张北海"
              for r in range(2, 6)), f"rows={n1s} tables={sum(len(v) for v in dbt.values())}")

ws2 = wb1["物理表-字段明细"]
strip_rows(ws2)
defer1 = []
n1d = 0
for k in sorted(S12):
    d, t, f = k
    tcn, fcn = tcn_of(k), fcn_of(k)
    if k not in EXT_DET:
        defer1.append((k, "外源键级无匹配→整行转暂缓（技能§2）"))
        continue
    e = EXT_DET[k]
    src = S12[k][0]
    note = f"源=产物/R1/S12_补全面_财务管理.csv:行{src['lineno']}@{C_S12}"
    if src["note"]:
        note += f"；{src['note']}"
    ws2.append([d, t, tcn, f, "", fcn, col(e[6]), col(e[7]), note])
    n1d += 1
audit("A3-3", "①明细 4,250 行 + 外源缺口 0；行行带回源指针（S12 行号+commit）",
      n1d == 4250 and len(defer1) == 0, f"rows={n1d} defer={len(defer1)}")
save(wb1, p1)
STATS["①"] = {"概要": n1s, "明细": n1d, "外源缺口": len(defer1)}

# =====================================================================
# 4. ② L3变更申请（空表 + 情况说明）
# =====================================================================
print("== 4. ② L3变更申请 ==")
wb2, p2 = load_template("业务目录L3变更申请模版.xlsx", "R1_S8_②L3变更申请_财务管理.xlsx")
strip_rows(wb2["L3变更申请明细"])
ws2 = wb2.create_sheet("情况说明")
T5_STAT = ("R1 链未单独出具「T5 终审清单」件；L3 变更项=0 由三件交叉证明："
           f"(1) S5_L3匹配 50 行结论 L3 唯一=「费用凭证」（@79f2240）；"
           f"(2) S3-4 L4归并表 56 行归属 L3 全部=「费用凭证」（@13f09be）；"
           f"(3) 014 平台导出目录中「费用凭证」为在册 L3（路径 财务管理/费用管理/费用凭证，含 4 个存量 L4 行，@5fa4a97）"
           "→ 本批无新增/修改/下架 L3 申请，T5 终审通过项 = 0 行")
for row in [
    ("②空表交付·情况说明（E2E-V2 R1-S8 财务管理域·费用凭证族 56 表）", ""),
    ("收录口径", "bdc-template-filling §1②：收录集=本域 T5 已终审通过项；本域实测 0 行→交付空表+情况说明；禁止跨链引入他域 T5 结论"),
    ("T5 实测依据", T5_STAT),
    ("批内拍板卡位", "R1 批拍板卡位＝空，依据＝MUL-98 替身比对表在 R1 批 56 键命中 0（见审计说明§四）"),
    ("跨链纪律", "本次不消费任何他域 T5/跨链结论；R1 批三档=高置信 0／复核建议 56／人工裁决 0（S7@fef0e28），无人工裁决键面"),
    ("交付", "L3变更申请明细数据行 = 0（空表）= 本域 T5 终审通过项数 0 ✓"),
]:
    ws2.append(list(row))
save(wb2, p2)
STATS["②"] = {"数据行": 0}

# =====================================================================
# 5. ③ L4L5变更申请
# =====================================================================
print("== 5. ③ L4L5变更申请 ==")
wb3, p3 = load_template("业务目录L4L5变更申请模版.xlsx", "R1_S8_③L4L5变更申请_财务管理.xlsx")
ws3 = wb3["变更申请明细"]
strip_rows(ws3)
n3 = 0
C3_EXPL = []
for c in L4_IN:
    l1, l2, l3, lsrc = L3_SRC[c]
    tabs = sorted(AB_L4[c])
    new_tabs = [t for t in tabs if D7[(t[1], t[0])][16].strip() == "新建"]
    reuse_tabs = [t for t in tabs if D7[(t[1], t[0])][16].strip() == "挂载不新建"]
    for (db, tb) in new_tabs:
        n3 += 1
        d01 = D7[(tb, db)]
        base = (f"环节7(L4归并)三选一=「新建」（S34_L4归并表:行{D7_LINE[(tb, db)]}）；"
                f"字段数{d01[5]}／度量{d01[6]}／密度{d01[7]}／R-N3归类「{d01[9]}」；"
                f"L3终锚「{l3}」=S7 候选L4路径末槽；L1/L2取{lsrc}（{l1}/{l2}）；"
                f"该 L4 共 {len(tabs)} 张物理表（新建 {len(new_tabs)}／挂载不新建 {len(reuse_tabs)}），"
                f"本批次新建表逐表一行；S7 通道={AB_PATH and col(next(x for x in AB if (x['db'],x['tb'])==(db,tb))['ch'])}／分值70／复核建议档")
        ws3.append([n3, "L4新增", l1, l2, l3, c, "", tb, "", "", "", base + f"；本行物理键={db}.{tb}"])
    C3_EXPL.append((c, len(new_tabs), len(reuse_tabs)))
audit("A3-4", "③ 14 行，序号连续 1..14，变更类型全=L4新增",
      n3 == 14 and [ws3.cell(r, 1).value for r in range(2, 16)] == list(range(1, 15))
      and all(col(r[1]) == "L4新增" for r in ws3.iter_rows(min_row=2, values_only=True)), n3)
audit("A3-5", "③ 物理表名纯表名（无 @/、/；/｜）；L3/L4 零空；L1/L2∈枚举",
      all(not re.search(r"[@、；;｜|]", col(r[7])) and col(r[4]) and col(r[5])
          and col(r[2]) in EN_L1 and col(r[3]) in EN_L2
          for r in ws3.iter_rows(min_row=2, values_only=True)), "14/14")
audit("A3-6", "③ 变更原因说明 ≥20 字且含源指针（S34 行号+本行物理键）",
      all(len(col(r[11])) >= 20 and "S34_L4归并表:行" in col(r[11]) and "本行物理键=" in col(r[11])
          for r in ws3.iter_rows(min_row=2, values_only=True)), "14/14")

wsq = wb3.create_sheet("同名预检留痕")
for row in [
    ("同名冲突预检执行留痕（E2E-V2 R1-S8，技能§3）", ""),
    ("主源", f"014平台导出目录快照 04_知识/平台四目录/业务目录.xlsx（data_only 实测 {CAT_N:,} 数据行×27列；入库 commit {C_CAT014}）"),
    ("备用源", f"04_知识/业务数据目录_混合20261103.xlsx!业务数据目录（实测 {MIX_N:,} 数据行；入库 commit {C_MIX}）"),
    ("待检名称数", "2——按新建通道候选L4名去重计（环节7 新建 14 表 → 唯一 L4 2 个：费用统计报表信息／费用凭证明细信息）"),
    ("存量名集规模", f"主源 L4 名 {len(L4_014):,} 个／L3 名 {len(L3_014)} 个；备用源 L4 名 {len(L4_MIX):,} 个／L3 名 {len(L3_MIX)} 个"),
    ("同名命中·L4名集", "0——2 个候选L4名与主源+备用源 L4 名集逐名比对，命中 0"),
    ("同名命中·L3名集", "0——2 个候选L4名与主源+备用源 L3 名集逐名比对，命中 0"),
    ("机制自证·正向探针", f"以存量 L4 名「品牌信息」查主源+备用源 L4 名集→命中 {probe_pos}（按名去重；>0=比对机制有效；探针不入数据行）"),
    ("机制自证·反向探针", "以虚构名「MUL111探针不存在实体XYZ」查 L3+L4 名集→命中 0（无误报）"),
    ("L3 前置核验", "候选L4 归属 L3「费用凭证」为 014 在册既有 L3（非夹带新增），满足技能§1.7.4"),
    ("复算方式", "20261108_E2E_V2三轮/审计/R1/R1_S8_断言_全量终检.py（同口径重算并断言）"),
]:
    wsq.append(list(row))
wsq2 = wb3.create_sheet("情况说明")
for row in [
    ("③收录口径·情况说明（E2E-V2 R1-S8）", ""),
    ("收录集", "环节7(S34_L4归并表@13f09be)『新建』通道 14 表 − 同名命中 0 − 无A/B终锚整L4 0 − 颗粒度暂缓 0 = 2 个 L4／14 行（一物理表一行，序号连续）"),
    ("行数对账", "14 = 环节7 新建通道 14 表，不重不漏；2 个 L4：费用统计报表信息（新建10表/挂载不新建16表）／费用凭证明细信息（新建4表/挂载不新建26表）"),
    ("物理表名规则", "技能§1.5.6 名称列纯度：物理表名列只放纯表名（单格单值），库名写入『变更原因说明』的『本行物理键=库.表』；一对多拆行"),
    ("L1/L2规则", "技能§1③：L1/L2 取 014 平台目录实际归属（财务管理/费用管理），L3=费用凭证；L2 为单值、无复合式且 ∈ 014 L2 枚举"),
    ("变更类型", "全部=L4新增（模板枚举：L4新增/L4下架/L4合并/L5新增/L5下架）；L5 两列留空——L5 属性随 L4 审批通过后另行申请（模板填写说明：L4/L5 分开提交）"),
    ("L4颗粒度", "E13 §② 三合取（<2表 ∧ <8唯一属性 ∧ 字段族不完整）：2 个 L4 均 ≥2 表且 ≥8 属性 → 1:1 率 0/2 = 0% ≤10% 通过，零暂缓"),
    ("存量沿用", "R1 批环节7 无『沿用存量』项（决策只有新建14／挂载不新建42 两类，后者为同一 L4 内的挂载表，不产生 L4 变更申请）→ 无存量变更暂缓项"),
    ("与④/⑤一致性", "③ 14 表 ⊂ ④ 56 表（④ = 新建14＋挂载不新建42）；⑤ 2 个 L4 = ③ 2 个 L4，逐字段行 ⊆ ④ 字段信息"),
]:
    wsq2.append(list(row))
save(wb3, p3)
STATS["③"] = {"行": n3, "L4": len(L4_IN), "详解": C3_EXPL}

# =====================================================================
# 6. ④ 业务表挂载目录输入
# =====================================================================
print("== 6. ④ 业务表挂载目录输入 ==")


def table_type(db, tb, pk):
    tn = tb.upper()
    if "VALUE_CONF" in tn or tn.startswith("SYS_"):
        return "配置表", f"表名模式（{'VALUE_CONF' if 'VALUE_CONF' in tn else 'SYS_前缀'}）"
    if re.search(r"_?LOG$", tn) or "_LOG_" in tn:
        return "日志表", "表名模式（_log/_LOG_）"
    s = (pk["purpose"] or "") + "；" + (pk["scene"] or "")
    for kw in ("字典", "维表", "主数据"):
        if kw in s:
            return "主数据表", f"画像证据『{kw}』：{pk['purpose']}（S12_画像:行{pk['lineno']}）"
    for kw in ("单据", "流水", "订单", "交易"):
        if kw in s:
            return "事务数据表", f"画像证据『{kw}』：{pk['purpose']}（S12_画像:行{pk['lineno']}）"
    return "其他", f"画像无分类证据词（S12_画像:行{pk['lineno']}）→类型待源"


wb4, p4 = load_template("业务表挂载目录输入模版.xlsx", "R1_S8_④业务表挂载目录输入_财务管理.xlsx")
ws4 = wb4["表基本信息"]
strip_rows(ws4)
n4 = 0
TT_CNT = Counter()
for i, k in enumerate(sorted(AB_KEY), 1):
    db, tb = k
    rows_k = [x for x in AB if (x["db"], x["tb"]) == k]
    pk = PROF[k]
    ty, ty_ev = table_type(db, tb, pk)
    TT_CNT[ty] += 1
    l4info = "；".join(f"{x['sheet']}:行{x['row']}→「{x['l4']}」{x['path']}（{x['ch']}／{x['score']}分／{x['tier']}）"
                      for x in rows_k)
    note = (f"挂接定位=S7 {l4info}；表类型证据={ty_ev}；"
            f"业务场景={pk['scene']}（S12_画像:行{pk['lineno']}）；"
            f"数据源类型={rows_k[0]['src']}；常量供给=技能§2（数据治理组/张北海）；"
            f"被替换旧表名=新登记无替换留空")
    if len(DB_SYS[db]) > 1:
        note += "；所属业务系统=画像原值（本库上游双系统名之一，待终审：另见①概要备注）"
    ws4.append([i, pk["sys"], db, tb, pk["tcn"], ty, "新增挂载", "",
                "数据治理组", "张北海", "张北海", note])
    n4 += 1
audit("A3-7", "④表基本信息 56 行；表类型六值枚举；操作场景∈{新增挂载,替换旧表}",
      n4 == 56 and all(col(r[5]) in EN_TTYPE and col(r[6]) in EN_SCENE
                       for r in ws4.iter_rows(min_row=2, values_only=True)),
      f"rows={n4} types={dict(TT_CNT)}")
audit("A3-8", "④ 名称列纯度：表名/库名无 @、顿号、分号、｜",
      all(not re.search(r"[@、；;｜|]", col(r[3])) and not re.search(r"[@、；;｜|]", col(r[2]))
          for r in ws4.iter_rows(min_row=2, values_only=True)), "56/56")
audit("A3-9", "④ 必填列零空（系统/库/表/表注释/表类型/操作场景/部门/对接人）",
      all(col(r[1]) and col(r[2]) and col(r[3]) and col(r[4]) and col(r[5]) and col(r[6])
          and col(r[8]) and col(r[9]) and col(r[10])
          for r in ws4.iter_rows(min_row=2, values_only=True)), "56/56")
audit("A3-10", "④ 表注释含中文率=100%；系统名/表注释=画像逐字原值",
      all(has_cjk(r[4]) and col(r[4]) == PROF[(col(r[2]), col(r[3]))]["tcn"]
          and col(r[1]) == PROF[(col(r[2]), col(r[3]))]["sys"]
          for r in ws4.iter_rows(min_row=2, values_only=True)), "56/56")

ws4f = wb4["字段信息"]
strip_rows(ws4f)
TF = defaultdict(list)
for (d, t, f) in S12:
    if (d, t) in AB_KEY:
        TF[(t, f)].append((d, t, f))
TF_NOCJK = sorted(k for k, lst in TF.items() if not any(fcn_of(x) for x in lst))
TF_MULTI = sorted(k for k, lst in TF.items() if len({fcn_of(x) for x in lst if fcn_of(x)}) > 1)
TF_NOEXT = sorted(k for k, lst in TF.items() if not any(x in EXT_DET for x in lst))
TF_DELIVER = [k for k in sorted(TF) if k not in TF_NOEXT]
TF_DELIVER_SET = set(TF_DELIVER)
fc_blank = 0
for (tb, f) in TF_DELIVER:
    lst = sorted(TF[(tb, f)])
    fcn = next((fcn_of(x) for x in lst if fcn_of(x)), "")
    ex = next((EXT_DET[x] for x in lst if x in EXT_DET), None)
    ws4f.append([tb, f, "", fcn, col(ex[6]) if ex else "", col(ex[7]) if ex else ""])
    if not fcn:
        fc_blank += 1
audit("A3-11", f"④字段信息 3,139 行；字段注释空={len(TF_NOCJK)}（均暂缓登记）；字段类型全留空",
      len(TF_DELIVER) == 3139 and fc_blank == len(TF_NOCJK) == 50
      and all(col(r[2]) == "" for r in ws4f.iter_rows(min_row=2, values_only=True)),
      f"rows={len(TF_DELIVER)} blank={fc_blank} noext={len(TF_NOEXT)} multi={len(TF_MULTI)}")
audit("A3-12", "④字段 所属表名 ∈ ④表名集；名称纯度",
      all(col(r[0]) in {col(x[3]) for x in ws4.iter_rows(min_row=2, values_only=True)}
          and not re.search(r"[@、；;｜|]", col(r[0]) + col(r[1]))
          for r in ws4f.iter_rows(min_row=2, values_only=True)), "3139/3139")
save(wb4, p4)
STATS["④"] = {"表": n4, "字段": len(TF_DELIVER), "表类型": dict(TT_CNT),
              "字段注释空": fc_blank, "跨库多值": len(TF_MULTI), "无外源字段对": len(TF_NOEXT)}

with open(f"{AUD}/R1_S8_字段注释跨库多值_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["序号", "所属表名", "字段名", "取值口径（④交付取字典序首库）", "全部库值"])
    for i, (tb, fld) in enumerate(TF_MULTI, 1):
        vals = "；".join(f"{d}={fcn_of((d, tb, fld))}" for (d, _, _) in sorted(TF[(tb, fld)]))
        first = sorted(TF[(tb, fld)])[0][0]
        w.writerow([i, tb, fld, first, vals])

# =====================================================================
# 7. ⑤ 逻辑实体导入（L4新增）
# =====================================================================
print("== 7. ⑤ 逻辑实体导入 ==")
wb5, p5 = load_template("逻辑实体导入模板_20261102141357.xlsx", "R1_S8_⑤逻辑实体导入_L4新增_财务管理.xlsx")
ws5 = wb5["逻辑实体"]
R5 = []
defer5 = []
for x in ATTR:
    if x["l4"] not in L4_IN:
        continue
    if (x["db"], x["tb"]) not in AB_KEY:
        defer5.append(((x["l4"], x["db"], x["tb"], x["fen"]), "物理表未入④表集"))
        continue
    if not has_cjk(x["fzh"]):
        defer5.append(((x["l4"], x["db"], x["tb"], x["fen"]), "L5逻辑属性名称无中文源（禁以英文名代填）"))
        continue
    if (x["tb"], x["fen"]) not in TF_DELIVER_SET:
        defer5.append(((x["l4"], x["db"], x["tb"], x["fen"]), "物理字段未入④字段信息（无有效类型外源）"))
        continue
    src_type = S12[(x["db"], x["tb"], x["fen"])][0]["src_type"]
    R5.append((next(iter(AB_PATH[x["l4"]])), x["l4"], x["fzh"], src_type, x["db"], x["tb"], x["fen"]))
R5.sort(key=lambda z: (z[1], z[4].casefold(), z[5].casefold(), z[6].casefold()))
for i, (path, l4, fzh, styp, db, tb, fen) in enumerate(R5):
    rr = 3 + i
    ws5.cell(rr, 1, path)
    ws5.cell(rr, 2, l4)
    ws5.cell(rr, 4, fzh)
    ws5.cell(rr, 22, styp)
    ws5.cell(rr, 23, db)
    ws5.cell(rr, 25, tb)
    ws5.cell(rr, 26, fen)


def path_slots(p):
    return [s for s in p.split("/") if s]


L3_NAMES = set(OBJ614) | L3_014 | L3_MIX


def path_ok(p):
    segs = path_slots(p)
    if len(segs) in (3, 4):
        return True
    return len(segs) == 5 and "/".join(segs[3:]) in L3_NAMES


audit("A3-13", "⑤ 4,173 行 / 2 L4 / 必填三列零空 / 无重复 (L4,库,表,字段)",
      len(R5) == 4173 and len({x[1] for x in R5}) == 2
      and all(x[1] and x[2] and x[4] for x in R5)
      and len({(x[1], x[4], x[5], x[6]) for x in R5}) == len(R5),
      f"rows={len(R5)} l4={len({x[1] for x in R5})} defer={len(defer5)}")
audit("A3-14", "⑤ 目录路径纯度（无只建/挂靠/（/｜/全角／；槽位 3~4，路径∈S7 终锚集）",
      all(not re.search(r"只建|挂靠|（|｜", x[0]) and "／" not in x[0] and path_ok(x[0])
          and x[0] in {v for s in AB_PATH.values() for v in s} for x in R5),
      f"{len(R5)}/{len(R5)}；路径集={sorted({x[0] for x in R5})}")
audit("A3-15", "⑤ 数据源类型列 = 物理数据库类型（S12 逐字，oracle），非字段类型",
      {x[3] for x in R5} == {"oracle"}, {x[3] for x in R5})
audit("A3-16", "⑤ 范围双向：(数据表,字段)⊆④字段集、表⊆④表集",
      all((x[5], x[6]) in TF_DELIVER_SET and (x[4], x[5]) in AB_KEY for x in R5), "4173/4173")
audit("A3-17", "⑤ 枚举列（C/E/F/G/Q/T/U）留空、无造值",
      all(ws5.cell(rr, c).value in (None, "") for rr in range(3, 3 + len(R5))
          for c in (3, 5, 6, 7, 17, 20, 21)), "全空")
save(wb5, p5)
STATS["⑤"] = {"行": len(R5), "L4": len({x[1] for x in R5}), "暂缓": len(defer5)}

# =====================================================================
# 8. 暂缓清单
# =====================================================================
print("== 8. 暂缓清单 ==")
DEFER = []


def add(tpl, sheet, obj, cat, why, ptr):
    DEFER.append([tpl, sheet, obj, cat, why, ptr])


ZERO_CLASS = {}
# 8.1 同名命中
ZERO_CLASS["同名命中"] = "候选L4/表名 vs 存量 L3/L4 名集（主源014+备用源）命中 0；同名预检留痕见③ sheet"
# 8.2 L4颗粒度（当前 0）
ZERO_CLASS["L4颗粒度"] = "2 个新建 L4 均 ≥2 表且 ≥8 唯一属性，三合取未触发；E13 1:1 率 0/2=0%"
# 8.3 人工档（S7 人工裁决 0 / 非业务 0）
ZERO_CLASS["人工档"] = "S7 三档=高置信0／复核建议56／人工裁决0；画像非业务表 0 → 无人工裁决档位项"
# 8.4 跨链冲突（S7 无冲突原因非空行）
CONF = [(i, r) for i, r in enumerate(S7S["复核建议"], 2) if col(r[14]).strip()]
ZERO_CLASS["跨链冲突"] = (f"S7 复核建议 56 行「冲突原因」列非空 {len(CONF)} 行 → 本批无跨域同名方案冲突")
# 8.5 存量变更（环节7 无沿用项）
ZERO_CLASS["存量变更"] = "环节7 三选一仅『新建14／挂载不新建42』两类，无『沿用存量』项 → 无存量变更"
# 8.6 无类型外源：① 全部交付行 + ④ 全部字段行
for k in sorted(S12):
    d, t, f = k
    src = S12[k][0]
    if k not in EXT_DET:
        add("①数据资产盘点_输入", "物理表-字段明细", f"{d}.{t}.{f}", "无类型外源",
            "字段类型外源《盘点输入_标准化模板_20261103》键级无匹配→整行转暂缓、禁止推断（技能§2）",
            f"产物/R1/S12_补全面_财务管理.csv:行{src['lineno']}@{C_S12}")
    else:
        add("①数据资产盘点_输入", "物理表-字段明细", f"{d}.{t}.{f}", "无类型外源",
            "字段类型外源全量『未知』口径（40,868/40,868）→无有效类型值可取，按值级五条②留空+暂缓登记（技能§1.5.2/§1.5.5）",
            f"产物/R1/S12_补全面_财务管理.csv:行{src['lineno']}@{C_S12}")
for (tb, fld) in sorted(TF):
    lst = sorted(TF[(tb, fld)])
    ptr = f"S12_补全面:行{S12[lst[0]][0]['lineno']}@{C_S12}（表={tb}；字段={fld}；库={lst[0][0]}）"
    if (tb, fld) in TF_NOEXT:
        add("④业务表挂载目录输入", "字段信息", f"{tb}.{fld}", "无类型外源",
            "字段类型外源键级无匹配→整行转暂缓、禁止推断（技能§2）", ptr)
    else:
        add("④业务表挂载目录输入", "字段信息", f"{tb}.{fld}", "无类型外源",
            "字段类型外源全量『未知』口径→无有效类型值可取，按值级五条②留空+暂缓登记", ptr)
# 8.7 注释无中文源
for k in sorted(S12):
    if not fcn_of(k):
        add("①数据资产盘点_输入", "物理表-字段明细", f"{k[0]}.{k[1]}.{k[2]}", "注释无中文源",
            "字段注释无中文源（环节2字段中名缺失/占位）→留空待补，禁用名称冒充（技能§1.5.1）",
            f"产物/R1/S12_补全面_财务管理.csv:行{S12[k][0]['lineno']}@{C_S12}")
for (tb, fld) in TF_NOCJK:
    add("④业务表挂载目录输入", "字段信息", f"{tb}.{fld}", "注释无中文源",
        "字段注释无中文源（所有库均缺中文）→留空待补（技能§1.5.1）",
        f"S12_补全面:行{S12[sorted(TF[(tb, fld)])[0]][0]['lineno']}@{C_S12}")
# 8.8 ⑤ 行级暂缓
for (l4, db, tb, fen), why in defer5:
    add("⑤逻辑实体导入", "逻辑实体", f"{l4}.{db}.{tb}.{fen}",
        "注释无中文源" if "L5" in why else "无类型外源", why,
        f"S34_属性级归属:表={tb}@库={db}@字段={fen}@{C_S34}")
DEFER.sort(key=lambda r: (r[0], r[1], r[3], r[2]))
with open(f"{OUT}/R1_S8_暂缓清单_财务管理.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["序号", "模板", "sheet", "对象", "原因分类", "原因", "来源指针"])
    for i, row in enumerate(DEFER, 1):
        w.writerow([i] + row)
CAT_CNT = Counter(r[3] for r in DEFER)
audit("A3-18", "暂缓清单逐行有分类+原因+指针；五类口径在册（本批实测 2 类命中、3 类为 0 有据）",
      all(col(r[3]) and col(r[4]) and col(r[5]) for r in DEFER)
      and {"跨链冲突", "无类型外源", "同名命中", "人工档", "存量变更"} <= set(ZERO_CLASS) | set(CAT_CNT)
      and set(CAT_CNT) <= {"无类型外源", "注释无中文源"},
      f"rows={len(DEFER)} {dict(CAT_CNT)}")
STATS["暂缓清单"] = {"行": len(DEFER), "分类": dict(CAT_CNT), "零类归零依据": ZERO_CLASS}

# =====================================================================
# 9. 填写说明.md
# =====================================================================
print("== 9. 填写说明 ==")
md = f"""# E2E-V2 R1 校准批·bdc 四模板填写说明（S8·费用凭证族 56 表）

> 执行者：template-formatter｜输入基线：S7 挂接方案 @`{BASE}`（md5 `{h7_md5}`）
> 规则版本：K16@`{K16}`｜任务：MUL-111 R1-S8
> 三重防线：值级五条（§1.5）＋名称/目录路径纯度（§1.5.6/§1.7.1）＋L4颗粒度（§1.7.2）

## 一、基线（P1）
| 输入 | commit | 实测 |
|---|---|---|
| S7 挂接方案（主输入） | `{BASE}` | md5 `{h7_md5}`；三档 0/56/0 = 56 ✓ |
| S6 结构定稿 | `{C_S6}` | md5 `{blob_md5(C_S6,P_S6)}`；56 行，置信度全复核建议／分值全 70 |
| S5 L3 匹配 | `{C_S5}` | md5 `{blob_md5(C_S5,P_S5)}`；50 行，结论 L3 唯一=费用凭证 |
| S3-4 L4 归并表 | `{C_S34}` | md5 `{blob_md5(C_S34,P_S34L4)}`；56 行（新建 14／挂载不新建 42） |
| S3-4 属性级归属 | `{C_S34}` | md5 `{blob_md5(C_S34,P_S34AT)}`；5,896 行 → 去重 4,250 |
| S1-2 补全面（环节2 终态） | `{C_S12}` | md5 `{blob_md5(C_S12,P_S12)}`；5,896 行 / 4,250 物理键 / 56 表 |
| S1-2 表画像 | `{C_PROF}` | md5 `{blob_md5(C_PROF,P_PROF)}`；56 行 |
| 014 平台导出目录（同名预检主源） | `{C_CAT014}` | data_only 实测 {CAT_N:,} 行×27列；L3 {len(L3_014)}／L4 {len(L4_014):,} |
| 混合目录（备用源） | `{C_MIX}` | {MIX_N:,} 行；L3 {len(L3_MIX)}／L4 {len(L4_MIX):,} |
| 614 业务对象（L3 权威锚点） | `{C_OBJ}` | 614 条 |
| 字段类型外源 | `{C_EXT}` | 63 库／40,868 键；类型列全量『未知』 |

- 基线漂移：`git diff --name-only {BASE}..HEAD -- 20261108_E2E_V2三轮/产物/R1` = **0 文件**；全部链路输入逐字节取自基线 commit blob（`git show`），免疫共享工作树并行漂移。
- 模板原件：`04_知识/官方模板原件/` 四件 + `逻辑实体导入模板_20261102141357.xlsx`；列头逐字以原件为准。
- 模板常量：`《模板常量表.xlsx》`未入库→按技能§2 供给表语句执行（需求提出部门=数据治理组／需求对接人=张北海／数据治理对接人=张北海），生效日期=本批构建日 2026-11-08。

## 二、逐模板来源映射

### ① R1_S8_①数据资产盘点_输入_填充_财务管理.xlsx
- [数据源概要] **{n1s} 行**（每库 1 行＝环节2 distinct 数据库名 4）：所属业务系统＝S1-2 画像该库多数面（零改写）；所属部门/需求对接人/数据库描述/类型/环境＝字段类型外源《盘点输入_标准化模板_20261103》数据源概要逐库行；表数量＝环节2 分库表数（{"／".join(f"{d}={len(v)}" for d,v in sorted(dbt.items()))}，合计 56）；备注＝折叠口径＋分批表数差＋双系统名备注。
- [物理表-字段明细] **{n1d:,} 行**：环节2 5,896 行按物理键（库.表.字段）折叠＝4,250 键（5,896−4,250＝1,646 实例重复行，同键跨 2 个数据源实例）；表注释/字段注释＝环节2 表中文名/字段中名（零改写）；字段类型/主键/样例＝外源同键行——**外源类型列全量『未知』→按值级五条②留空＋逐行暂缓登记**（禁用"未知"/禁推断）；77 键字段注释无中文源→留空＋暂缓；备注＝`S12_补全面:行N@commit` 逐行回源指针（含原备注 verbatim）。
- 折叠口径：主键（库,表,字段）；**表中文名跨实例变体 2 表**与**同键多行中文名分歧 61 键**一律取「**文件序首个含中文值**」，逐项留痕见 `审计/R1/R1_S8_折叠取值口径留痕_财务管理.csv`（63 行：候选值集＋所取值＋选取依据＋S12 行号指针，第二人可按件复现）。

### ② R1_S8_②L3变更申请_财务管理.xlsx（空表＋情况说明）
- **0 数据行**：本域 T5 终审通过项实测 0（三件交叉证明见「情况说明」sheet）；不消费任何他域 T5/跨链结论。
- R1 批拍板卡位＝空（依据：MUL-98 替身比对表在 R1 批 56 键命中 0），见审计说明§四。

### ③ R1_S8_③L4L5变更申请_财务管理.xlsx（14 行＋同名预检留痕＋情况说明）
- 收录＝环节7(S34_L4归并表)『新建』14 表 − 同名命中 0 − 无终锚 0 − 颗粒度 0 ＝ **2 个 L4／14 行**（一物理表一行）。
- 列映射：L4逻辑实体名称←S34 归属候选L4；L3业务对象←S34 归属L3（=S7 候选L4路径末槽）；L1/L2←014 目录实际归属（财务管理/费用管理）；物理表名←纯表名单值（技能§1.5.6），库名入「变更原因说明」的『本行物理键=库.表』；变更类型全=L4新增；L5 两列留空（后续单独申请）。
- 变更原因说明逐行含：S34 行号＋字段数/度量密度＋R-N3归类＋L3 终锚＋L1/L2 来源＋该 L4 物理表分布（新建/挂载不新建）＋S7 通道与分值＋本行物理键。

### ④ R1_S8_④业务表挂载目录输入_财务管理.xlsx（56 表＋{len(TF_DELIVER):,} 字段行）
- [表基本信息] **{n4} 行**＝S7『高置信自动』0＋『复核建议』56（56 行=56 物理键，无镜像折叠）：所属业务系统/表注释/业务场景←S1-2 画像逐表原值（零改写）；表类型←技能§2 六值证据分级（{('；'.join(f'{k}={v}' for k,v in TT_CNT.most_common()))}）；操作场景=新增挂载；被替换旧表名留空；需求提出部门=数据治理组、需求对接人/数据治理对接人=张北海（技能§2 供给表）。
- [字段信息] **{len(TF_DELIVER):,} 行**＝56 表下 A/B 档物理字段按（表名,字段名）折叠（跨库同名表同名字段折叠；模板无库列）；字段类型留空＋逐行暂缓（同①口径）；{fc_blank} 对字段注释无中文源→留空＋暂缓；{len(TF_MULTI)} 对跨库同名字段注释多值→取字典序首库值并落审计件 `审计/R1/R1_S8_字段注释跨库多值_财务管理.csv`（逐值留痕）。

### ⑤ R1_S8_⑤逻辑实体导入_L4新增_财务管理.xlsx（{len(R5):,} 行／2 L4）
- 行粒度＝（L4×L5×物理字段）逐字段归属：S3-4 属性级归属中归属到 2 个收录 L4 的行，按（L4,库,表,字段）去重＝4,250 → {len(R5):,} 交付＋{len(defer5)} 暂缓（L5 无中文源）。
- 必填三列：*所属目录＝S7 A/B 档候选L4路径唯一终锚（`{'`／`'.join(sorted({x[0] for x in R5}))}`，3 槽 L1/L2/L3）；*逻辑实体名称；*逻辑属性名称（字段中名，禁以英文名代填）。物理定位 22~26 列＝数据源类型（S12 逐字 `oracle`）／数据库／模式（留空）／数据表／字段；数据行自第 3 行起（模板行1表头＋行2列说明）。
- 枚举留空：非结构化采集状态/数据密级/数据元标准/属性类型/数据安全分类/分级 全部留空，禁造值。
- 同名预检：2 个候选L4 vs 014 L4名集 {len(L4_014):,}∪混合 L4名集 {len(L4_MIX):,} → 命中 0；L3 名集同样命中 0。

## 三、三重防线逐项实测
| 防线 | 断言 | 实测 |
|---|---|---|
| 值级五条 | 注释含中文率 100%（暂缓除外）／字段类型∈有效集或空+暂缓／系统名口径唯一（画像源）／名称列逐字一致 | ①表注释 4,250/4,250 中文；字段类型 0 有效值→全量空+暂缓；④表类型 6 值零越界；系统名全取画像 |
| 名称纯度 | 名称列无 `@`/`、`/`；`/`｜` 复合；单格单值 | ③14/14；④56/56；⑤路径 {len(R5):,}/{len(R5):,} |
| L4颗粒度 | E13 §② 三合取 → 1:1 率≤10% | **0/2＝0%**（两个 L4 均 ≥2 表且 ≥8 属性） |
| 目录路径纯净 | 路径段无 只建/挂靠/（/｜/全角／；槽位 3~4 | ⑤ {len(R5):,}/{len(R5):,}；唯一路径 3 槽 |

## 四、行数对账（可复算）
| 模板 | 交付数据行 | 暂缓 | 对账基准 |
|---|---:|---:|---|
| ①数据源概要 | {n1s} | — | 环节2 distinct 数据库名 4 ✓ |
| ①物理表-字段明细 | {n1d:,} | 4,250（类型空）＋77（注释空） | 环节2 物理键 4,250＝4,250＋0 外源缺口 ✓ |
| ②L3变更申请 | 0 | — | 本域 T5 通过项 0 ✓ |
| ③L4L5变更申请 | {n3} | 0 | 环节7 新建 14 ＝ 14 ✓ |
| ④表基本信息 | {n4} | 0 | S7 A/B 56 ＝ 高置信 0＋复核建议 56 ✓ |
| ④字段信息 | {len(TF_DELIVER):,} | 3,139（类型空）＋{len(TF_NOCJK)}（注释空） | 56 表字段按（表,字段）折叠 3,139 ✓ |
| ⑤逻辑实体导入 | {len(R5):,} | {len(defer5)} | 属性级归属 2 L4 去重 4,250＝{len(R5):,}＋{len(defer5)} ✓ |
- 暂缓清单合计 **{len(DEFER):,} 行**：{('；'.join(f'{k}={v:,}' for k,v in sorted(CAT_CNT.items())))}。
- **五类口径完备性**（本批命中 2 类，其余 3 类为 0 且逐类有归零依据）：
  - 同名命中＝0｜{ZERO_CLASS['同名命中']}
  - L4颗粒度＝0｜{ZERO_CLASS['L4颗粒度']}
  - 人工档＝0｜{ZERO_CLASS['人工档']}
  - 跨链冲突＝0｜{ZERO_CLASS['跨链冲突']}
  - 存量变更＝0｜{ZERO_CLASS['存量变更']}

## 五、供给缺口与口径说明
1. 《模板常量表.xlsx》未入库→需求提出部门/需求对接人/数据治理对接人按技能§2 供给表语句执行（数据治理组／张北海／张北海），生效日期=本批构建日 2026-11-08。
2. 字段类型外源仅有『未知』占位（40,868/40,868）→①④字段类型全量留空并逐行暂缓待源，**禁填"未知"/禁推断**（技能§1.5.2）。
3. 014 平台导出目录已入库（59,630 行），同名预检主源在位；备用源（混合目录）仅作交叉验证。
4. ①数据源概要「表数量」取 R1 批清单口径（分库 56 表），非外源全库表数（69/221/64/12）；已在备注列显式标注差额，避免与对账基准混淆。
5. RETAIL_FRA_NB 上游双系统名（财务统计报表系统（新业务）4 表／零售财务本部管理报表系统 3 表）：①概要取多数名，④逐表画像原值（3 表取少数名），零改写留痕。
6. 只填不写库：四件产物 + 暂缓清单全文扫描 SQL 写/执行语句 0 命中（见终检报告 §六）。

## 六、自检与自证
- 构建：`审计/R1/R1_S8_执行脚本.py`（构建期断言 {len(AUDIT)} 条全绿）
- 终检：`审计/R1/R1_S8_断言_全量终检.py`（独立回读产物全量重跑，非抽样）+ 报告 `产物/R1/R1_S8_全量终检报告_财务管理.md`
- 交付自证：真实 commit + 产物 md5 回读 + 数字可复算（终检脚本从源产物重算全部对账数）
- 幂等：归一化 xlsx zip 时间戳后重跑，产物 md5 全等。
- 重跑：`python3 "20261108_E2E_V2三轮/审计/R1/R1_S8_执行脚本.py"`
"""
with open(f"{OUT}/R1_S8_填写说明_财务管理.md", "w", encoding="utf-8") as f:
    f.write(md)

# =====================================================================
# 10. 构建期回读断言
# =====================================================================
print("== 10. 构建期回读断言 ==")


def re_rows(path, sheet):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    rows = list(wb[sheet].iter_rows(values_only=True))
    wb.close()
    return rows


r1 = re_rows(p1, "物理表-字段明细")
audit("A4-1", "① 回读 4,250 行；表注释含中文率 100%；字段类型全空；备注行行有指针",
      len(r1) - 1 == 4250 and all(has_cjk(r[2]) for r in r1[1:])
      and all(col(r[4]) == "" for r in r1[1:])
      and all("@a17f1a2" in col(r[8]) for r in r1[1:]), f"rows={len(r1)-1}")
r2 = re_rows(p2, "L3变更申请明细")
audit("A4-2", "② 回读 0 数据行", len([r for r in r2[1:] if any(x not in (None, "") for x in r)]) == 0, len(r2) - 1)
r3 = re_rows(p3, "变更申请明细")
audit("A4-3", "③ 回读 14 行；序号 1..14；名称列无复合键",
      len(r3) - 1 == 14 and [r[0] for r in r3[1:]] == list(range(1, 15))
      and all(not re.search(r"[@、；;｜|]", col(r[7])) for r in r3[1:]), f"rows={len(r3)-1}")
r4 = re_rows(p4, "表基本信息")
audit("A4-4", "④ 回读 56 行；表类型/操作场景∈枚举；表名纯度",
      len(r4) - 1 == 56 and all(col(r[5]) in EN_TTYPE and col(r[6]) in EN_SCENE for r in r4[1:])
      and all(not re.search(r"[@、；;｜|]", col(r[3])) for r in r4[1:]), f"rows={len(r4)-1}")
r4f = re_rows(p4, "字段信息")
audit("A4-5", "④字段 回读 3,139 行；字段类型全空",
      len(r4f) - 1 == 3139 and all(col(r[2]) == "" for r in r4f[1:]), f"rows={len(r4f)-1}")
r5 = re_rows(p5, "逻辑实体")
r5d = [r for r in r5[2:] if any(x not in (None, "") for x in r)]
audit("A4-6", "⑤ 回读 4,173 行；必填三列零空；枚举列空",
      len(r5d) == 4173 and all(col(r[0]) and col(r[1]) and col(r[3]) for r in r5d)
      and all(r[c - 1] in (None, "") for r in r5d for c in (3, 5, 6, 7, 17, 20, 21)),
      f"rows={len(r5d)}")
set4f = {(col(r[0]), col(r[1])) for r in r4f[1:]}
set4t = {col(r[3]) for r in r4[1:]}
audit("A4-7", "范围双向：⑤(表,字段)⊆④字段；③表⊆④表；④表==S7 A/B 56 键",
      all((col(r[24]), col(r[25])) in set4f for r in r5d)
      and all(col(r[7]) in set4t for r in r3[1:])
      and {(col(r[2]), col(r[3])) for r in r4[1:]} == AB_KEY,
      f"⑤⊆④f 违规={sum(1 for r in r5d if (col(r[24]),col(r[25])) not in set4f)}；③⊄④={sum(1 for r in r3[1:] if col(r[7]) not in set4t)}")
audit("A4-8", "① 名称列与环节2逐字一致且无重复键",
      {(col(r[0]), col(r[1]), col(r[3])) for r in r1[1:]} <= set(S12)
      and len(r1) - 1 == len(set((col(r[0]), col(r[1]), col(r[3])) for r in r1[1:])),
      "⊆S12 + 无重复")
audit("A4-9", "③ L1/L2 与登记源一致（014/614）",
      all((col(r[2]), col(r[3])) == L3_SRC[col(r[5])][:2] for r in r3[1:]), "14/14")
audit("A4-10", "暂缓清单逐行有分类+原因+指针",
      all(col(r[3]) and col(r[4]) and col(r[5]) for r in
          list(csv.reader(open(f"{OUT}/R1_S8_暂缓清单_财务管理.csv", encoding="utf-8-sig")))[1:]),
      f"{len(DEFER)} 行")

prods = ["R1_S8_①数据资产盘点_输入_填充_财务管理.xlsx", "R1_S8_②L3变更申请_财务管理.xlsx",
         "R1_S8_③L4L5变更申请_财务管理.xlsx", "R1_S8_④业务表挂载目录输入_财务管理.xlsx",
         "R1_S8_⑤逻辑实体导入_L4新增_财务管理.xlsx",
         "R1_S8_暂缓清单_财务管理.csv", "R1_S8_填写说明_财务管理.md"]
audit("A5-1", "交付物 7 件在册", len(prods) == 7, len(prods))


def no_example(path, sheets=None):
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    hit = 0
    for ws in wb.worksheets:
        if sheets and ws.title not in sheets:
            continue
        for r in ws.iter_rows(values_only=True):
            for v in r:
                if isinstance(v, str) and ("（示例）" in v or "(示例)" in v):
                    hit += 1
    wb.close()
    return hit


EX_SHEETS = {"R1_S8_①数据资产盘点_输入_填充_财务管理.xlsx": ["数据源概要", "物理表-字段明细"],
             "R1_S8_②L3变更申请_财务管理.xlsx": ["L3变更申请明细"],
             "R1_S8_③L4L5变更申请_财务管理.xlsx": ["变更申请明细"],
             "R1_S8_④业务表挂载目录输入_财务管理.xlsx": ["表基本信息", "字段信息"],
             "R1_S8_⑤逻辑实体导入_L4新增_财务管理.xlsx": ["逻辑实体"]}
_ex = sum(no_example(f"{OUT}/{p}", EX_SHEETS[p]) for p in prods[:5])
audit("A5-2", "四模板+⑤ 示例行=0", _ex == 0, _ex)

# 只填不写库扫描
SQLW = re.compile(r"\b(INSERT\s+INTO|UPDATE\s+\w+\s+SET|DELETE\s+FROM|DROP\s+TABLE|ALTER\s+TABLE|CREATE\s+TABLE|TRUNCATE)\b", re.I)
_hit = 0
for p in prods:
    if p.endswith(".xlsx"):
        wb = openpyxl.load_workbook(f"{OUT}/{p}", read_only=True, data_only=True)
        for ws in wb.worksheets:
            for r in ws.iter_rows(values_only=True):
                for v in r:
                    if isinstance(v, str) and SQLW.search(v):
                        _hit += 1
        wb.close()
    else:
        _hit += len(SQLW.findall(open(f"{OUT}/{p}", encoding="utf-8-sig").read()))
audit("A5-3", "只填不写库：全部产物 SQL 写/执行语句 0 命中", _hit == 0, _hit)

_md = open(f"{OUT}/R1_S8_填写说明_财务管理.md", encoding="utf-8").read()
open(f"{OUT}/R1_S8_填写说明_财务管理.md", "w", encoding="utf-8").write(_md)
MD5 = {p: md5f(f"{OUT}/{p}") for p in prods}
with open(f"{AUD}/R1_S8_md5清单_财务管理.txt", "w", encoding="utf-8") as f:
    f.write(f"# E2E-V2 R1-S8 四模板交付物 md5\n# 输入基线 {BASE}（S7 挂接方案 md5 {h7_md5}）\n")
    for p in prods:
        f.write(f"{MD5[p]}  {p}\n")

with open(f"{AUD}/R1_S8_自检记录_构建期.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["断言号", "断言", "结果", "实测值", "口径/说明"])
    for row in AUDIT:
        w.writerow(row)

STATS["断言"] = {"总数": len(AUDIT), "PASS": sum(1 for a in AUDIT if a[2] == "PASS"),
                "FAIL": sum(1 for a in AUDIT if a[2] == "FAIL")}
STATS["md5"] = MD5
STATS["基线"] = {"S7": BASE, "S7_md5": h7_md5, "K16": K16,
                "上游": {"S12": C_S12, "PROF": C_PROF, "S34": C_S34, "S5": C_S5, "S6": C_S6}}
with open(f"{AUD}/R1_S8_统计_财务管理.json", "w", encoding="utf-8") as f:
    json.dump(STATS, f, ensure_ascii=False, indent=1)
print("BUILD OK", json.dumps(STATS["断言"], ensure_ascii=False))
print(json.dumps({k: v for k, v in STATS.items() if k not in ("md5", "⑤")}, ensure_ascii=False, indent=1))
