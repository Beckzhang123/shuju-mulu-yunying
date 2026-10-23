---
title: "DTDL (Azure)（GitHub 仓库存档）"
---

# DTDL (Azure)（GitHub 仓库存档）

| 仓库信息 | 内容 |
|---|---|
| 原文标题 | Azure/opendigitaltwins-dtdl |
| 来源 URL | https://github.com/Azure/opendigitaltwins-dtdl |
| 页面类型 | GitHub 仓库（README 全文 + 仓库元数据） |
| 所属分类 | 03-行业本体/数字孪生-AAS_DTDL_WoT / DTDL |
| 文章简介 | 微软数字孪生定义语言，文章§四.9 |
| 仓库描述 | Digital Twins Definition Language |
| Star 数 | 576 ｜ 默认分支 | master ｜ 许可证 | CC-BY-4.0 |
| 主题标签 |  |
| 抓取时间 | 2026-10-18 13:30 |
| 抓取方式 | GitHub API（README raw + repo metadata） |

---

## 正文（README 全文照录）

# Digital Twins Definition Language

The Digital Twins Definition Language (DTDL) is a language for describing models and interfaces for IoT digital twins. Digital twins are models of entities in the physical environment such as shipping containers, rooms, factory floors, or logical entities that participate in IoT solutions. Using DTDL to describe a digital twin's capabilities enables the IoT solutions to leverage the semantics of the entity.

DTDL is open to the community and Microsoft welcomes collaboration with customers, partners, and the industry. It is based on open W3C standards such as [JSON-LD](https://json-ld.org/) and [RDF](https://www.w3.org/RDF/) which allow for easier adoption across services and tooling.

## :dart: DTDL Versions

DTDL has evolved over time, resulting in the next versions:

|Version|Docs|Notes|
|---|---|---|
|v1-preview|[dtdlv1.md](./DTDL/v1-preview/dtdlv1.md)|Out of support|
|v2|[DTDL.v2.md](./DTDL/v2/DTDL.v2.md)|Supported in ADT, IoTCentral and IoT Plug and Play|
|v3|[DTDL.v3.md](./DTDL/v3/DTDL.v3.md)|Supported in ADT and IoT Plug and Play|
|v4|[DTDL.v4.md](./DTDL/v4/DTDL.v4.md)|Supported in Azure IoT Operations|

## :point_right: A Simple Example

The next interface describes a thermostat reporting temperature as degreeCelsius:

```json
{
  "@context": [
    "dtmi:dtdl:context;4",
    "dtmi:dtdl:extension:quantitativeTypes;2"
  ],
  "@id": "dtmi:com:example:Thermostat;1",
  "@type": "Interface",
  "displayName": "Thermostat",
  "description": "Reports current temperature.",
  "contents": [
    {
      "@type": [
        "Telemetry",
        "Temperature"
      ],
      "name": "temperature",
      "displayName" : "Temperature",
      "description" : "Temperature in degrees Celsius.",
      "schema": "double",
      "unit": "degreeCelsius"
    }
  ]
}
```

## :cloud: Services using DTDL

- [Azure Digital Twins](https://azure.microsoft.com/products/digital-twins/)
- [Azure IoT Plug and Play](https://aka.ms/iotpnp) 
- [Azure Device Models Repository](https://aka.ms/dmr) 
- [Azure IoT Central](https://azure.microsoft.com/products/iot-central)

## :hammer_and_wrench: Developer Tools for DTDL

- [DTDL Parser for .NET](https://aka.ms/dtdl-parser)
- [VSCode DTDL extension](https://aka.ms/dtdl-vscode)
- [Azure IoT Explorer](https://learn.microsoft.com/azure/iot-fundamentals/howto-use-iot-explorer)

## :book: Modeling Guides

- [IoT Plug and Play modeling guide](https://learn.microsoft.com/azure/iot-develop/concepts-modeling-guide)
- [ADT modeling guide](https://learn.microsoft.com/azure/digital-twins/concepts-models)
- [DTDL ontologies](https://learn.microsoft.com/azure/digital-twins/concepts-ontologies)


---

*存档说明：本文档由自动化流水线于 2026-10-18 生成；README 全文照录，正文内图片已全部下载嵌入本档。*
