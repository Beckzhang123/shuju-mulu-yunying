# Type 2: Add New Row | Kimball Dimensional Modeling Techniques

> **来源**: Kimball Group 官网 · Dimensional Modeling Techniques
> **URL**: https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/type-2/
> **下载日期**: 2026-10-30 ｜ HTML 原文同目录存档（type2_add_new_row.html, 100KB）
> **中文注**: SCD Type 2=第二类缓慢变化维：新增版本行+生效/失效日期+当前行指示器保留历史。（换机案例及"本体与既有服务的分工"为引用方设计示例，非 Kimball 原文；亦不意味着所有缓慢变化维都采用此方式）

---

## 官方原文（English, verbatim）

Slowly changing dimension type 2 changes add a new row in the dimension with the updated attribute values. This requires generalizing the primary key of the dimension beyond the natural or durable key because there will potentially be multiple rows describing each member. When a new row is created for a dimension member, a new primary surrogate key is assigned and used as a foreign key in all fact tables from the moment of the update until a subsequent change creates a new dimension key and updated dimension row.

A minimum of three additional columns should be added to the dimension row with type 2 changes: 1) row effective date or date/time stamp; 2) row expiration date or date/time stamp; and 3) current row indicator.

---

*存档说明：供《维度建模权威指南》TRIZ 研究档案（上级目录）引用的官方一手来源；译文从略，以英文原文为准。*
