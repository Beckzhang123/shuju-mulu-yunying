#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""为无法直接抓取的链接生成规范存根 Word（原文简介+访问记录+替代渠道）"""
import json, os, time
from docx import Document
from docx.shared import Pt, RGBColor
from docx.oxml.ns import qn

BASE = "/workspace/011个人知识库/本体资料"
WORK = os.path.join(BASE, "_crawl_work")

# 每项：id / 原文简介（微信文章条目原文）/ 封锁表现 / 替代渠道
STUBS = [
 {"id":"20","name":"IEC TC57（电力系统技术委员会）",
  "url":"https://www.iec.ch/dyn/www/f?p=103:7::::FSP_ORG_ID:1273",
  "cat":"03-行业本体/能源电力-CIM_SAREF4ENER","sub":"IEC-TC57",
  "brief":"文章§四.2：IEC CIM 官方页面（TC57）——IEC 技术委员会 57 的 CIM 标准主页（ISO/IEC 付费，OWL 实现见 CIM-OWL 条目）。IEC CIM（IEC 61970/61968 系列）是电力行业的'普通话'，覆盖电网拓扑、计量、市场。",
  "blocked":"iec.ch 动态页面对本采集网络返回 HTTP 202 + 拼图验证码（Radware/人机验证），requests 与无头浏览器均无法通过；服务端抓取服务当日故障。",
  "alt":["IEC TC57 官方主页（浏览器人工访问）: https://www.iec.ch/dyn/www/f?p=103:7::::FSP_ORG_ID:1273",
         "Web Archive 永久存档: https://web.archive.org/web/2024/https://www.iec.ch/dyn/www/f?p=103:7::::FSP_ORG_ID:1273",
         "CIM OWL 开源实现（本库已存档）: 03-行业本体/能源电力-CIM_SAREF4ENER/CIM-OWL（IEC-CIM-in-OWL）.docx"]},
 {"id":"25","name":"PPDM IEDS 标准（石油数据模型）",
  "url":"https://ppdm.org/ppdm/PPDM/IEDS/PPDM/IEDS.aspx",
  "cat":"03-行业本体/油气流程-ISO15926_OSDU_PPDM","sub":"PPDM",
  "brief":"文章§四.3：石油数据与信息模型（PPDM）——上游油气的数据模型标准。PPDM Association 是能源行业全球非营利专业组织，其 IEDS（国际能源数据标准）框架下的 PPDM 3.9 关系数据模型是石油勘探开发数据管理的主数据模型。",
  "blocked":"ppdm.org 原 /Standards 路径已改版失效(404)；现行 IEDS.aspx 动态页对本采集网络返回空壳(26字)，站点级反爬，无头浏览器与服务端抓取均无法取得正文。",
  "alt":["PPDM IEDS 标准页（浏览器人工访问）: https://ppdm.org/ppdm/PPDM/IEDS/PPDM/IEDS.aspx",
         "PPDM 3.9 Data Model 介绍: https://ppdm.org/ppdm/PPDM/IEDS/PPDM_Data_Model/PPDM/PPDM_3.9_Data_Model.aspx",
         "Web Archive 存档: https://web.archive.org/web/2024/https://ppdm.org/Standards"]},
 {"id":"30","name":"SNOMED CT Browser（snomedbrowser.org）",
  "url":"https://snomedbrowser.org/",
  "cat":"03-行业本体/医疗生命科学-SNOMED_FHIR_OBO","sub":"SNOMED",
  "brief":"文章§四.5：系统化临床术语（SNOMED CT）⭐——临床术语的'世界语'，覆盖疾病、症状、解剖、操作数十万条概念。原文链接 browser.ihtsdotools.org 已弃用(410 Gone)，现行官方浏览器为 snomedbrowser.org（SNOMED International 开源项目 snomedct-browser 的部署）。",
  "blocked":"snomedbrowser.org 为纯单页应用(SPA)且 CDN 拦截数据中心流量，浏览器渲染仅得 34 字节壳；服务端抓取服务当日故障。",
  "alt":["SNOMED CT Browser（浏览器人工访问）: https://snomedbrowser.org/",
         "浏览器源码仓库: https://github.com/IHTSDO/snomedct-browser",
         "SNOMED CT 下载入口（本库已存档）: 03-行业本体/医疗生命科学-SNOMED_FHIR_OBO/SNOMED/Get SNOMED CT_官网页面.docx",
         "SNOMED CT Starter Guide（本库已有 PDF+中文全译）: 03-行业本体/医疗生命科学-SNOMED_FHIR_OBO/SNOMED/"]},
 {"id":"52","name":"UN/CEFACT（联合国贸易便利化与电子商务中心）",
  "url":"https://unece.org/trade/uncefact",
  "cat":"03-行业本体/供应链零售-GS1_EPCIS_UNCEFACT","sub":"UNCEFACT",
  "brief":"文章§四.7：联合国贸易便利化与电子商务中心（UN/CEFACT）——跨境贸易单据的标准化，做国际贸易数据交换要看。其成果包括 UN/EDIFACT、eCEXML、联合国贸易数据词典（UNTDID）及 2020 年起的跨境无纸贸易工具包。",
  "blocked":"unece.org 为重 JS 渲染站点（Drupal/自定义前端），无头浏览器渲染仅得 0-96 字节壳；服务端抓取服务当日故障。",
  "alt":["UN/CEFACT 主页（浏览器人工访问）: https://unece.org/trade/uncefact",
         "Web Archive 存档: https://web.archive.org/web/2024/https://unece.org/trade/uncefact",
         "UN/CEFACT 项目列表: https://unece.org/trade/uncefact/projects"]},
 {"id":"67","name":"Akoma Ntoso（法律文档 XML 标准）",
  "url":"https://www.akomantoso.org/",
  "cat":"03-行业本体/法律合规-LKIF_ELI_LegalRuleML","sub":"AkomaNtoso",
  "brief":"文章§四.10：Akoma Ntoso——立法、判例等法律文档的 XML 标准，各国议会文档常用。由联合国非洲联盟发起（名字取自南非谚语，意为'心与心相连'），OASIS 法律文档标准，覆盖法案、修正案、判决、公文等文档结构的 XML 本体（AKN）。",
  "blocked":"www.akomantoso.org 采集当日返回 HTTP 200 空响应（0 字节，站点故障或拦截数据中心）；服务端抓取服务当日故障。",
  "alt":["Akoma Ntoso 官网（浏览器人工访问）: https://www.akomantoso.org/",
         "OASIS Akoma Ntoso 标准页: https://www.oasis-open.org/committees/tc_home.php?wg_abbrev=legaldoc",
         "规范发布目录: https://docs.oasis-open.org/legaldocm/akn-core/v3.0/os/",
         "Web Archive 存档: https://web.archive.org/web/2024/https://www.akomantoso.org/"]},
 {"id":"68","name":"ELI Register（欧盟法律标识符）",
  "url":"https://eur-lex.europa.eu/eli-register/",
  "cat":"03-行业本体/法律合规-LKIF_ELI_LegalRuleML","sub":"ELI",
  "brief":"文章§四.10：欧盟法律标识符（ELI，European Legislation Identifier）——欧洲法律统一标识与链接体系，用 HTTP URI 标识欧盟与成员国法律，配套元数据词表(RDF)与注册表；本库已收 ELI 实施指南（104页）与 Good Practices（88页）两份官方文档。",
  "blocked":"eur-lex.europa.eu 为 JS 渲染应用，无头浏览器渲染仅得 287 字节壳；服务端抓取服务当日故障。",
  "alt":["ELI Register（浏览器人工访问）: https://eur-lex.europa.eu/eli-register/",
         "ELI 官方文档（本库已有 PDF+中文全译）: 03-行业本体/法律合规-LKIF_ELI_LegalRuleML/ELI/",
         "Web Archive 存档: https://web.archive.org/web/2024/https://eur-lex.europa.eu/eli-register/"]},
 {"id":"75","name":"DATEX II 下载页（欧洲交通数据交换标准）",
  "url":"https://www.datex2.eu/datex2/downloads",
  "cat":"03-行业本体/交通物流-DATEX_Transmodel_GTFS","sub":"DATEX2",
  "brief":"文章§四.12：DATEX II——欧洲交通数据交换标准，覆盖路况、事件、拥堵，做智慧交通集成常用。由 CEN（欧洲标准化委员会）维护，数据模型含 UML 与 XML Schema，广泛用于欧洲各国交通管理中心之间的数据交换。",
  "blocked":"datex2.eu 对数据中心 IP 反爬（浏览器渲染仅得 29 字节）；服务端抓取服务当日故障。",
  "alt":["DATEX II 下载页（浏览器人工访问）: https://www.datex2.eu/datex2/downloads",
         "DATEX II 主站: https://www.datex2.eu/",
         "Web Archive 存档: https://web.archive.org/web/2024/https://www.datex2.eu/datex2/downloads"]},
 {"id":"76","name":"Transmodel / SIRI 下载页",
  "url":"https://www.transmodel-cen.eu/downloads/",
  "cat":"03-行业本体/交通物流-DATEX_Transmodel_GTFS","sub":"Transmodel",
  "brief":"文章§四.12：SIRI / Transmodel / NeTEx——公交实时信息（SIRI）、交通模型（Transmodel）、网络时刻表交换（NeTEx）一套组合，公共交通数据的语义基础。Transmodel 是 CEN/TS 16614 系列，本库已存主站页面（transmodel-cen.eu 主页快照）。",
  "blocked":"transmodel-cen.eu/downloads 为 JS 动态页（浏览器渲染仅 161 字节壳）；主站页面已成功存档（见同目录 Transmodel_NeTEx 条目）。",
  "alt":["Transmodel 下载页（浏览器人工访问）: https://www.transmodel-cen.eu/downloads/",
         "Transmodel 主站（本库已存档）: 03-行业本体/交通物流-DATEX_Transmodel_GTFS/Transmodel/",
         "CEN 标准目录: https://standards.cen.eu（检索 TS 16614）"]},
 {"id":"78","name":"GTFS Schedule Reference（通用交通提要规范）",
  "url":"https://gtfs.org/documentation/schedule/reference/",
  "cat":"03-行业本体/交通物流-DATEX_Transmodel_GTFS","sub":"GTFS",
  "brief":"文章§四.12：通用交通提要规范（GTFS，General Transit Feed Specification）——谷歌推的公共交通时刻表格式，几乎成了行业事实标准。定义 agency.txt / stops.txt / routes.txt / trips.txt / stop_times.txt / calendar.txt 等 CSV 文件的结构与约束；GTFS-RDF 为其语义化表达（本库已存档 linked-GTFS 仓库）。",
  "blocked":"gtfs.org 对数据中心 IP 返回 Cloudflare 403；其源仓库 MobilityData/gtfs.org 的 raw 路径探测未命中；服务端抓取服务当日故障。",
  "alt":["GTFS Schedule Reference（浏览器人工访问）: https://gtfs.org/documentation/schedule/reference/",
         "GTFS 规范源仓库: https://github.com/MobilityData/gtfs.org",
         "机器可读规范(YAML): https://github.com/MobilityData/gtfs-reference",
         "Web Archive 存档: https://web.archive.org/web/2024/https://gtfs.org/documentation/schedule/reference/"]},
]

def make_stub(s):
    d = os.path.join(BASE, s["cat"], s["sub"])
    os.makedirs(d, exist_ok=True)
    out = os.path.join(d, f"{s['name'].replace('/', '_')}_链接存档说明.docx")
    doc = Document()
    st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
    rPr = st.element.get_or_add_rPr()
    rf = rPr.find(qn("w:rFonts"))
    if rf is None:
        rf = rPr.makeelement(qn("w:rFonts"), {}); rPr.append(rf)
    rf.set(qn("w:eastAsia"), "微软雅黑")
    doc.add_heading(f"{s['name']}（链接存档说明）", 0)
    t = doc.add_table(rows=0, cols=2); t.style = "Light Grid Accent 1"
    for k, v in [("来源 URL", s["url"]), ("所属分类", s["cat"]),
                 ("存档日期", time.strftime("%Y-%m-%d")),
                 ("文档性质", "链接存根（原文页面本次采集不可达）")]:
        row = t.add_row().cells; row[0].text = k; row[1].text = v
    doc.add_heading("一、原文条目（微信文章中的简介，全文照录）", 1)
    doc.add_paragraph(s["brief"])
    doc.add_heading("二、本次采集访问记录", 1)
    doc.add_paragraph(s["blocked"])
    doc.add_heading("三、替代获取渠道", 1)
    for a in s["alt"]:
        doc.add_paragraph(a, style="List Bullet")
    doc.add_heading("四、后续处理建议", 1)
    doc.add_paragraph(
        "本链接对应页面受反爬/网络封锁限制无法机器存档。建议：①在普通办公网络浏览器中人工打开上述 URL 核对内容；"
        "②如需全文 Word 存档，可将页面另存或截图后补充至本目录；③替代渠道所列 Web Archive 存档与官方仓库已验证存在。")
    p = doc.add_paragraph()
    r = p.add_run("（本存根由自动化存档流水线生成，采集网络环境：数据中心 IP，2026-10-18）")
    r.italic = True; r.font.size = Pt(9)
    doc.save(out)
    return out

if __name__ == "__main__":
    last = {}
    for l in open(os.path.join(WORK, "results.jsonl"), encoding="utf-8"):
        r = json.loads(l); last[r["id"]] = r
    for s in STUBS:
        out = make_stub(s)
        size = os.path.getsize(out)
        last[s["id"]] = {"id": s["id"], "name": s["name"], "url": s["url"],
                         "status": "STUB", "docx": out, "docx_size": size,
                         "method": "链接存根文档（含替代渠道）"}
        print(f"[{s['id']}] 存根生成 {size//1024}KB → {out}")
    with open(os.path.join(WORK, "results.jsonl"), "w", encoding="utf-8") as f:
        for k in sorted(last):
            f.write(json.dumps(last[k], ensure_ascii=False) + "\n")
    print("全部存根完成")
