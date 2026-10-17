# 金融监管本体/标准资料清单 — FIBO / OMG / ACTUS

> 采集日期：2026-10-16 | 采集方式：WebSearch 定位直链 + curl -L 下载 | 验证：`file` 确认 PDF + PyPDF2/pdfplumber 页数复核，全部 > 20KB
> 注意：OMG 老链接 `omg.org/cgi-bin/doc?xxx.pdf` 部分已失效（如 SEC 1.0 返回 404），有效路径为 `https://www.omg.org/spec/EDMC-FIBO/<模块>/<版本>/PDF`

## 1. FIBO（Financial Industry Business Ontology，金融行业业务本体）★ 重点

| 文件 | 页数 | 大小 | 来源 URL | 状态 |
|---|---|---|---|---|
| FIBO/Foundations 基础规范 (OMG formal-17-08-03).pdf | 250 | 10.5MB | https://www.omg.org/spec/EDMC-FIBO/FND/1.2/PDF | ✅ 成功 |
| FIBO/Business Entities 业务实体规范 (OMG formal-2018-01-01).pdf | 142 | 10.6MB | https://www.omg.org/spec/EDMC-FIBO/BE/1.1/PDF | ✅ 成功 |
| FIBO/Financial Business and Commerce 金融业务与商业规范 (OMG FBC 1.0).pdf | 128 | 8.1MB | https://www.omg.org/spec/EDMC-FIBO/FBC/1.0/PDF | ✅ 成功 |

- FND 1.2：FIBO 基础模块正式规范（形式化文档 formal/17-08-03），涵盖模型内容与本体架构。
- BE：业务实体模块正式规范（formal/2018-01-01，经 /BE/1.1/PDF 端点获取，封面标注 Version 1.0 formal 版）。
- FBC 1.0：金融业务与商业模块正式规范。
- SEC（Securities）1.0 PDF 在 OMG 站点返回 404，未单独成册获取（SEC 内容已并入 FIBO V2，见 OMG 条目）。
- 其他可用源（未使用）：EDM Council https://spec.edmcouncil.org/fibo/ 、GitHub EDMCouncil/fibo（本环境 github.com 不可达）。

## 2. OMG（Object Management Group 标准组织，FIBO 母组织）

| 文件 | 页数 | 大小 | 来源 URL | 状态 |
|---|---|---|---|---|
| OMG/OMG ODM 本体定义元模型规范 (OMG formal-14-09-02).pdf | 362 | 3.5MB | https://www.omg.org/spec/ODM/1.1/PDF | ✅ 成功 |
| OMG/FIBO V2 金融行业业务本体总览 (OMG dtc-19-01-01).pdf | 79 | 782KB | https://www.omg.org/cgi-bin/doc?dtc/19-01-01.pdf | ✅ 成功 |

- ODM（Ontology Definition Metamodel）1.1：OMG 本体定义元模型正式规范（2014-09，formal/14-09-02），OMG 模型驱动/本体工程方向代表性标准，与 UML/MOF/OWL/SKOS 映射。注：`file` 头部显示 419 页为线性化残留计数，PyPDF2 与 pdfplumber 复核均为 362 页。
- FIBO V2（dtc/2019-01-01，2019-01，FTF Beta 1）：OMG 发布的 FIBO 2.0 合订总览文档（标准文档 URL omg.org/spec/FIBO/2.0），含各模块（含 SEC 证券）索引，作为 OMG 口径的 FIBO 封面/总览文档归入本条目。

## 3. ACTUS（Algorithmic Contract Types Unified Standards，金融合同算法分类标准）

| 文件 | 页数 | 大小 | 来源 URL | 状态 |
|---|---|---|---|---|
| ACTUS/ACTUS 技术规范 Technical Specification v1.1 (ACTUS FRF 2020).pdf | 33 | 364KB | https://www.actusfrf.org/_files/ugd/3df5e2_11de48b7dffd47758c729f21e9d5219a.pdf | ✅ 成功 |
| ACTUS/ACTUS 从合约数据到风险分析 (EDM Council 2023).pdf | 48 | 5.0MB | https://edmcouncil.org/wp-content/uploads/2023/04/EDMWebinar_ACTUS_May2023.pdf | ✅ 成功 |

- Technical Specification v1.1（2020-06-08，Nils Bundi，ACTUS Financial Research Foundation）：ACTUS 官方技术规范，定义合约属性、状态变量、合约事件、状态转移函数与合约类型算法（来源页 https://www.actusfrf.org/techspecs）。
- EDM Council 研讨会（2023-05，Willi Brammertz 等）：从细粒度金融合约数据到风险分析与智能合约，介绍 ACTUS 数据模型应用。
- 说明：omg.org/spec/ACTUS 不存在——ACTUS 标准由 ACTUS FRF 维护，与 OMG 的关联是 ACTUS 合约类型已编入 EDM Council FIBO 本体（spec.edmcouncil.org/fibo/ontology/ACTUS/）。
- 附注：techspecs 页另一 PDF（ecec16…）为 2018 年 v1.0-RC 旧版技术规范，与 v1.1 冗余，未保留。

## 汇总

| 条目 | 文件数 | 总页数 | 状态 |
|---|---|---|---|
| FIBO | 3 | 520 | ✅ 全部成功 |
| OMG | 2 | 441 | ✅ 全部成功 |
| ACTUS | 2 | 81 | ✅ 全部成功 |
| **合计** | **7** | **1042** | **7/7 有效（100%）** |
