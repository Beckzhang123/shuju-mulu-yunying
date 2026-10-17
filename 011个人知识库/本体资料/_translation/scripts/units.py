# -*- coding: utf-8 -*-
"""本体资料库单元注册表（38 个单元 U01-U38）。
全流程共享此表，确保 ID、目录、页数、来源等字段一致。
"""
import os

BASE = "/workspace/011个人知识库/本体资料"

# (id, group_dir, sub_dir, file, title_zh, pages_expected, source_file_or_None)
_RAW = [
    # 01-顶层本体
    ("U01", "01-顶层本体", "BFO", "BFO2-Reference.pdf",
        "BFO 2.0 参考规范（基本形式本体）", 102, None),
    ("U02", "01-顶层本体", "DOLCE", "DOLCE 本体文档 WonderWeb D17 (Masolo 等 2002).pdf",
        "DOLCE 本体文档（WonderWeb D17）", 38, None),
    ("U03", "01-顶层本体", "DOLCE", "DOLCE 综述 (Borgo-Masolo 2022).pdf",
        "DOLCE 综述（2022）", 25, None),
    ("U04", "01-顶层本体", "OntoUML", "UFO-OntoUML 奠基博士论文 (Guizzardi 2005).pdf",
        "UFO/OntoUML 奠基博士论文（Guizzardi 2005）", 441, None),
    ("U05", "01-顶层本体", "OntoUML", "UFO 综述 The-UFO-Story (Guizzardi 等 2015).pdf",
        "UFO 综述：The UFO Story", 12, None),
    ("U06", "01-顶层本体", "SUMO", "SUMO 概述论文 Towards-a-Standard-Upper-Ontology (Niles-Pease FOIS 2001).pdf",
        "SUMO 概述：走向标准上层本体（FOIS 2001）", 8, None),
    ("U07", "01-顶层本体", "SUMO", "WordNet 到 SUMO 的映射 (Niles-Pease 2003).pdf",
        "WordNet 到 SUMO 的映射（2003）", 5, None),
    ("U08", "01-顶层本体", "GFO", "GFO 规范 Report Nr8 (Herre 2006).pdf",
        "GFO 规范：Report Nr8（Herre 2006）", 81, None),
    ("U09", "01-顶层本体", "GFO", "GFO PartI 草案 v1.0.1 (2007).pdf",
        "GFO 第一部分草案 v1.0.1（2007）", 90, None),
    ("U10", "01-顶层本体", "GFO", "GFO 基础原理 (Herre 2010).pdf",
        "GFO 基础原理（Herre 2010）", 50, None),
    # 02-本体基础设施（W3C，均带 source 源文件）
    ("U11", "02-本体基础设施", "OWL2", "Owl 2 Primer (W3C).pdf",
        "OWL 2 Primer（W3C）", 98, "Owl 2 Primer (W3C) source.md"),
    ("U12", "02-本体基础设施", "RDF11", "Rdf 1.1 Primer (W3C).pdf",
        "RDF 1.1 Primer（W3C）", 20, "Rdf 1.1 Primer (W3C) source.md"),
    ("U13", "02-本体基础设施", "SKOS", "Skos Reference (W3C).pdf",
        "SKOS 参考（W3C）", 55, "Skos Reference (W3C) source.md"),
    ("U14", "02-本体基础设施", "SKOS", "Skos Primer (W3C).pdf",
        "SKOS Primer（W3C）", 29, "Skos Primer (W3C) source.md"),
    ("U15", "02-本体基础设施", "PROV-O", "Prov-O The PROV Ontology (W3C).pdf",
        "PROV-O：PROV 本体（W3C）", 99, "Prov-O The PROV Ontology (W3C) source.html"),
    ("U16", "02-本体基础设施", "DCAT3", "Dcat 3 (W3C).pdf",
        "DCAT 3 数据目录词汇表（W3C）", 110, "Dcat 3 (W3C) source.html"),
    ("U17", "02-本体基础设施", "SSN", "Ssn Semantic Sensor Network Ontology (W3C).pdf",
        "SSN 语义传感器网络本体（W3C）", 81, "Ssn Semantic Sensor Network Ontology (W3C) source.html"),
    # 03-行业本体 — 金融监管
    ("U18", "03-行业本体", "金融监管-FIBO_OMG_ACTUS/FIBO", "FIBO Foundations 基础规范 (OMG formal-17-08-03).pdf",
        "FIBO 基础规范（FND）", 250, None),
    ("U19", "03-行业本体", "金融监管-FIBO_OMG_ACTUS/FIBO", "FIBO Business Entities 业务实体规范 (OMG formal-2018-01-01).pdf",
        "FIBO 业务实体规范（BE）", 142, None),
    ("U20", "03-行业本体", "金融监管-FIBO_OMG_ACTUS/FIBO", "FIBO Financial Business and Commerce 金融业务与商业规范 (OMG FBC 1.0).pdf",
        "FIBO 金融业务与商业规范（FBC）", 128, None),
    ("U21", "03-行业本体", "金融监管-FIBO_OMG_ACTUS/OMG", "OMG ODM 本体定义元模型规范 (OMG formal-14-09-02).pdf",
        "OMG 本体定义元模型规范（ODM）", 362, None),
    ("U22", "03-行业本体", "金融监管-FIBO_OMG_ACTUS/OMG", "FIBO V2 金融行业业务本体总览 (OMG dtc-19-01-01).pdf",
        "FIBO V2 金融行业业务本体总览", 79, None),
    ("U23", "03-行业本体", "金融监管-FIBO_OMG_ACTUS/ACTUS", "ACTUS 技术规范 Technical Specification v1.1 (ACTUS FRF 2020).pdf",
        "ACTUS 技术规范 v1.1", 33, None),
    ("U24", "03-行业本体", "金融监管-FIBO_OMG_ACTUS/ACTUS", "ACTUS 从合约数据到风险分析 (EDM Council 2023).pdf",
        "ACTUS：从合约数据到风险分析", 48, None),
    # 03-行业本体 — 制造工业
    ("U25", "03-行业本体", "制造工业-IOF_ISO10303_OntoSTEP/IOF", "IOF Core Ontology 论文 (The Industrial Ontologies Foundry Core Ontology).pdf",
        "IOF 核心本体论文", 13, None),
    ("U26", "03-行业本体", "制造工业-IOF_ISO10303_OntoSTEP/IOF", "IOF 视角与使命 (The Industrial Ontologies Foundry Perspectives).pdf",
        "IOF 视角与使命", 6, None),
    ("U27", "03-行业本体", "制造工业-IOF_ISO10303_OntoSTEP/ISO10303", "NASA STEP Application Handbook (ISO 10303 Version 3).pdf",
        "NASA STEP 应用手册（ISO 10303 v3）", 181, None),
    ("U28", "03-行业本体", "制造工业-IOF_ISO10303_OntoSTEP/OntoSTEP", "OntoSTEP OWL-DL 本体 (NISTIR 7561).pdf",
        "OntoSTEP OWL-DL 本体（NISTIR 7561）", 34, None),
    ("U29", "03-行业本体", "制造工业-IOF_ISO10303_OntoSTEP/OntoSTEP", "OntoSTEP 基于本体丰富产品模型数据 (Enriching Product Model Data).pdf",
        "OntoSTEP：基于本体丰富产品模型数据", 27, None),
    # 03-行业本体 — 医疗生命科学
    ("U30", "03-行业本体", "医疗生命科学-SNOMED_FHIR_OBO/SNOMED", "SNOMED CT Starter Guide.pdf",
        "SNOMED CT 入门指南", 63, None),
    ("U31", "03-行业本体", "医疗生命科学-SNOMED_FHIR_OBO/HL7-FHIR", "FHIR R5 完整规范包 fhir-spec.zip",
        "HL7 FHIR R5 核心叙事导读", None, None),  # FHIR zip，由 fhir_extract 单独处理
    ("U32", "03-行业本体", "医疗生命科学-SNOMED_FHIR_OBO/OBO-Foundry", "OBO Foundry in 2021 (Database).pdf",
        "OBO Foundry 2021 现状（Database）", 9, None),
    ("U33", "03-行业本体", "医疗生命科学-SNOMED_FHIR_OBO/OBO-Foundry", "OBO Foundry coordinated evolution 2007 (Nat Biotech).pdf",
        "OBO Foundry 协同演化（2007，Nat Biotech）", 5, None),
    # 03-行业本体 — 法律合规
    ("U34", "03-行业本体", "法律合规-LKIF_ELI_LegalRuleML/LKIF", "LKIF Core 本体论文 (Hoekstra, LOAIT 2008).pdf",
        "LKIF Core 本体论文（LOAIT 2008）", 21, None),
    ("U35", "03-行业本体", "法律合规-LKIF_ELI_LegalRuleML/LKIF", "LKIF Core 法律领域原则化本体开发 (Hoekstra et al. 2008).pdf",
        "LKIF Core 法律领域原则化本体开发", 21, None),
    ("U36", "03-行业本体", "法律合规-LKIF_ELI_LegalRuleML/ELI", "ELI 实施指南 ELI implementation guide (欧盟出版物局 2024).pdf",
        "ELI 实施指南（2024）", 104, None),
    ("U37", "03-行业本体", "法律合规-LKIF_ELI_LegalRuleML/ELI", "ELI Good Practices and Guidelines 2018 (欧盟出版物局).pdf",
        "ELI 良好实践与指南（2018）", 88, None),
    ("U38", "03-行业本体", "法律合规-LKIF_ELI_LegalRuleML/OASIS-LegalRuleML", "OASIS LegalRuleML Core Spec 1.0.pdf",
        "OASIS LegalRuleML 核心规范 1.0", 92, None),
]


def _build():
    out = []
    for t in _RAW:
        uid, grp, sub, fn, title, pages, src = t
        d = os.path.join(BASE, grp, sub)
        out.append({
            "id": uid, "group": grp, "dir": d, "file": fn,
            "pdf": os.path.join(d, fn), "title": title,
            "pages_expected": pages, "source": src,
            "source_path": os.path.join(d, src) if src else None,
            "is_zip": fn.endswith(".zip"),
        })
    return out


UNITS = _build()
BY_ID = {u["id"]: u for u in UNITS}

WORK = os.path.join(BASE, "_translation", "work")
BOARD = os.path.join(BASE, "_translation", "board")
STATE = os.path.join(BASE, "_translation", "work", "_state.json")


def work_dir(uid):
    p = os.path.join(WORK, uid)
    os.makedirs(p, exist_ok=True)
    return p


if __name__ == "__main__":
    print(f"{len(UNITS)} units registered")
    for u in UNITS:
        ok = os.path.exists(u["pdf"])
        print(f"{u['id']}  pages={u['pages_expected']}  pdf={'OK' if ok else 'MISSING'}  "
              f"src={'Y' if u['source_path'] else '-'}  {u['title'][:40]}")
