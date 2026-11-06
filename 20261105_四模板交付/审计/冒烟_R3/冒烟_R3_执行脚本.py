# -*- coding: utf-8 -*-
"""MUL-76 冒烟R3·四模板链路重跑（MUL-46 链路复现，零售 Import_Trade_List 1表小样本）执行脚本
【R3 适配·仅两处，产物逻辑零改动】拷贝自 审计/冒烟/冒烟_执行脚本.py@7768cf9：
  1) OUT 改道 → 审计/冒烟_R3/重跑输出/（禁覆写 MUL-46 存档 产物/冒烟/，MUL-76 任务书②约束）；
  2) BASELINE 常量保留 ad1baba 不改值：该值已嵌入①备注/③同名预检留痕/填写说明.md 文本，
     零漂移复现要求六产物与存档@7768cf9 字节一致，改值即人为制造漂移；
     R3 输入基线（四模板@56f8244·零售上游@c65a17e·04_知识@1d6ea75）由断言脚本§4-7逐件校验。
产物：20261105_四模板交付/审计/冒烟_R3/重跑输出/ 四模板xlsx + 暂缓清单.csv + 填写说明.md
原基线：commit ad1baba4e1719f83070c1b7f199b0756ea3722c8（MUL-46 任务描述指定=当时HEAD）
纪律：只填模板不写平台；每个值可溯源；无源转暂缓禁止推断；幂等（重跑零变更→xlsx归一化）。
适配留痕：审计/冒烟_R3/重跑说明.md（含与存档脚本的 diff -u 全文）。
"""
import csv, io, os, re, shutil, subprocess, zipfile, hashlib
from datetime import datetime
import openpyxl

REPO = "/home/knodo/catalog-workspace"
SRC_HJ2 = f"{REPO}/20261104_零售表挂接测试/产物/环节2_注释补全_零售.csv"
SRC_HJ7 = f"{REPO}/20261104_零售表挂接测试/产物/环节7_L4归并报告_零售.xlsx"
SRC_HJ8 = f"{REPO}/20261104_零售表挂接测试/产物/环节8_挂接方案_零售.xlsx"
SRC_T5  = f"{REPO}/20261104_零售表挂接测试/产物/环节5_T5终审清单_零售.csv"
SRC_L1L2 = f"{REPO}/04_知识/需要挂载表_元数据补全_20261103.xlsx"
SRC_MIX  = f"{REPO}/04_知识/业务数据目录_混合20261103.xlsx"
OUT = os.environ.get("SMOKE_R3_OUT", f"{REPO}/20261105_四模板交付/审计/冒烟_R3/重跑输出")  # R3 改道，见文件头
BASELINE = "ad1baba4e1719f83070c1b7f199b0756ea3722c8"  # 保留 MUL-46 历史值（嵌入产物文本，改值=漂移）；R3 输入基线另检
TABLE = "Import_Trade_List"
FIXED_TS = datetime(2026, 11, 5, 0, 0, 0)

# ---------- 引用工具 ----------
def git(*args):
    return subprocess.run(["git", "-C", REPO] + list(args), capture_output=True, text=True, check=True).stdout.strip()

def csv_records_with_lineno(path):
    """quote感知逐记录扫描，返回 [(起始文件行号, 记录文本)]；CSV引用=文件行号（行1=表头，同环节8口径）。"""
    recs = []
    with open(path, encoding="utf-8-sig") as f:
        lines = f.readlines()
    in_q, buf, start = False, [], None
    for i, ln in enumerate(lines, 1):
        if start is None:
            start = i
        buf.append(ln)
        if ln.count('"') % 2 == 1:
            in_q = not in_q
        if not in_q:
            recs.append((start, "".join(buf)))
            buf, start = [], None
    return recs

def parse_hj2_itl():
    """环节2该表行：[(文件行号, 表名, 表中文名, 字段英文名, 字段中名, 类型, 数据源名称, 数据库名)]"""
    out = []
    for lineno, text in csv_records_with_lineno(SRC_HJ2):
        row = next(csv.reader(io.StringIO(text)))
        if row and row[0] == TABLE:
            out.append((lineno, row[0], row[1], row[2], row[4], row[5], row[6], row[7]))
    return out

def cell(v):
    return v if v is not None else ""

# ---------- xlsx 归一化（幂等：重跑字节一致） ----------
def normalize_xlsx(path):
    tmp = path + ".tmp"
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "docProps/core.xml":
                data = re.sub(rb"(<dcterms:(created|modified)[^>]*>)[^<]*(</dcterms:\2>)",
                              rb"\g<1>2026-11-05T00:00:00Z\g<3>", data)
            zi = zipfile.ZipInfo(item.filename, date_time=(1980, 1, 1, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = item.external_attr
            zout.writestr(zi, data)
    shutil.move(tmp, path)

def new_wb():
    wb = openpyxl.Workbook()
    wb.properties.created = FIXED_TS
    wb.properties.modified = FIXED_TS
    wb.properties.creator = "template-formatter MUL-46"
    wb.properties.lastModifiedBy = "template-formatter MUL-46"
    return wb

def save(wb, name):
    p = f"{OUT}/{name}"
    wb.save(p)
    normalize_xlsx(p)
    return name

# ---------- 取数 ----------
itl = parse_hj2_itl()                       # 26 行（13字段×2镜像源实例）
sources = sorted(set(r[6] for r in itl))    # 2 个数据源名称
uniq_fields = sorted(set(r[3] for r in itl))
assert len(itl) == 26 and len(uniq_fields) == 13 and len(sources) == 2, "环节2该表口径与环节7/8对账不符"
per_src = {s: sorted(r[3] for r in itl if r[6] == s) for s in sources}
assert all(v == uniq_fields for v in per_src.values()), "镜像字段集不一致"

# 部门线索（键=数据库名 Honghu）
wb = openpyxl.load_workbook(SRC_L1L2, read_only=True)
dept_vals = set()
for row in wb["数据库L1L2建议"].iter_rows(values_only=True):
    if row and row[0] == "Honghu" and row[2]:
        dept_vals.add(row[2])
wb.close()
assert dept_vals == {"电商系统部"}, f"Honghu部门线索异常: {dept_vals}"
DEPT = "电商系统部"

# 环节3-4 表画像该表行（表类型/操作场景证据）
with open(f"{REPO}/20261104_零售表挂接测试/产物/环节3-4_表画像_零售.csv", encoding="utf-8-sig") as f:
    prof_rows = list(csv.reader(f))
hdr_i = {h: i for i, h in enumerate(prof_rows[0])}
prof_lineno = None
for idx, r in enumerate(prof_rows[1:], 2):
    if r and r[0] == TABLE:
        PROF = r
        # CSV文件行号（该文件无引号续行，记录号=文件行号）
        raw = csv_records_with_lineno(f"{REPO}/20261104_零售表挂接测试/产物/环节3-4_表画像_零售.csv")
        prof_lineno = [ln for ln, t in raw if t.startswith(TABLE)][0]
        break
SYS_NAME = PROF[hdr_i["所属系统"]]
SCENE = PROF[hdr_i["一句话业务场景"]]
PURPOSE = PROF[hdr_i["表的作用"]]
TABLE_CN = PROF[hdr_i["表中文名称"]]
DB = PROF[hdr_i["数据库名"]]

# 环节8：该表档位（高置信自动=0行；复核建议=1行）
wb = openpyxl.load_workbook(SRC_HJ8, read_only=True)
hc = [r for r in wb["高置信自动"].iter_rows(values_only=True) if r and r[1] == TABLE]
rv = [r for r in wb["复核建议"].iter_rows(values_only=True) if r and r[1] == TABLE]
wb.close()
assert len(hc) == 0 and len(rv) == 1, "环节8该表档位与预期不符"
rv_row = rv[0]
RV_L4, RV_PATH, RV_SCORE = rv_row[3], rv_row[4], rv_row[6]

# 环节7：该表相关候选决策（A1/A2=沿用存量；唯一"新建"B1属他表）
wb = openpyxl.load_workbook(SRC_HJ7, read_only=True)
dec = []
for i, row in enumerate(wb["01_三选一决策总表"].iter_rows(values_only=True), 1):
    if i >= 4 and row and row[0]:
        dec.append((i, row[0], row[6], row[2]))
wb.close()
itl_cand = [d for d in dec if "Import_Trade_List" in str(d[3])]
# 决策列整值判定：『新建』vs『沿用存量（…不新建）』——子串"新建"会误中"不新建"，须按决策值开头匹配
new_ch_itl = [d for d in itl_cand if str(d[2]).strip().startswith("新建")]
assert len(itl_cand) == 2 and len(new_ch_itl) == 0, "环节7该表候选/新建通道口径不符"

# T5 终审清单（存在性证明，供②情况说明；本任务不消费）
with open(SRC_T5, encoding="utf-8-sig") as f:
    t5_rows = [r for r in list(csv.reader(f))[1:] if r]
T5_N = len(t5_rows)

# 备用源（同名预检）规模与探针
wb = openpyxl.load_workbook(SRC_MIX, read_only=True)
ws = wb["业务数据目录"]
mix_n, l3_names, l4_names = 0, set(), set()
for row in ws.iter_rows(min_row=2, values_only=True):
    if row and row[3]:
        mix_n += 1
        if row[3]: l3_names.add(str(row[3]).strip())
        if row[4]: l4_names.add(str(row[4]).strip())
wb.close()
assert mix_n == 47375, f"备用源行数 {mix_n} ≠ 47375"
probe_hit = sum(1 for n in l4_names if n == "主订单信息")
probe_miss = sum(1 for n in l4_names if n == "冒烟探针不存在实体XYZ")
assert probe_hit > 0 and probe_miss == 0, "预检机制探针异常"
MIX_TS = git("log", "-1", "--format=%ci", "--", "04_知识/业务数据目录_混合20261103.xlsx")

# ---------- ① 数据资产盘点_输入_填充 ----------
wb = new_wb()
ws = wb.active
ws.title = "数据源概要"
ws.append(["数据源名称", "类型", "连接信息", "负责人", "部门", "库数", "表数", "字段数", "备注"])
def decode_conn(src_name):
    seg = src_name.split("_")  # dct/电商系统部/10/242/1/3/p1433/honghu
    ip = ".".join(seg[2:6])
    port = seg[6].lstrip("p")
    return f"{ip}:{port}"
for k, s in enumerate(sources, 1):
    ws.append([s, "sqlserver", decode_conn(s), "", DEPT, 1, 1, 13,
        f"冒烟样本口径：仅计{TABLE}（MUL-46样本=1表）；镜像实例{'①②'[k-1] if k<=2 else k}，双实例字段集一致（环节8!说明_对账与降级:行21）；"
        f"部门←{SRC_L1L2.replace(REPO+'/','')}!数据库L1L2建议（键数据库名Honghu→部门线索，行检索commit {BASELINE[:7]}）；"
        f"连接信息=数据源名称第3-6段点接+第7段剥p前缀解码（可复算规则）；字段数13=该实例字段行数；负责人无源留空（缺口G-3）"])
ws2 = wb.create_sheet("物理表-字段明细")
ws2.append(["数据库名", "表名", "表注释", "字段名", "字段类型*", "字段注释", "是否主键外键", "样例数据", "备注"])
# 0 数据行：26 行字段类型外源无匹配→整行转暂缓（技能§2），见暂缓清单
save(wb, "①数据资产盘点_输入_填充.xlsx")

# ---------- ② L3变更申请（空表+情况说明） ----------
wb = new_wb()
ws = wb.active
ws.title = "L3变更申请"
ws.append(["变更类型*", "L1数据域*", "L2数据主题*", "L3业务对象名称*", "L3业务对象定义",
           "变更后名称", "下架原因分类", "下架原因说明", "申请理由*"])
ws2 = wb.create_sheet("情况说明")
for line in [
    ("②空表交付·情况说明（冒烟纪律测试）", ""),
    ("收录口径", "技能§1②：收录集=本域T5已终审通过项（以本域环节5 T5终审清单数据行为准）；本挂载域实测=0行→交付空表+情况说明，禁止跨链引入他域T5结论"),
    ("零售链T5现状", f"20261104_零售表挂接测试/产物/环节5_T5终审清单_零售.csv 实有 {T5_N} 行（商家处罚与信用评级信息，人工终审有条件通过2026-11-04，源表=tbl_business_evaluation@yitian_b2c_db）"),
    ("本任务声明", "MUL-46为四模板挂载链冒烟任务，声明不消费跨链结论——该T5属零售L3创建链产物，非本链本域T5终态；跨链结论引用须回源本域产物终态核对（红线三），故不引入"),
    ("交付", f"L3变更申请数据行=0（空表）；全量任务按其本域T5口径另行收录"),
    ("另注", "该T5源表（tbl_business_evaluation）亦非本冒烟样本表（样本=Import_Trade_List）"),
]:
    ws2.append(list(line))
save(wb, "②L3变更申请.xlsx")

# ---------- ③ L4L5变更申请（空表+预检留痕+情况说明） ----------
wb = new_wb()
ws = wb.active
ws.title = "L4L5变更申请"
ws.append(["序号*", "变更类型*", "L1数据域*", "L2数据主题*", "L3业务对象", "L4逻辑实体名称",
           "被合并L4名称", "物理表名", "L5逻辑属性名称", "L5英文名段名", "替代L4名称", "变更原因说明*"])
ws2 = wb.create_sheet("同名预检留痕")
for line in [
    ("同名冲突预检执行留痕（冒烟·技能§3）", ""),
    ("主源", "014平台导出目录快照（59,630行×27列）——全仓find未命中、未拷入任务夹输入/（供给缺口G-1，见填写说明）；全量运行前须补齐并注抓取时间戳"),
    ("本冒烟比对源", f"04_知识/业务数据目录_混合20261103.xlsx!业务数据目录（实测{mix_n}数据行，技能§3指定备用源；入库commit {BASELINE[:7]}，文件最后变更 {MIX_TS}）"),
    ("待检新填名称数", "0——③收录集=环节7『新建』通道且本表相关：该表候选A1/A2均决策『沿用存量』，唯一『新建』通道项B1源表=tbl_business_evaluation非本样本表"),
    ("同名命中处置", "无需处置（待检0/命中0；暂缓清单『同名命中』类=0行）"),
    ("机制自证·正向探针", f"以已知存量L4名『主订单信息』查备用源L4列→命中{probe_hit}行（>0=比对机制有效；探针结果不进入任何数据行）"),
    ("机制自证·反向探针", "以虚构名『冒烟探针不存在实体XYZ』查备用源→命中0行（无误报）"),
    ("复算方式", "20261105_四模板交付/审计/冒烟/冒烟_自检断言脚本.py（同口径重算并断言）"),
]:
    ws2.append(list(line))
ws3 = wb.create_sheet("情况说明")
for line in [
    ("③空表交付·情况说明", ""),
    ("该表相关候选（环节7!01_三选一决策总表）",
     f"A1 平台交易信息（11字段/1表，行4）=沿用存量（归并至主订单信息，不新建）；A2 收货人联系属性组（2字段/1表，行5）=沿用存量（纯吸收）"),
    ("技能口径", "§1③：收录集=环节7『新建』通道且通过同名预检；存量沿用/合并不填本模板（走Owner审批流台账）→A1/A2转暂缓清单『存量变更』类留痕"),
    ("唯一『新建』项归属", "B1 商家处罚记录信息（行6）源表=tbl_business_evaluation@yitian_b2c_db，非本冒烟样本表（样本=Import_Trade_List），不纳入"),
    ("交付", "L4L5变更申请数据行=0（=该表相关新建通道行数0 − 暂缓0）"),
]:
    ws3.append(list(line))
save(wb, "③L4L5变更申请.xlsx")

# ---------- ④ 业务表挂载目录输入 ----------
wb = new_wb()
ws = wb.active
ws.title = "表基本信息"
ws.append(["序号", "所属业务系统", "数据库名", "表名", "表注释", "表类型*", "操作场景",
           "被替换旧表名", "需求提出部门", "需求对接人", "数据治理对接人", "备注"])
ws.append([1, SYS_NAME, DB, TABLE, TABLE_CN, "事务数据表", SCENE, "",
           "数据治理组", "张北海", "张北海",
           f"表类型证据=技能§2分级『单据/流水→事务数据表』：环节3-4_表画像_零售.csv:行{prof_lineno}（{PURPOSE[:30]}…交易流水记录）；"
           f"挂接定位=环节8!复核建议:行2（L3通道{RV_SCORE}分→L4「{RV_L4}」，路径{RV_PATH}）；"
           "常量供给=MUL-46任务描述（模板常量表.xlsx未入库，缺口G-2）；被替换旧表名=新登记无替换留空"])
ws2 = wb.create_sheet("字段信息")
ws2.append(["表名", "字段名", "字段类型", "字段注释", "是否主键", "样例数据"])
# 0 数据行：字段类型外源无匹配→整行转暂缓（同①口径）；列头为构造列头（模板原件未入库，缺口G-4）
save(wb, "④业务表挂载目录输入.xlsx")

# ---------- 暂缓清单 ----------
defer = []
for lineno, t, tcn, fen, fcn, typ, srcname, dbname in itl:
    defer.append(["①数据资产盘点_输入", "物理表-字段明细", f"{dbname}.{TABLE}.{fen}@{srcname}",
                  "无类型外源",
                  "字段类型外源《盘点输入_标准化模板_20261103.xlsx》全仓未入库（find无命中）→键级无匹配；按技能§2无匹配整行转暂缓、禁止推断",
                  f"20261104_零售表挂接测试/产物/环节2_注释补全_零售.csv:行{lineno}"])
for lineno, t, tcn, fen, fcn, typ, srcname, dbname in itl:
    defer.append(["④业务表挂载目录输入", "字段信息", f"{dbname}.{TABLE}.{fen}@{srcname}",
                  "无类型外源",
                  "同①口径：字段类型无外源可匹配（外源标准化模板未入库）→整行转暂缓；模板原件亦未入库（缺口G-4），列头按技能§1描述构造",
                  f"20261104_零售表挂接测试/产物/环节2_注释补全_零售.csv:行{lineno}"])
for name, fields, rowno in [
    ("A1 平台交易信息（暂名·归并后消解）", "11字段", 4),
    ("A2 收货人联系属性组", "2字段", 5),
]:
    defer.append(["③L4L5变更申请", "L4L5变更申请", f"{name}（{TABLE} {fields}/1表）",
                  "存量变更",
                  "环节7三选一决策=沿用存量（归并/纯吸收）→按技能§1③不填本模板，走Owner审批流台账（环节7报告07_存量影响清单）",
                  f"20261104_零售表挂接测试/产物/环节7_L4归并报告_零售.xlsx!01_三选一决策总表:行{rowno}"])
with open(f"{OUT}/暂缓清单.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["序号", "模板", "sheet", "对象", "原因分类", "原因", "来源指针"])
    for i, row in enumerate(defer, 1):
        w.writerow([i] + row)
assert len(defer) == 54

# ---------- 填写说明.md ----------
md = f"""# 冒烟·四模板填写说明（MUL-46，零售 Import_Trade_List 1表小样本）

## 基线与样本
- 输入基线：commit `{BASELINE}`（=任务执行时HEAD，任务描述指定"当前HEAD自报commit"；本链全部输入路径 `20261104_零售表挂接测试/`、`04_知识/` 在该commit下 `git diff HEAD --stat` 为空=清洁）。
- 工作树另存他任务未提交改动（`20261105_数据目录挂载任务/`3文件），非本链输入，未触碰。
- 样本：零售域 `Import_Trade_List`（1表；环节2终态26字段行=13唯一字段×2镜像源实例 `dct_电商系统部_10_242_1_3_p1433_honghu` / `dct_电商系统部_10_242_1_49_p1433_honghu`，字段集一致）。

## 逐模板来源映射（列→源，均可回源复算）
### ①数据资产盘点_输入_填充.xlsx
- [数据源概要] 2行（每数据源实例1行）：
  - 数据源名称/类型 ← 环节2_注释补全_零售.csv 该表行第6/7列（26行实测去重=2实例/sqlserver）
  - 连接信息 ← 数据源名称确定性解码：第3-6下划线段点接为IP+第7段剥`p`前缀为端口（如 `…_10_242_1_49_p1433_…`→`10.242.1.49:1433`），非编造
  - 部门 ← 04_知识/需要挂载表_元数据补全_20261103.xlsx!数据库L1L2建议（键数据库名Honghu→部门线索=电商系统部）
  - 库数1/表数1/字段数13 ← 冒烟样本口径（该实例下仅计样本表；13=该实例字段行数，环节8!说明:行21镜像口径互证）
  - 负责人 = 留空（无源，缺口G-3；非必填列不转暂缓）
- [物理表-字段明细] 0数据行：26行字段类型全部无外源匹配→整行转暂缓（技能§2"无匹配→该行转暂缓，禁止推断"）。

### ②L3变更申请.xlsx（空表）
- 0数据行+「情况说明」sheet：零售链T5实有{T5_N}行（商家处罚与信用评级信息，有条件通过2026-11-04），但本任务为四模板挂载链冒烟、声明不消费跨链结论（红线三：跨链结论须回源本域产物终态核对）→空表交付。且该T5源表=tbl_business_evaluation非本样本表。

### ③L4L5变更申请.xlsx（空表）
- 0数据行：环节7三选一决策中该表相关候选A1（11字段，行4）/A2（2字段，行5）均=「沿用存量」（归并/纯吸收）→按技能§1走Owner审批流台账不填本模板，转暂缓清单「存量变更」类；唯一「新建」通道项B1（行6）源表=tbl_business_evaluation非本样本表。
- 「同名预检留痕」sheet：主源014快照未入库（G-1）→本冒烟按技能§3用备用源04_知识混合目录（实测{mix_n}行）执行；待检名称0（③收录0行）；正/反向探针（『主订单信息』命中{probe_hit}行、虚构名命中0）自证机制有效且无误报。

### ④业务表挂载目录输入.xlsx
- [表基本信息] 1行（收录=环节8"高置信自动+复核"两档中该表：高置信0行+复核1行=1）：
  - 所属业务系统/表注释/操作场景 ← 环节3-4_表画像_零售.csv:行{prof_lineno}（鸿鹄BI平台-电商系统部/店铺未付款交易表/一句话业务场景原文）
  - 数据库名/表名 ← 同上（Honghu/Import_Trade_List）
  - 表类型*=事务数据表 ← 技能§2六值证据分级「单据/流水→事务数据表」，证据指针=表画像"表的作用"（存储从平台导入的店铺未付款交易=交易流水记录）+环节7!01:行4（交易头要素记录）
  - 需求提出部门=数据治理组 / 需求对接人=张北海 / 数据治理对接人=张北海 ← MUL-46任务描述常量供给（《模板常量表.xlsx》未入库，G-2）
  - 被替换旧表名=空（新登记无替换）
- [字段信息] 0数据行：26行同①口径转暂缓。

## 供给缺口登记（全量运行前须补齐）
- G-1 同名预检主源：014平台导出目录快照（59,630行×27列）未入库未拷入输入/→本冒烟用备用源04_知识混合目录（{mix_n}行）代执行并留痕。
- G-2 《模板常量表.xlsx》（运营供）未入库→④三常量按MUL-46任务描述供给（含生效日期=任务发布2026-11-05）。
- G-3 ①[数据源概要]负责人无源→留空待运营补。
- G-4 四模板原件未入库→列头按技能§1列规范构造（①概要9列/①明细9列/②9列/③12列/④表基本信息12列均技能逐字列名；④[字段信息]6列为"含字段名/类型/注释等"描述构造，原件到位后须复核列头）。
- （G-5）字段类型外源《盘点输入_标准化模板_20261103.xlsx》未入库→26+26行转暂缓，为本次暂缓主体。

## 行数对账（可复算）
| 模板 | 交付数据行 | 暂缓 | 对账基准 |
|---|---|---|---|
| ①数据源概要 | 2 | — | 环节2该表数据源实例数2 |
| ①物理表-字段明细 | 0 | 26 | 环节2该表26行（=0+26 ✓） |
| ②L3变更申请 | 0 | — | 本任务T5消费行数0（不消费跨链） |
| ③L4L5变更申请 | 0 | 2（存量变更类） | 该表"新建"通道0行=0−0 ✓（A1/A2走存量台账） |
| ④表基本信息 | 1 | — | 环节8高置信0+复核1=1（该表） ✓ |
| ④字段信息 | 0 | 26 | 环节2该表26行（=0+26 ✓） |
- 暂缓清单合计54行（无类型外源52+存量变更2），逐行有分类与来源指针。
- 范围外登记（不入暂缓、不静默）：环节8人工裁决档1行（tbl_business_evaluation）与本冒烟样本范围外，全量运行时按技能入暂缓"人工档"类。

## 断言与自证
- 自检断言：技能§4全项，脚本 `审计/冒烟/冒烟_自检断言脚本.py`，结果 `审计/冒烟/自检记录_四模板冒烟_MUL46.csv`（全绿方交付）。
- 交付自证：真实commit+产物md5清单 `审计/冒烟/md5清单_四模板冒烟.txt`（清单含本说明，本说明内不嵌md5避免自指）；数字可复算=断言脚本从源产物重算全部对账数。
- 幂等：执行脚本重跑两次产物md5逐一相同（xlsx已归一化时间戳），断言脚本校验。
- 重跑指引：`python3 审计/冒烟/冒烟_执行脚本.py && python3 审计/冒烟/冒烟_自检断言脚本.py`。
"""
with open(f"{OUT}/填写说明.md", "w", encoding="utf-8", newline="") as f:
    f.write(md)

print("BUILD OK:", sorted(os.listdir(OUT)))
