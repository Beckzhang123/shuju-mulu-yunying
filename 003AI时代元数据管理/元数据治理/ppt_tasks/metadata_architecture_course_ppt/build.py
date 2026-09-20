#!/usr/bin/env python3
"""Build Mode script for: 8 类系统架构信息传递路径培训 PPT
Generated: 2026-09-15
pptx-designer: 1.0.0b11
"""
from pathlib import Path
from pptx_designer import Presentation
from pptx_designer.tools.shapes import rect, oval, arrow
from pptx_designer.tools.text import text, multiline
from pptx_designer.tools.layout import page_number

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output" / "metadata_architecture_course.pptx"

# ---------- Design system ----------
C = {
    "paper": "#F5F7FA",
    "white": "#FFFFFF",
    "ink": "#1E3A5F",
    "muted": "#5F6B7A",
    "accent": "#4A90D9",
    "warn": "#F5A623",
    "success": "#5CB85C",
    "rule": "#D0D8E0",
}
FONT = "Noto Sans CJK SC"
W, H = 13.333, 7.5
ML, MR = 0.72, 0.72
MT, MB = 0.35, 0.35
TITLE_Y = 0.65
SUB_Y = 1.05
LINE_Y = 1.35
CONTENT_TOP = 1.55
CONTENT_BOTTOM = 6.95
CW = W - ML - MR

slide_idx = 0


def new_slide(prs):
    global slide_idx
    slide_idx += 1
    s = prs.slides.add_slide(prs.slide_layouts[6])
    rect(s, 0, 0, W, H, fill=C["paper"], line=None)
    return s


def header(s, section, title, subtitle=""):
    # section badge
    rect(s, ML, 0.45, 0.18, 0.18, fill=C["accent"], line=None)
    text(s, ML + 0.28, 0.42, 4.5, 0.24, section.upper(),
         font_size=9, color="accent", bold=True, font_name=FONT)
    # title
    text(s, ML, TITLE_Y, CW, 0.45, title,
         font_size=26, color="ink", bold=True, font_name=FONT)
    # subtitle
    if subtitle:
        text(s, ML, SUB_Y, CW, 0.22, subtitle,
             font_size=12, color="muted", font_name=FONT)
    # accent line
    rect(s, ML, LINE_Y, 1.6, 0.04, fill=C["accent"], line=None)


TOTAL_SLIDES = 34


def footer(s, note=""):
    page_number(s, slide_idx, TOTAL_SLIDES, style='simple', C=C)
    if note:
        text(s, ML, 6.88, 10, 0.18, note, font_size=8, color="muted", font_name=FONT)


def card(s, x, y, w, h, title, lines, accent="accent", title_size=13, body_size=11):
    rect(s, x, y, w, h, fill=C["white"], line=C["rule"])
    rect(s, x, y, w, 0.06, fill=C[accent], line=None)
    text(s, x + 0.12, y + 0.16, w - 0.24, 0.28, title,
         font_size=title_size, color="ink", bold=True, font_name=FONT)
    multiline(s, x + 0.12, y + 0.48, w - 0.24, h - 0.62, lines,
              font_size=body_size, color="muted", font_name=FONT, line_spacing=1.25)


def simple_card(s, x, y, w, h, top_text, lines, top_color="accent", body_size=11):
    rect(s, x, y, w, h, fill=C["white"], line=C["rule"])
    rect(s, x, y, w, 0.06, fill=C[top_color], line=None)
    text(s, x + 0.12, y + 0.14, w - 0.24, 0.26, top_text,
         font_size=12, color="ink", bold=True, font_name=FONT)
    multiline(s, x + 0.12, y + 0.44, w - 0.24, h - 0.58, lines,
              font_size=body_size, color="muted", font_name=FONT, line_spacing=1.2)


def journey_nodes(s, x, y, w, h, steps, palette=None):
    """Draw a horizontal chain of rounded-ish boxes + arrows.
    steps: list of (label, sub)
    """
    n = len(steps)
    gap = 0.18
    node_w = (w - gap * (n - 1)) / n
    palette = palette or ["accent"] * n
    for i, (label, sub) in enumerate(steps):
        nx = x + i * (node_w + gap)
        rect(s, nx, y, node_w, h, fill=C["white"], line=C[palette[i]])
        rect(s, nx, y, node_w, 0.06, fill=C[palette[i]], line=None)
        text(s, nx + 0.08, y + 0.14, node_w - 0.16, 0.32, label,
             font_size=11, color="ink", bold=True, font_name=FONT, align="center")
        multiline(s, nx + 0.08, y + 0.50, node_w - 0.16, h - 0.62, sub,
                  font_size=9, color="muted", font_name=FONT, line_spacing=1.15, align="center")
        if i < n - 1:
            ax = nx + node_w + 0.01
            ay = y + h / 2 - 0.02
            arrow(s, ax, ay, gap - 0.02, 0.04, fill=C["muted"], line=None)


def warning_badge(s, x, y, label):
    rect(s, x, y, 0.16, 0.16, fill=C["warn"], line=None)
    text(s, x + 0.22, y, 2.5, 0.20, label,
         font_size=10, color="warn", bold=True, font_name=FONT)


def warn_callout(s, x, y, w, title, body):
    """Prominent orange-left-border callout for risks and key warnings."""
    rect(s, x, y, w, 0.9, fill=C["white"], line=C["rule"])
    rect(s, x, y, 0.08, 0.9, fill=C["warn"], line=None)
    text(s, x + 0.18, y + 0.10, w - 0.28, 0.24, title,
         font_size=12, color="warn", bold=True, font_name=FONT)
    text(s, x + 0.18, y + 0.40, w - 0.28, 0.44, body,
         font_size=10.5, color="muted", font_name=FONT)


def two_column(s, left_title, left_lines, right_title, right_lines, y_start=CONTENT_TOP, h=4.8):
    card(s, ML, y_start, CW / 2 - 0.15, h, left_title, left_lines, accent="accent")
    card(s, ML + CW / 2 + 0.15, y_start, CW / 2 - 0.15, h, right_title, right_lines, accent="warn")


def three_column(s, items, y_start=CONTENT_TOP, h=4.6):
    gap = 0.22
    col_w = (CW - gap * 2) / 3
    for i, (ttl, lines, acc) in enumerate(items):
        card(s, ML + i * (col_w + gap), y_start, col_w, h, ttl, lines, accent=acc)


# ---------- Build deck ----------
def main():
    prs = Presentation()
    OUT.parent.mkdir(parents=True, exist_ok=True)

    # 1 封面
    s = new_slide(prs)
    rect(s, 0, 0, W, H, fill=C["ink"], line=None)
    rect(s, ML, 1.6, 0.12, 2.2, fill=C["accent"], line=None)
    text(s, ML + 0.22, 1.55, 8, 0.3, "METADATA GOVERNANCE TRAINING", font_size=10,
         color="accent", bold=True, font_name=FONT)
    text(s, ML, 2.05, 9.5, 1.0, "8 类系统架构\n信息传递路径速成", font_size=36,
         color="white", bold=True, font_name=FONT)
    text(s, ML, 3.25, 7, 0.5, "从前端页面录入，到最终落入数据库的完整旅程与元数据治理切入点",
         font_size=14, color="muted", font_name=FONT)
    text(s, ML, 6.2, 8, 0.22, "百丽数据治理团队 · 内部培训材料", font_size=11,
         color="muted", font_name=FONT)
    text(s, ML, 6.55, 8, 0.22, "2026-09-15", font_size=10, color="muted", font_name=FONT)

    # 2 培训目标
    s = new_slide(prs)
    header(s, "目标", "培训结束后，你能做到这三件事")
    three_column(s, [
        ("判断完整链路", ["说出数据从前端到", "落库的每一跳、", "协议、改名位置、", "丢数风险点"], "accent"),
        ("选择采集策略", ["判断该系统该从", "应用层（契约/SQL）", "还是数据库层", "（审计日志）采集"], "success"),
        ("使用治理工具", ["用“五次变形核对表”", "和“8 类架构速查卡”", "开展实际治理工作"], "warn"),
    ], y_start=CONTENT_TOP, h=4.2)
    footer(s)

    # 3 学习路径
    s = new_slide(prs)
    header(s, "路线", "10 小时学习路径：从 HTTP 骨架到百丽综合实战")
    stages = [
        ("模块 0\nHTTP 地基", ["1.5h", "所有现代架构的骨架"]),
        ("模块 1\n五次变形", ["0.5h", "贯穿全课程的主线"]),
        ("模块 2-9\n8 类架构", ["6.5h", "逐一拆解传递路径"]),
        ("模块 10\n综合实战", ["0.5h", "一双鞋的百丽旅程"]),
        ("附录\n速查与误区", ["1.0h", "工具化落地"]),
    ]
    journey_nodes(s, ML, CONTENT_TOP + 0.2, CW, 2.0, stages,
                  palette=["accent", "accent", "warn", "success", "accent"])
    card(s, ML, CONTENT_TOP + 2.5, CW, 1.8, "学习建议",
         ["不要一次读完全文；每节课先遮住解析，只看“本质+类比”，自己先画一遍传递路径，再对照图解找差异。",
          "差异点就是你自己的认知盲区，比通读三遍有效。"],
         accent="success")
    footer(s)

    # 4 贯穿三问
    s = new_slide(prs)
    header(s, "方法", "每学一类架构，都问自己这三个问题")
    three_column(s, [
        ("1. 靠什么传递？", ["每一跳之间用", "什么协议 / 格式？", "HTTP / RPC / MQ /", "JDBC / 文件？"], "accent"),
        ("2. 在哪会失真？", ["数据在哪些跳之间", "会改名、变形、丢数？", "映射文件 / 拦截器 /", "XSLT / MQ Schema？"], "warn"),
        ("3. 怎么采证据？", ["从元数据治理角度", "这一跳该怎么", "采集证据？", "代码 / 日志 / 契约？"], "success"),
    ], y_start=CONTENT_TOP, h=3.8)
    footer(s)

    # 5 HTTP 生命周期
    s = new_slide(prs)
    header(s, "模块 0", "一次 HTTP 请求的完整生命周期", "所有现代架构的骨架都是这封信：请求 → 处理 → 响应")
    steps = [
        ("前端", ["用户输入", "组装请求", "序列化为 JSON"]),
        ("网络", ["DNS 解析", "TLS 握手", "CDN / LB / 网关"]),
        ("网关", ["鉴权 / 限流", "参数清洗", "路由转发"]),
        ("后端", ["反序列化", "业务逻辑", "组装响应"]),
        ("前端", ["接收响应", "反序列化", "渲染页面"]),
    ]
    journey_nodes(s, ML, CONTENT_TOP, CW, 2.0, steps)
    warn_callout(s, ML, CONTENT_TOP + 2.4, CW, "常见冲突点：Content-Type",
                 "前端声明 application/json，后端按表单解析 → 字段读不到或收到 [object Object]")
    footer(s)

    # 6 五次变形总纲
    s = new_slide(prs)
    header(s, "模块 1", "数据的五次变形", "同一份数据从被看见到被存储，至少要换 5 次名字和形态")
    steps = [
        ("① 页面字段", ["HTML / 控件", "name 属性", "label 显示名"]),
        ("② 传输报文", ["HTTP Body", "JSON / XML", "form 字段"]),
        ("③ 后端对象", ["DTO / VO", "Form 对象", "Java / Python"]),
        ("④ 持久化对象", ["Entity / PO", "@Column", "Mapper XML"]),
        ("⑤ 数据库列", ["column name", "type / length", "comment"]),
    ]
    journey_nodes(s, ML, CONTENT_TOP, CW, 2.2, steps,
                  palette=["accent", "accent", "accent", "warn", "accent"])
    text(s, ML, CONTENT_TOP + 2.6, CW, 0.5,
         "记忆口诀：页 → 报 → 象 → 存 → 列",
         font_size=16, color="ink", bold=True, font_name=FONT, align="center")
    footer(s)

    # 7 吊牌价真实案例
    s = new_slide(prs)
    header(s, "案例", "“吊牌价”如何变成 6 个名字", "同一语义在不同层有不同名字，是元数据失真的最大来源")
    chain = [
        ("页面显示", ["吊牌价"]),
        ("页面字段", ["tagprice"]),
        ("JSON 字段", ["tagPrice"]),
        ("DTO 属性", ["tagPrice"]),
        ("Entity 属性", ["tagPrice"]),
        ("数据库列", ["TAG_PRICE", "注释“零售价”"]),
    ]
    journey_nodes(s, ML, CONTENT_TOP, CW, 1.8, chain,
                  palette=["accent", "warn", "warn", "warn", "warn", "warn"])
    text(s, ML, CONTENT_TOP + 2.2, CW, 0.6,
         "结果：同一语义出现 6 个名字；DB 注释还与页面显示名不一致——盘点时极易误判为不同字段。",
         font_size=12, color="muted", font_name=FONT)
    footer(s)

    # 8 变形核对表
    s = new_slide(prs)
    header(s, "工具", "五次变形核对表模板", "遇到任意系统，逐字段填这张表，不一致处就是待查点")
    # header row
    cols = ["页面显示名", "页面字段名", "报文字段名", "DTO 属性名", "Entity 属性名", "数据库列名"]
    col_w = CW / len(cols)
    row_y = CONTENT_TOP
    row_h = 0.55
    for i, c in enumerate(cols):
        rect(s, ML + i * col_w, row_y, col_w, row_h, fill=C["ink"], line=C["white"])
        text(s, ML + i * col_w + 0.05, row_y + 0.12, col_w - 0.1, 0.3, c,
             font_size=9, color="white", bold=True, font_name=FONT, align="center")
    # sample row
    sample = ["吊牌价", "tagprice", "tagPrice", "tagPrice", "tagPrice", "TAG_PRICE"]
    for i, v in enumerate(sample):
        rect(s, ML + i * col_w, row_y + row_h, col_w, row_h, fill=C["white"], line=C["rule"])
        text(s, ML + i * col_w + 0.05, row_y + row_h + 0.15, col_w - 0.1, 0.3, v,
             font_size=9, color="muted", font_name=FONT, align="center")
    # blank rows
    for r in range(2, 5):
        for i in range(len(cols)):
            rect(s, ML + i * col_w, row_y + r * row_h, col_w, row_h, fill=C["white"], line=C["rule"])
    card(s, ML, row_y + 4 * row_h + 0.2, CW, 1.6, "使用说明",
         ["任何一列出现“名字对不上且没有显式映射证据”，就是一个待查失真点。",
          "重点关注类型链路：页面 number → JS 浮点 → Java BigDecimal → DECIMAL(10,2)。"],
         accent="warn")
    footer(s)

    # 9 元数据治理的三种采集面（新增）
    s = new_slide(prs)
    header(s, "总纲", "元数据治理的三大采集面", "不同架构的“黑盒”程度不同，采集面也不同")
    three_column(s, [
        ("应用层", ["接口契约：OpenAPI / proto", "SQL 映射：Mapper XML / @Column", "消息契约：MQ Schema", "适合：前后端分离 / 微服务 / 单体"], "accent"),
        ("数据库层", ["表结构：information_schema", "审计日志：SQL 执行记录", "账号权限：谁在消费哪张表", "适合：C/S / 直连抽数 / 所有暗链路"], "success"),
        ("集成中间件层", ["ESB 路由 / XSLT 脚本", "PI/PO 映射配置", "CDC / ETL 作业配置", "适合：SOA / 套装软件 / 数仓"], "warn"),
    ], y_start=CONTENT_TOP, h=3.8)
    warn_callout(s, ML, CONTENT_TOP + 4.2, CW, "排查原则",
                 "先采“客观证据”（数据库审计日志、网关日志、中间件配置），再补“人工登记”（文件格式说明、翻译表、业务语义）。")
    footer(s)

    # 10 单体：本质与类比
    s = new_slide(prs)
    header(s, "模块 2", "单体架构：前店后厂的小作坊", "前端、业务逻辑、数据库访问全部打包在一个应用里")
    two_column(s,
               "一句话本质", ["客人（浏览器）直接到店，", "店后就是车间（Service）", "和仓库（DAO）。", "链路最短，规矩都靠", "老师傅脑子（硬编码）。"],
               "生活类比", ["老式国营商店：", "柜台（JSP）就在车间门口，", "售货员转身就把单子", "递给车间，车间完货", "直接搬自家仓库。"],
               y_start=CONTENT_TOP, h=3.6)
    card(s, ML, CONTENT_TOP + 4.0, CW, 1.5, "关键特征",
         ["Controller → Service → DAO 是进程内普通方法调用，没有网络传输。",
          "真正的传输只发生两段：浏览器 ↔ 应用（HTTP）、应用 ↔ 数据库（JDBC）。"],
         accent="accent")
    footer(s)

    # 10 单体：传递路径
    s = new_slide(prs)
    header(s, "模块 2", "单体架构传递路径", "表单提交 → SpringMVC 绑定 → Service → DAO → 数据库")
    steps = [
        ("浏览器录入", ["JSP / HTML", "form name", "x-www-form-urlencoded"]),
        ("Controller", ["请求绑定", "Form 对象", "初步校验"]),
        ("Service", ["业务规则", "计算汇总", "组装 Domain"]),
        ("DAO", ["MyBatis XML", "或 Hibernate", "生成 SQL"]),
        ("数据库", ["CUSTOMER 表", "JDBC 协议", "事务落盘"]),
    ]
    journey_nodes(s, ML, CONTENT_TOP, CW, 2.0, steps)
    warn_callout(s, ML, CONTENT_TOP + 2.4, CW, "最大失真点：BeanUtils 静默拷贝",
                 "属性名拼错不报错，数据悄悄进错列；只能靠人工或字节码分析核对 Form ↔ Entity。")
    footer(s)

    # 11 单体：风险与采集
    s = new_slide(prs)
    header(s, "模块 2", "单体架构：风险点与采集策略", "")
    three_column(s, [
        ("风险 1：硬编码分散", ["HTML name、Form 属性、", "XML 列名三处硬编码", "改名关系散落在", "三个文件类型里"], "warn"),
        ("采集重点 1：Mapper XML", ["MyBatis 的 <resultMap>", "显式记载 Java 属性 ↔", "数据库列的映射关系", "是性价比最高的金矿"], "success"),
        ("采集重点 2：库内暗逻辑", ["存储过程、触发器", "存在数据库里", "应用代码分析覆盖不到", "需单独导出 information_schema"], "accent"),
    ], y_start=CONTENT_TOP, h=4.2)
    footer(s)

    # 12 前后端分离：本质与类比
    s = new_slide(prs)
    header(s, "模块 3", "前后端分离：店面和工厂分家了", "前端独立部署，后端纯 API，双方唯一沟通是 JSON 报文")
    two_column(s,
               "一句话本质", ["前端是天猫店（页面），", "后端是品牌商仓库（API）。", "店面装修不影响仓库，", "反之亦然。"],
               "生活类比", ["网购下单：页面把订单", "信息（JSON）传给仓库，", "仓库发货并把结果", "（响应 JSON）回传。"],
               y_start=CONTENT_TOP, h=3.2)
    card(s, ML, CONTENT_TOP + 3.6, CW, 1.8, "核心变化",
         ["前后端从“同一代码库”变成“靠契约（Contract）对齐”。",
          "契约 = 字段名、类型、是否必填，通常落在 Swagger/OpenAPI 文档里。"],
         accent="accent")
    footer(s)

    # 13 前后端分离：传递路径
    s = new_slide(prs)
    header(s, "模块 3", "前后端分离传递路径", "Vue v-model → Axios → API 网关 → DTO → Service → ORM → DB")
    steps = [
        ("Vue / React", ["v-model 录入", "JS 内存对象", "前端校验"]),
        ("Axios", ["拦截器加工", "JSON.stringify", "HTTPS POST"]),
        ("后端", ["@RequestBody", "Jackson 反序列化", "DTO 接收"]),
        ("Service", ["业务逻辑", "@Valid 校验", "组装 Entity"]),
        ("ORM", ["JPA / MyBatis-Plus", "@Column", "生成 SQL"]),
        ("数据库", ["表 / 列", "事务落盘", "返回结果"]),
    ]
    journey_nodes(s, ML, CONTENT_TOP, CW, 1.9, steps,
                  palette=["accent", "warn", "accent", "accent", "warn", "accent"])
    warn_callout(s, ML, CONTENT_TOP + 2.3, CW, "最大失真点：双层校验",
                 "前端 max:50，后端 @Size(max=30) → 用户输入 40 字，前端放行、后端截断，存入值 ≠ 用户所见。")
    footer(s)

    # 14 前后端分离：风险与采集
    s = new_slide(prs)
    header(s, "模块 3", "前后端分离：风险点与采集策略", "")
    three_column(s, [
        ("采集重点 1：OpenAPI", ["接口文档平台是", "第一采集源", "可自动核对", "前端字段 ↔ DTO"], "success"),
        ("风险 2：拦截器暗改", ["Axios 拦截器统一", "加工字段、转码、", "格式化日期", "契约文档与实际不符"], "warn"),
        ("风险 3：实时协议", ["WebSocket / SSE", "无标准契约文档", "只能靠后端 Message", "类定义采集"], "warn"),
    ], y_start=CONTENT_TOP, h=4.2)
    footer(s)

    # 15 C/S：胖瘦对比
    s = new_slide(prs)
    header(s, "模块 4", "C/S 架构：专用客户端 + 私有协议", "浏览器换成客户端程序，甚至直接连数据库")
    two_column(s,
               "胖 C/S", ["POS 机自带计价/", "促销程序", "算好总价再报总部", "协议私有（WCF/", "自定义 TCP）", "报文外界看不懂"],
               "瘦 C/S", ["终端内嵌 SQL", "控件直接绑", "数据库字段", "ODBC / JDBC", "直连数据库写入", "根本没有后端服务"],
               y_start=CONTENT_TOP, h=4.2)
    footer(s)

    # 16 C/S：风险与采集
    s = new_slide(prs)
    header(s, "模块 4", "C/S 架构：风险点与采集策略", "")
    three_column(s, [
        ("风险 1：协议私有", ["非 HTTP 公开标准", "契约不可得", "只能靠抓包/", "逆向客户端代码"], "warn"),
        ("采集重点：数据库侧", ["开启审计日志", "看哪些表被哪些", "程序账号读写", "字段血缘最可靠来源"], "success"),
        ("风险 2：账号共用", ["几十台终端共用", "一个数据库账号", "无法定位消费方", "应用层完全无感知"], "warn"),
    ], y_start=CONTENT_TOP, h=4.2)
    footer(s)

    # 17 移动/小程序：传递路径
    s = new_slide(prs)
    header(s, "模块 5", "移动 / 小程序架构传递路径", "所有流量被 API 网关统一收口——这是血缘埋点的黄金位置")
    steps = [
        ("手机端录入", ["原生 / H5 /", "小程序 input", "本地校验"]),
        ("本地草稿", ["弱网时先存", "SQLite / MMKV", "恢复后同步"]),
        ("平台中转", ["仅小程序：", "微信/企微", "服务器转发"]),
        ("API 网关", ["鉴权 / 限流", "traceId", "路由日志"]),
        ("后端服务", ["业务逻辑", "ORM", "数据库"]),
    ]
    journey_nodes(s, ML, CONTENT_TOP, CW, 1.9, steps,
                  palette=["accent", "warn", "accent", "success", "accent"])
    text(s, ML, CONTENT_TOP + 2.3, CW, 0.6,
         "网关日志 = 全公司移动端流量的客观记录；携带页面 refer 参数后即可还原“页面 → 接口 → 服务 → 底表”应用层血缘。",
         font_size=12, color="ink", bold=True, font_name=FONT)
    footer(s)

    # 18 移动/小程序：风险与采集
    s = new_slide(prs)
    header(s, "模块 5", "移动 / 小程序：风险点与采集策略", "")
    three_column(s, [
        ("采集重点：网关日志", ["统一出入口", "天然记录", "来源 / 时间 /", "接口 / traceId"], "success"),
        ("风险 1：多端错用", ["iOS / Android /", "小程序 / H5", "调同一 API", "字段理解偏差"], "warn"),
        ("风险 2：离线缓存", ["本地 ↔ 服务器", "合并策略决定", "最终落库值", "录入值 ≠ 存储值"], "warn"),
    ], y_start=CONTENT_TOP, h=4.2)
    footer(s)

    # 19 SOA/ESB：本质与类比
    s = new_slide(prs)
    header(s, "模块 6", "SOA / ESB：中央翻译局", "各系统不再点对点私聊，而是把消息发给企业服务总线统一翻译分发")
    two_column(s,
               "一句话本质", ["各系统只说", "自己的“语言”", "（数据格式）", "所有发言必须经过", "同传间翻译再分发"],
               "生活类比", ["联合国同声传译：", "同传间里的每本", "翻译手册", "（XSLT 脚本）", "就是一条系统间", "数据血缘"],
               y_start=CONTENT_TOP, h=4.2)
    footer(s)

    # 20 SOA/ESB：集中式变形
    s = new_slide(prs)
    header(s, "模块 6", "ESB 中的集中式变形", "一份源头数据 → N 份副本，N 种字段名，N 种格式")
    steps = [
        ("会员系统", ["发布会员主数据", "<MemberID>", "10086"]),
        ("ESB 转换", ["XSLT 改名", "<CUST_NO>", "10086"]),
        ("码值翻译", ["枚举翻译", "1 → M", "男 / Male"]),
        ("格式漂移", ["日期格式", "19900512 →", "1990-05-12"]),
        ("分发", ["SOAP / MQ /", "批量文件", "给 N 个订阅方"]),
    ]
    journey_nodes(s, ML, CONTENT_TOP, CW, 2.0, steps,
                  palette=["accent", "warn", "warn", "warn", "accent"])
    warn_callout(s, ML, CONTENT_TOP + 2.4, CW, "核心资产：路由 + 转换规则",
                 "ESB 不做存储，只转述；它的配置文件就是全公司系统间血缘的集中存档。")
    footer(s)

    # 21 SOA/ESB：风险与采集
    s = new_slide(prs)
    header(s, "模块 6", "SOA / ESB：风险点与采集策略", "")
    three_column(s, [
        ("采集重点 1：路由表", ["ESB 路由规则", "订阅关系", "系统间血缘的", "集中存档"], "success"),
        ("风险 1：脚本过期", ["XSLT / 映射脚本", "改造时未同步更新", "血缘断裂但", "业务照常运行"], "warn"),
        ("风险 2：异步在途", ["MQ 分发存在时滞", "盘点时点不同", "结果不同", "需引入时间窗"], "warn"),
    ], y_start=CONTENT_TOP, h=4.2)
    footer(s)

    # 22 微服务：一次下单旅程
    s = new_slide(prs)
    header(s, "模块 7", "微服务：一次下单的完整旅程", "同步主干 + 异步分支，一张订单被拆散写入多个物理库")
    # sync trunk
    text(s, ML, CONTENT_TOP, CW, 0.3, "同步主干", font_size=12, color="ink", bold=True, font_name=FONT)
    sync = [
        ("前端下单", ["POST /api/orders", "经 API 网关"]),
        ("订单服务", ["校验 / 组装", "ORDER 表写入"]),
        ("库存服务", ["RPC 同步调用", "扣库存 / STOCK_LOG"]),
        ("价格服务", ["RPC 同步调用", "取价规则"]),
    ]
    journey_nodes(s, ML, CONTENT_TOP + 0.35, CW, 1.6, sync)
    # async branches
    text(s, ML, CONTENT_TOP + 2.25, CW, 0.3, "异步分支（MQ: OrderCreated）", font_size=12, color="ink", bold=True, font_name=FONT)
    branches = [
        ("会员服务", ["累加积分", "POINT 表"]),
        ("数据同步", ["转给", "实时数仓"]),
        ("通知服务", ["发短信", "无落库"]),
    ]
    gap = 0.25
    bw = (CW - gap * 2) / 3
    for i, (ttl, lines) in enumerate(branches):
        card(s, ML + i * (bw + gap), CONTENT_TOP + 2.65, bw, 1.5, ttl, lines, accent="warn")
    # arrow from order to branches conceptually
    arrow(s, ML + CW / 2 - 0.4, CONTENT_TOP + 1.95, 0.8, 0.04, fill=C["warn"], line=None)
    footer(s)

    # 23 微服务：RPC vs REST
    s = new_slide(prs)
    header(s, "模块 7", "RPC vs REST：服务间为什么爱用 RPC", "")
    two_column(s,
               "REST", ["传 JSON 文本", "人类可读", "跨语言通用", "但文本解析慢", "无强类型", "编译期无法发现", "字段不匹配"],
               "RPC", ["传二进制或", "高效序列化", "基于共享接口", "定义文件（proto）", "像调本地方法", "编译期即可发现", "字段不匹配"],
               y_start=CONTENT_TOP, h=4.2)
    card(s, ML, CONTENT_TOP + 4.5, CW, 1.5, "治理含义",
         ["proto / 接口 Jar 包 = 服务间契约，可静态采集；但二进制报文抓包不可读，出问题只能靠 TraceID 定位。"],
         accent="accent")
    footer(s)

    # 24 微服务：风险与采集
    s = new_slide(prs)
    header(s, "模块 7", "微服务：风险点与采集策略", "")
    three_column(s, [
        ("采集重点：APM", ["SkyWalking / Zipkin", "通过 TraceID", "自动串联", "跨服务调用链"], "success"),
        ("风险 1：MQ 契约漂移", ["生产者加字段", "旧消费者", "静默丢弃新字段", "无任何报错信号"], "warn"),
        ("风险 2：补偿口径", ["分布式事务", "补偿逻辑写入的", "字段值可能与", "正常链路不同"], "warn"),
    ], y_start=CONTENT_TOP, h=4.2)
    footer(s)

    # 25 套装/遗留：三条路径
    s = new_slide(prs)
    header(s, "模块 8", "套装 / 遗留系统：三条对接路径", "SAP / 主机 / 老 ERP 的业务逻辑固化在厂商内核里，只能在边界治理")
    three_column(s, [
        ("路径 A：GUI 录入", ["SAP GUI 事务码", "DDIC 数据字典", "内核处理规则", "写透明表"], "accent"),
        ("路径 B：接口对接", ["外部系统组装", "IDoc / RFC", "PI/PO 中间件", "映射转换后入站"], "success"),
        ("路径 C：文件批量", ["上游导出", "定长文件 / FTP", "主机作业读取", "生成回执文件"], "warn"),
    ], y_start=CONTENT_TOP, h=3.8)
    card(s, ML, CONTENT_TOP + 4.2, CW, 1.6, "治理切入点",
         ["应用层代码不可得；采集只能在三边界：DDIC 数据字典（RFC 导出）、PI/PO 映射配置、数据库底表结构。"],
         accent="warn")
    footer(s)

    # 26 套装/遗留：风险与采集
    s = new_slide(prs)
    header(s, "模块 8", "套装 / 遗留：风险点与采集策略", "")
    three_column(s, [
        ("采集重点：DDIC", ["用 RFC 函数读", "DD03L 表导出", "字段名称 / 类型 /", "长度 / 中文说明"], "success"),
        ("风险 1：内码裸数据", ["性别 1/2", "金额以分计", "单位内部代码", "翻译表遗漏即错"], "warn"),
        ("风险 2：厂商升级", ["表结构变更", "下游抽数 SQL", "悄悄失效或口径", "漂移，毫无感知"], "warn"),
    ], y_start=CONTENT_TOP, h=4.2)
    footer(s)

    # 27 数据平台：CDC 入湖
    s = new_slide(prs)
    header(s, "模块 9", "数据平台：CDC 实时入湖链路", "没有“人录入”，数据的起点是业务库日志；血缘藏在层层 SQL 里")
    steps = [
        ("业务库", ["INSERT/UPDATE", "生成 Binlog", "物理日志"]),
        ("CDC 采集", ["Canal / Debezium", "伪装从库订阅", "解析为事件流"]),
        ("Kafka", ["消息队列", "按主键分区", "缓冲 / 分发"]),
        ("Flink", ["清洗过滤", "打宽 JOIN", "写湖仓"]),
        ("湖仓", ["Doris /", "StarRocks /", "Iceberg"]),
    ]
    journey_nodes(s, ML, CONTENT_TOP, CW, 2.0, steps)
    warn_callout(s, ML, CONTENT_TOP + 2.4, CW, "注意：Binlog 只记录变更，不记录业务语义",
                 "CDC 告诉你“哪行哪列变了”，但不知道为什么变；业务语义必须来自应用侧登记。")
    footer(s)

    # 28 数据平台：风险与采集
    s = new_slide(prs)
    header(s, "模块 9", "数据平台：风险点与采集策略", "")
    three_column(s, [
        ("采集重点：SQL 解析", ["DataHub /", "OpenLineage / Druid", "解析 SELECT 子句", "得到字段级血缘"], "success"),
        ("风险 1：四层改名", ["ODS→DWD→DWS→ADS", "每层都可能", "改名，任何一环", "登记缺失即断"], "warn"),
        ("风险 2：三个时间", ["Binlog 时间", "业务发生时间", "入仓时间", "口径选错全错"], "warn"),
    ], y_start=CONTENT_TOP, h=4.2)
    footer(s)

    # 29 综合实战：一双鞋的旅程
    s = new_slide(prs)
    header(s, "模块 10", "综合实战：一双鞋从门店到经营报表", "8 类架构在百丽真实场景中的串联")
    stages = [
        ("门店 POS", ["C/S 架构", "扫码开单", "胖客户端算价"]),
        ("集团集成", ["SOA / ESB", "字段改名", "门店编码翻译"]),
        ("SAP ERP", ["套装软件", "IDoc/RFC", "财务凭证"]),
        ("微服务中台", ["会员 / 商品", "MQ 异步", "积分累加"]),
        ("小程序", ["消费者 App", "经 API 网关", "查看订单"]),
        ("数仓", ["CDC + Flink", "四层改名", "汇总指标"]),
        ("驾驶舱", ["前后端分离", "Vue 页面", "报表数字"]),
    ]
    journey_nodes(s, ML, CONTENT_TOP, CW, 2.0, stages,
                  palette=["accent", "warn", "accent", "warn", "accent", "warn", "success"])
    text(s, ML, CONTENT_TOP + 2.4, CW, 0.6,
         "POS 录入的 599 元，到驾驶舱显示的“华东区今日销售额 12,345 万”，中间隔了 8 次变形、4 次改名。",
         font_size=12, color="muted", font_name=FONT)
    footer(s)

    # 30 一页速查卡
    s = new_slide(prs)
    header(s, "附录", "8 类架构一页速查卡", "打印贴工位：协议 / 改名地 / 采集源 / 最大暗坑")
    rows = [
        ("单体", "HTTP 表单 + JDBC", "MyBatis XML", "Mapper XML 解析", "存储过程 / 触发器"),
        ("前后端分离", "REST/JSON", "拦截器 / @JsonProperty", "OpenAPI 契约", "前后端校验不一致"),
        ("C/S", "私有 TCP / 直连 DB", "客户端代码", "数据库审计日志", "客户端版本碎片化"),
        ("移动/小程序", "HTTPS 经网关", "网关参数加工", "网关日志 + refer", "离线缓存漂移"),
        ("SOA/ESB", "SOAP / JMS", "ESB 的 XSLT", "路由 / 映射配置", "异步在途 + 脚本过期"),
        ("微服务", "RPC + MQ", "proto / 消息 Schema", "APM 调用链", "MQ 静默丢新字段"),
        ("套装/遗留", "RFC / IDoc / 文件", "PI/PO 映射", "DDIC 字典导出", "底表内码口径漂移"),
        ("数仓/湖仓", "Binlog→Kafka→SQL", "每层 SQL 列映射", "SQL 解析血缘", "JOIN 丢行 + 时间口径"),
    ]
    cols = ["架构", "传输协议", "改名发生地", "第一采集源", "最大暗坑"]
    col_ws = [1.4, 2.4, 2.4, 2.5, 2.8]
    table_w = sum(col_ws)
    row_h = 0.58
    table_y = CONTENT_TOP
    # header
    xoff = ML
    for i, c in enumerate(cols):
        rect(s, xoff, table_y, col_ws[i], row_h, fill=C["ink"], line=C["white"])
        text(s, xoff + 0.05, table_y + 0.16, col_ws[i] - 0.1, 0.26, c,
             font_size=9, color="white", bold=True, font_name=FONT)
        xoff += col_ws[i]
    # rows
    for r, row in enumerate(rows):
        xoff = ML
        for i, cell in enumerate(row):
            bg = C["white"] if r % 2 == 0 else C["paper"]
            rect(s, xoff, table_y + (r + 1) * row_h, col_ws[i], row_h, fill=bg, line=C["rule"])
            text(s, xoff + 0.05, table_y + (r + 1) * row_h + 0.16, col_ws[i] - 0.1, 0.26, cell,
                 font_size=8.5, color="muted", font_name=FONT)
            xoff += col_ws[i]
    footer(s)

    # 31 5 大认知误区
    s = new_slide(prs)
    header(s, "附录", "5 大认知误区", "")
    myths = [
        ("误区", "接口文档就是契约", "正解", "文档会过期；代码注解生成的 OpenAPI/proto 才是活的契约"),
        ("误区", "数据能存进去就说明一致", "正解", "静默截断、隐式转换、码值翻译都会“成功落库但口径已错”"),
        ("误区", "有调度依赖图就有血缘", "正解", "那是时序不是血缘；字段级血缘必须解析 SQL 本身"),
        ("误区", "直连数据库抽数最准", "正解", "绕过应用语义，拿到的是内码裸数据；准不准看翻译表"),
        ("误区", "MQ 不丢消息就可靠", "正解", "Schema 漂移会让新字段静默消失；可靠性含契约版本管理"),
    ]
    y = CONTENT_TOP
    row_h = 0.88
    for myth, wrong, correct, right in myths:
        rect(s, ML, y, 2.0, row_h, fill=C["warn"], line=None)
        text(s, ML + 0.1, y + 0.1, 1.8, 0.22, myth, font_size=9, color="white", bold=True, font_name=FONT)
        text(s, ML + 0.1, y + 0.35, 1.8, 0.45, wrong, font_size=10, color="white", bold=True, font_name=FONT)
        rect(s, ML + 2.05, y, 1.0, row_h, fill=C["success"], line=None)
        text(s, ML + 2.15, y + 0.3, 0.8, 0.3, correct, font_size=11, color="white", bold=True, font_name=FONT, align="center")
        rect(s, ML + 3.1, y, CW - 3.1, row_h, fill=C["white"], line=C["rule"])
        text(s, ML + 3.2, y + 0.28, CW - 3.3, 0.32, right, font_size=11, color="muted", font_name=FONT)
        y += row_h + 0.12
    footer(s)

    # 32 下一步行动
    s = new_slide(prs)
    header(s, "落地", "回到百丽：下一步的 4 个动作", "")
    actions = [
        ("1. 按传输方式打标签", "给 300+ 系统按 API直连 / 库直连 / MQ / 文件 / ESB 分类，每类配一个采集器。"),
        ("2. 数据库账号权限审计", "优先发现“数据库直连抽数”这类应用层不可见的暗链路。"),
        ("3. 网关层血缘埋点", "移动端/小程序流量经网关收敛，是应用层血缘成本最低的采集点。"),
        ("4. 字段名三级映射核对", "前端字段 ↔ DTO ↔ 表列的命名一致性自动扫描，命名不一致是失真最大源头。"),
    ]
    y = CONTENT_TOP
    for i, (ttl, body) in enumerate(actions):
        rect(s, ML, y, CW, 1.05, fill=C["white"], line=C["rule"])
        rect(s, ML, y, 0.12, 1.05, fill=C["accent"], line=None)
        text(s, ML + 0.25, y + 0.14, CW - 0.4, 0.28, ttl, font_size=14, color="ink", bold=True, font_name=FONT)
        text(s, ML + 0.25, y + 0.5, CW - 0.4, 0.45, body, font_size=11, color="muted", font_name=FONT)
        y += 1.2
    footer(s)

    # 33 结束页
    s = new_slide(prs)
    rect(s, 0, 0, W, H, fill=C["ink"], line=None)
    text(s, ML, 2.4, 9, 0.8, "谢谢", font_size=44, color="white", bold=True, font_name=FONT)
    text(s, ML, 3.35, 9, 0.5, "配套文档", font_size=14, color="accent", bold=True, font_name=FONT)
    multiline(s, ML, 3.95, 9, 1.2,
              ["《系统架构与数据传输方式全景总结_V1.0》",
               "《系统架构数据传输逐跳详细解析_V1.0》",
               "《课程_8类系统架构信息传递路径速成_V1.0》"],
              font_size=12, color="muted", font_name=FONT, line_spacing=1.35)
    text(s, ML, 6.6, 8, 0.22, "百丽数据治理团队 · 2026-09-15", font_size=11, color="muted", font_name=FONT)

    prs.save(str(OUT))
    print(f"Saved: {OUT}")


if __name__ == "__main__":
    main()
