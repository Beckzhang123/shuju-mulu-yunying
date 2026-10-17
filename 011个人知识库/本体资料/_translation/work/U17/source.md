<div id="respecHeader" class="head" role="contentinfo">

[![W3C](https://www.w3.org/StyleSheets/TR/2016/logos/W3C)](https://www.w3.org/) [![OGC](https://www.w3.org/2017/01/ogc_logo.png)]()

# Semantic Sensor Network Ontology

## W3C Recommendation 19 October 2017 (Link errors corrected 08 December 2017)

This version:  
[https://www.w3.org/TR/2017/REC-vocab-ssn-20171019/](https://www.w3.org/TR/2017/REC-vocab-ssn-20171019/)

Latest published version:  
<https://www.w3.org/TR/vocab-ssn/>

Latest editor's draft:  
<https://w3c.github.io/sdw/ssn/>

Implementation report:  
[https://w3c.github.io/sdw/ssn-usage/](%20https://w3c.github.io/sdw/ssn-usage/)

Previous version:  
<https://www.w3.org/TR/2017/PR-vocab-ssn-20170907/>

Editors:  
Armin Haller, [Australian National University](https://www.cbe.anu.edu.au/)

Krzysztof Janowicz, [University of California, Santa Barbara](https://geog.ucsb.edu/)

Simon Cox, [CSIRO](http://csiro.au/)

Danh Le Phuoc, [Technical University of Berlin](http://www.tu-berlin.de/)

Kerry Taylor, [Australian National University](https://cecs.anu.edu.au/)

Maxime Lefrançois, [École Nationale Supérieure des Mines de Saint-Étienne](http://www.mines-stetienne.fr/)

Contributors (ordered alphabetically):  
Rob Atkinson, Metalinkage

Raúl García-Castro, Universidad Politécnica de Madrid

Joshua Lieberman, Tumbling Walls

Claus Stadler, Universität Leipzig

Repository:  
[GitHub](https://github.com/w3c/sdw)

[Issues](https://github.com/w3c/sdw/issues)

OGC Document Number:  
OGC 16-079

Please check the [**errata**](https://www.w3.org/2017/10/vocab-ssn-errata.html) for any errors or issues reported since publication.

See also [**translations**](https://www.w3.org/2003/03/Translations/byTechnology?technology=vocab-ssn).

[Copyright](https://www.w3.org/Consortium/Legal/ipr-notice#Copyright) © 2017 [OGC](http://www.opengeospatial.org/) & [W3C](https://www.w3.org/) ^(®) ( [MIT](https://www.csail.mit.edu/), [ERCIM](https://www.ercim.eu/), [Keio](https://www.keio.ac.jp/), [Beihang](http://ev.buaa.edu.cn/)), W3C [liability](https://www.w3.org/Consortium/Legal/ipr-notice#Legal_Disclaimer), [trademark](https://www.w3.org/Consortium/Legal/ipr-notice#W3C_Trademarks) and [document use](https://www.w3.org/Consortium/Legal/copyright-documents) rules apply.

------------------------------------------------------------------------

</div>

<div id="abstract" class="section introductory">

## Abstract

The Semantic Sensor Network (SSN) ontology is an ontology for describing sensors and their observations, the involved procedures, the studied features of interest, the samples used to do so, and the observed properties, as well as actuators. SSN follows a horizontal and vertical modularization architecture by including a lightweight but self-contained core ontology called SOSA (Sensor, Observation, Sample, and Actuator) for its elementary classes and properties. With their different scope and different degrees of axiomatization, SSN and SOSA are able to support a wide range of applications and use cases, including satellite imagery, large-scale scientific monitoring, industrial and household infrastructures, social sensing, citizen science, observation-driven ontology engineering, and the Web of Things. Both ontologies are described below, and examples of their usage are given.

The namespace for SSN terms is http://www.w3.org/ns/ssn/.  
The namespace for SOSA terms is http://www.w3.org/ns/sosa/.

The suggested prefix for the SSN namespace is ssn.  
The suggested prefix for the SOSA namespace is sosa.

The SSN ontology is available at [http://www.w3.org/ns/ssn/](https://www.w3.org/ns/ssn/).  
The SOSA ontology is available at [http://www.w3.org/ns/sosa/](https://www.w3.org/ns/sosa/).

</div>

<div id="sotd" class="section introductory">

## Status of This Document

Status update (December 2017): The following links were targeting wrong resources and have been fixed in-place: the link to the ontology graph in [section 5.1](#System-capabilities), the link to the DUL namespace in [section 6.1.1](#DUL_Alignment-namespaces), the link to the SOSA to PROV alignment in [section 6.5.1](#PROV_Alignment_ns), and the link to the graph corresponding to the example in [appendix B.11](#ip68-smart-sensor). Additional editorial errors noted in the [errata](https://www.w3.org/2017/10/vocab-ssn-errata.html) document.

*This section describes the status of this document at the time of its publication. Other documents may supersede this document. A list of current W3C publications and the latest revision of this technical report can be found in the [W3C technical reports index](https://www.w3.org/TR/) at https://www.w3.org/TR/.*

**For OGC -** this document was prepared by the Spatial Data on the Web Working Group ([SDWWG](http://www.opengeospatial.org/projects/groups/sdwwg)) — a joint W3C-OGC project (see [charter](https://www.w3.org/2015/spatial/charter)). The document is prepared following W3C conventions. At the time of publication, this document was in the approval process for the OGC Full standards track and thus its status in the OGC will be indicated in [Discussion Papers](http://www.opengeospatial.org/docs/discussion-papers) or [OGC Standards](http://www.opengeospatial.org/docs/is) on the OGC website. Recipients of this document are invited to submit, with their comments, notification of any relevant patent rights of which they are aware and to provide supporting documentation.

This document was published by the [Spatial Data on the Web Working Group](https://www.w3.org/2015/spatial/) as a Recommendation. Comments regarding this document are welcome. Please send them to the [GitHub repository](https://github.com/w3c/sdw/issues). An [archive of the mailing list](https://lists.w3.org/Archives/Public/public-sdw-comments/) is also available.

Please see the Working Group's [implementation report](%20https://w3c.github.io/sdw/ssn-usage/).

This document has been reviewed by W3C Members, by software developers, and by other W3C groups and interested parties, and is endorsed by the Director as a W3C Recommendation. It is a stable document and may be used as reference material or cited from another document. W3C's role in making the Recommendation is to draw attention to the specification and to promote its widespread deployment. This enhances the functionality and interoperability of the Web.

This document was produced by a group operating under the [W3C Patent Policy](https://www.w3.org/Consortium/Patent-Policy/). W3C maintains a [public list of any patent disclosures](https://www.w3.org/2004/01/pp-impl/75471/status) made in connection with the deliverables of the group; that page also includes instructions for disclosing a patent. An individual who has actual knowledge of a patent which the individual believes contains [Essential Claim(s)](https://www.w3.org/Consortium/Patent-Policy/#def-essential) must disclose the information in accordance with [section 6 of the W3C Patent Policy](https://www.w3.org/Consortium/Patent-Policy/#sec-Disclosure).

This document is governed by the [1 March 2017 W3C Process Document](https://www.w3.org/2017/Process-20170301/).

</div>

## Table of Contents

1.  [1. Introduction](#intro)
2.  [2. Modularization](#Modularization)
3.  [3. Origins of SSN and SOSA](#Developments)
4.  [4. Axiomatization](#Axiomatization)
    1.  [4.1 Namespaces](#namespaces)
    2.  [4.2 Overview of Classes and Properties](#overview-of-classes-and-properties)
    3.  [4.3 Observations](#Observations)
        1.  [4.3.1 Overview and examples](#Observations-overview)
        2.  [4.3.2 Specification](#Observations-specification)
            1.  [4.3.2.1 sosa:ObservableProperty](#SOSAObservableProperty)
            2.  [4.3.2.2 sosa:Observation](#SOSAObservation)
            3.  [4.3.2.3 sosa:observedProperty](#SOSAobservedProperty)
            4.  [4.3.2.4 sosa:phenomenonTime](#SOSAphenomenonTime)
            5.  [4.3.2.5 sosa:Sensor](#SOSASensor)
            6.  [4.3.2.6 sosa:observes](#SOSAobserves)
            7.  [4.3.2.7 sosa:isObservedBy](#SOSAisObservedBy)
            8.  [4.3.2.8 sosa:madeObservation](#SOSAmadeObservation)
            9.  [4.3.2.9 sosa:madeBySensor](#SOSAmadeBySensor)
            10. [4.3.2.10 ssn:Stimulus](#SSNStimulus)
            11. [4.3.2.11 ssn:isProxyFor](#SSNisProxyFor)
            12. [4.3.2.12 ssn:wasOriginatedBy](#SSNwasOriginatedBy)
            13. [4.3.2.13 ssn:detects](#SSNdetects)
    4.  [4.4 Actuations](#Actuations)
        1.  [4.4.1 Overview and examples](#Actuations-overview)
        2.  [4.4.2 Specification](#Actuations-specification)
            1.  [4.4.2.1 sosa:ActuatableProperty](#SOSAActuatableProperty)
            2.  [4.4.2.2 sosa:Actuation](#SOSAActuation)
            3.  [4.4.2.3 sosa:actsOnProperty](#SOSAactsOnProperty)
            4.  [4.4.2.4 sosa:isActedOnBy](#SOSAisActedOnBy)
            5.  [4.4.2.5 sosa:Actuator](#SOSAActuator)
            6.  [4.4.2.6 sosa:madeActuation](#SOSAmadeActuation)
            7.  [4.4.2.7 sosa:madeByActuator](#SOSAmadeByActuator)
    5.  [4.5 Samplings](#Sampling)
        1.  [4.5.1 Overview and examples](#Sampling-overview)
        2.  [4.5.2 Specification](#Sampling-specification)
            1.  [4.5.2.1 sosa:Sample](#SOSASample)
            2.  [4.5.2.2 sosa:hasSample](#SOSAhasSample)
            3.  [4.5.2.3 sosa:isSampleOf](#SOSAisSampleOf)
            4.  [4.5.2.4 sosa:Sampling](#SOSASampling)
            5.  [4.5.2.5 sosa:Sampler](#SOSASampler)
            6.  [4.5.2.6 sosa:madeSampling](#SOSAmadeSampling)
            7.  [4.5.2.7 sosa:madeBySampler](#SOSAmadeBySampler)
    6.  [4.6 Features of Interest and Properties](#Features-of-Interest-and-Properties)
        1.  [4.6.1 Overview and examples](#Features-of-Interest-and-Properties-overview)
        2.  [4.6.2 Specification](#Features-of-Interest-and-Properties-specification)
            1.  [4.6.2.1 sosa:FeatureOfInterest](#SOSAFeatureOfInterest)
            2.  [4.6.2.2 sosa:hasFeatureOfInterest](#SOSAhasFeatureOfInterest)
            3.  [4.6.2.3 sosa:isFeatureOfInterestOf](#SOSAisFeatureOfInterestOf)
            4.  [4.6.2.4 ssn:Property](#SSNProperty)
            5.  [4.6.2.5 ssn:hasProperty](#SSNhasProperty)
            6.  [4.6.2.6 ssn:isPropertyOf](#SSNisPropertyOf)
            7.  [4.6.2.7 ssn:forProperty](#SSNforProperty)
    7.  [4.7 Results](#Results)
        1.  [4.7.1 Overview and examples](#Results-overview)
        2.  [4.7.2 Specification](#Results-specification)
            1.  [4.7.2.1 sosa:Result](#SOSAResult)
            2.  [4.7.2.2 sosa:hasResult](#SOSAhasResult)
            3.  [4.7.2.3 sosa:isResultOf](#SOSAisResultOf)
            4.  [4.7.2.4 sosa:hasSimpleResult](#SOSAhasSimpleResult)
            5.  [4.7.2.5 sosa:resultTime](#SOSAresultTime)
    8.  [4.8 Procedures](#Procedures)
        1.  [4.8.1 Overview and examples](#Procedures-overview)
        2.  [4.8.2 Specification](#Procedures-specification)
            1.  [4.8.2.1 sosa:Procedure](#SOSAProcedure)
            2.  [4.8.2.2 sosa:usedProcedure](#SOSAusedProcedure)
            3.  [4.8.2.3 ssn:implements](#SSNimplements)
            4.  [4.8.2.4 ssn:implementedBy](#SSNimplementedBy)
            5.  [4.8.2.5 ssn:hasInput](#SSNhasInput)
            6.  [4.8.2.6 ssn:Input](#SSNInput)
            7.  [4.8.2.7 ssn:hasOutput](#SSNhasOutput)
            8.  [4.8.2.8 ssn:Output](#SSNOutput)
    9.  [4.9 Systems and their Deployment](#Systems-and-their-Deployment)
        1.  [4.9.1 Overview and examples](#Systems-and-their-Deployment-overview)
        2.  [4.9.2 Specification](#Systems-and-their-Deployment-specification)
            1.  [4.9.2.1 sosa:Platform](#SOSAPlatform)
            2.  [4.9.2.2 sosa:hosts](#SOSAhosts)
            3.  [4.9.2.3 sosa:isHostedBy](#SOSAisHostedBy)
            4.  [4.9.2.4 ssn:System](#SSNSystem)
            5.  [4.9.2.5 ssn:hasSubSystem](#SSNhasSubSystem)
            6.  [4.9.2.6 ssn:Deployment](#SSNDeployment)
            7.  [4.9.2.7 ssn:deployedSystem](#SSNdeployedSystem)
            8.  [4.9.2.8 ssn:hasDeployment](#SSNhasDeployment)
            9.  [4.9.2.9 ssn:deployedOnPlatform](#SSNdeployedOnPlatform)
            10. [4.9.2.10 ssn:inDeployment](#SSNinDeployment)
5.  [5. Horizontal Segmentation](#HorizontalSegmentation)
    1.  [5.1 System Capabilities Module](#System-capabilities)
        1.  [5.1.1 Overview and examples](#overview-and-examples)
        2.  [5.1.2 Specification](#specification)
            1.  [5.1.2.1 ssn:System](#ssn-system)
            2.  [5.1.2.2 ssn-system:inCondition](#SSNSYSTEMinCondition)
            3.  [5.1.2.3 ssn-system:Condition](#SSNSYSTEMCondition)
            4.  [5.1.2.4 ssn-system:hasSystemCapability](#SSNSYSTEMhasSystemCapability)
            5.  [5.1.2.5 ssn-system:SystemCapability](#SSNSYSTEMSystemCapability)
            6.  [5.1.2.6 ssn-system:hasSystemProperty](#SSNSYSTEMhasSystemProperty)
            7.  [5.1.2.7 ssn-system:SystemProperty](#SSNSYSTEMSystemProperty)
            8.  [5.1.2.8 ssn-system:MeasurementRange](#SSNSYSTEMMeasurementRange)
            9.  [5.1.2.9 ssn-system:ActuationRange](#SSNSYSTEMActuationRange)
            10. [5.1.2.10 ssn-system:Accuracy](#SSNSYSTEMAccuracy)
            11. [5.1.2.11 ssn-system:DetectionLimit](#SSNSYSTEMDetectionLimit)
            12. [5.1.2.12 ssn-system:Drift](#SSNSYSTEMDrift)
            13. [5.1.2.13 ssn-system:Frequency](#SSNSYSTEMFrequency)
            14. [5.1.2.14 ssn-system:Latency](#SSNSYSTEMLatency)
            15. [5.1.2.15 ssn-system:Precision](#SSNSYSTEMPrecision)
            16. [5.1.2.16 ssn-system:Resolution](#SSNSYSTEMResolution)
            17. [5.1.2.17 ssn-system:ResponseTime](#SSNSYSTEMResponseTime)
            18. [5.1.2.18 ssn-system:Selectivity](#SSNSYSTEMSelectivity)
            19. [5.1.2.19 ssn-system:Sensitivity](#SSNSYSTEMSensitivity)
            20. [5.1.2.20 ssn-system:hasOperatingRange](#SSNSYSTEMhasOperatingRange)
            21. [5.1.2.21 ssn-system:OperatingRange](#SSNSYSTEMOperatingRange)
            22. [5.1.2.22 ssn-system:hasOperatingProperty](#SSNSYSTEMhasOperatingProperty)
            23. [5.1.2.23 ssn-system:OperatingProperty](#SSNSYSTEMOperatingProperty)
            24. [5.1.2.24 ssn-system:MaintenanceSchedule](#SSNSYSTEMMaintenanceSchedule)
            25. [5.1.2.25 ssn-system:OperatingPowerRange](#SSNSYSTEMOperatingPowerRange)
            26. [5.1.2.26 ssn-system:hasSurvivalRange](#SSNSYSTEMhasSurvivalRange)
            27. [5.1.2.27 ssn-system:SurvivalRange](#SSNSYSTEMSurvivalRange)
            28. [5.1.2.28 ssn-system:hasSurvivalProperty](#SSNSYSTEMhasSurvivalProperty)
            29. [5.1.2.29 ssn-system:SurvivalProperty](#SSNSYSTEMSurvivalProperty)
            30. [5.1.2.30 ssn-system:SystemLifetime](#SSNSYSTEMSystemLifetime)
            31. [5.1.2.31 ssn-system:BatteryLifetime](#SSNSYSTEMBatteryLifetime)
            32. [5.1.2.32 ssn-system:qualityOfObservation](#SSNSYSTEMqualityOfObservation)
    2.  [5.2 Sample Relations Module](#Sample_Relations)
        1.  [5.2.1 Sample Relationships Specification](#SAMPglance)
            1.  [5.2.1.1 sampling:RelationshipNature](#SAMPRelationshipNature)
            2.  [5.2.1.2 sampling:SampleRelationship](#SAMPSampleRelationship)
            3.  [5.2.1.3 sampling:hasSampleRelationship](#SAMPhasSampleRelationship)
            4.  [5.2.1.4 sampling:natureOfRelationship](#SAMPnatureOfRelationship)
            5.  [5.2.1.5 sampling:relatedSample](#SAMPrelatedSample)
6.  [6. Vertical Segmentation](#VerticalSegmentation)
    1.  [6.1 Dolce-Ultralite Alignment Module](#DUL_Alignment)
        1.  [6.1.1 Namespaces](#DUL_Alignment-namespaces)
        2.  [6.1.2 Class Alignments](#DUL-Classes-Alignment)
        3.  [6.1.3 Property Alignments](#DUL_Alignment_property)
    2.  [6.2 SSNX Alignment Module](#SSNX_Alignment)
        1.  [6.2.1 Namespaces](#SSNX)
        2.  [6.2.2 Class Alignments](#SSNX-Classes-Alignment)
        3.  [6.2.3 Property Alignments](#SSNX_Alignment_property)
    3.  [6.3 O&M Alignment Module](#OM_Alignment)
        1.  [6.3.1 Identifying the UML elements](#OM_Alignment_UML_URI)
        2.  [6.3.2 Namespaces](#OM_Alignment_ns)
        3.  [6.3.3 Utility Classes](#OM_Alignment_utility)
        4.  [6.3.4 Class Alignments](#OM_Alignment_class)
        5.  [6.3.5 Property Alignments](#OM_Alignment_property)
    4.  [6.4 OBOE Alignment Module](#OBOE_Alignment)
        1.  [6.4.1 Namespaces](#OBOE_Alignment_ns)
        2.  [6.4.2 Class Alignments](#OBOE_Alignment_class)
        3.  [6.4.3 Property Alignments](#OBOE_Alignment_property)
    5.  [6.5 PROV Alignment Module](#PROV_Alignment)
        1.  [6.5.1 Namespaces](#PROV_Alignment_ns)
        2.  [6.5.2 Class Alignments](#PROV_Alignment_class)
        3.  [6.5.3 Property Alignments](#PROV_Alignment_property)
7.  [7. Common Modeling Questions](#common-modeling-questions)
    1.  [7.1 Location](#location)
    2.  [7.2 Forecasts](#forecasts)
    3.  [7.3 Quantity Values and Unit of Measures](#quantity-values-and-unit-of-measures)
    4.  [7.4 Generic or Specific Instances of ssn:Property](#SSNProperty-instances)
    5.  [7.5 Generic or Specific Instances of ssn:System](#SSNSystem-instances)
8.  [A. Wide review](#wide-review)
9.  [B. Complete Examples](#examples)
    1.  [B.1 iPhone Barometer](#iphone_barometer-sosa)
    2.  [B.2 Coal Oil Point Reserve](#coil_oil_plant-sosa)
    3.  [B.3 apartment 134](#apartment-134)
    4.  [B.4 Tree height measurement](#tree-height)
    5.  [B.5 Seismographs](#seismograph)
    6.  [B.6 Number of sunspots](#sunspots)
    7.  [B.7 Wind sensor spinning cups](#spinning-cups)
    8.  [B.8 Ice Core](#ice-core)
    9.  [B.9 DHT22 Description](#dht22-description)
    10. [B.10 DHT22 Deployment](#dht22-deployment)
    11. [B.11 IP68 Smart Sensor](#ip68-smart-sensor)
    12. [B.12 Examples from O&M](#omxml-examples)
10. [C. Acknowledgments](#acknowledgments)
11. [D. Change History](#changes)
12. [E. References](#references)
    1.  [E.1 Normative references](#normative-references)
    2.  [E.2 Informative references](#informative-references)

<div id="intro" class="section informative">

## 1. Introduction

*This section is non-normative.*

Sensors are a major source of data available on the Web today. While sensor data may be published as mere values, searching, reusing, integrating, and interpreting these data requires more than just the observation results. Of equal importance for the proper interpretation of these values is information about the studied feature of interest, such as a river, the observed property, such as flow velocity, the utilized sampling strategy, such as the specific locations and times at which the velocity was measured, and a variety of other information. OGC's Sensor Web Enablement standards \[ [OandM](#bib-OandM)\], \[[SensorML](#bib-SensorML)\] provide a means to annotate sensors and their observations. However, these standards are not integrated and aligned with W3C Semantic Web technologies and Linked Data in particular, which are key drivers for creating and maintaining a global and densely interconnected graph of data. With the rise of the Web of Things and smart cities and homes more generally, actuators and the data they produce also become first-class citizens of the Web. Given their close relation to sensors, observations, procedures, and features of interest, it is desirable to provide a common ontology that also includes actuators and actuation. Finally, with the increasing diversity of data and data providers, definitions such as those for sensors need to be broadened, e.g., to include social sensing. The following specifications introduce the new Semantic Sensor Network (SSN) and Sensor, Observation, Sample, and Actuator (SOSA) ontologies that are set out to provide flexible but coherent perspectives for representing the entities, relations, and activities involved in sensing, sampling, and actuation. SOSA provides a lightweight core for SSN and aims at broadening the target audience and application areas that can make use of Semantic Web ontologies. At the same time, SOSA acts as minimal interoperability fall-back level, i.e., it defines those common classes and properties for which data can be safely exchanged across all uses of SSN, its modules, and SOSA.

</div>

<div id="Modularization" class="section informative">

## 2. Modularization

*This section is non-normative.*

Practitioners using the original Semantic Sensor Network Ontology as defined in the *W3C Semantic Sensor Network Incubator Group* \[[SSNO](#bib-SSNO)\] have identified a major issue in its complexity, partly due to the layering underneath the Dolce-UltraLite (DUL) upper level ontology. In response to this, the new Semantic Sensor Network (SSN) ontology offers several ontology subsets that are distinguished mainly through their ontological commitments. This section explains the rationale and method for modularizing SSN, i.e., offering several distinct ontologies that are similar in their domain of discourse, but with different ontological commitments, suitable to several use cases and target audiences. For example, SOSA is intended to provide Schema.org-style semantic enrichment capabilities for data repositories managed by an audience broader than typical ontology engineers, while still ensuring interoperability with SSN-based repositories.

Ontology modularization is a common method used in ontology engineering to segment an ontology into smaller parts. In general, ontology modularization aims at providing users of ontologies with the knowledge they require, reducing the scope as much as possible to what is strictly necessary in a given use case. Two main categories of ontology modularization can be distinguished.

The first category comprises those approaches that focus on the composition of existing ontologies by means of integrating and mapping ontologies, most commonly through `owl:import` statements. OWL import has a direction from a dependent ontology to a dependency ontology. Although import is transitive, knowledge is propagated in only one direction. The importing ontology assumes all the meaning of the imported terms used, by including all axioms relevant to the meaning of these terms. However, the imported ontology does not capture any of the semantics of the importing ontology.

The second category comprises of mapping approaches that aim to partition and extract parts of ontologies as modules. These mapping approaches are not necessarily directional, but most approaches of ontology extraction rely on the directionality of the imported modules. The main feature of an ontology module under the second category is that it is self-contained, i.e., the module captures the meaning of the imported terms used by including all axioms relevant to the meaning of these terms. This means, that the result of certain reasoning tasks such as subsumption or query answering within a single module should be possible and result in the same answers without the need to access other modules of the ontology.

Our modularization uses the first approach by composing the ontology into several modules that use `owl:import` statements, whereby we distinguish two methods depending on the directionality of the segmentation: a vertical segmentation and a horizontal segmentation.


## Vertical Segmentation

Vertical modules build upon each other, i.e., they directionally `owl:import` lower level modules. Lower level modules are independent of their higher level modules and logically consistent on their own.

For example, the *Dolce-UltraLite Alignment Module* imports the *SSN Ontology* which itself imports the *SOSA Ontology*. However, in reverse, neither *SOSA* nor *SSN* import the *Dolce-UltraLite Alignment Module*. In fact, *SOSA* as the core, does not import any other ontologies, which makes it truly independent of vertical modules that add more expressivity and further ontological commitments to the lightweight semantics of *SOSA*.

Note that higher level here is not to be confused with upper level ontologies. Upper level ontologies are general knowledge ontologies that can be directionally imported in many domains, whereas our definition of higher level ontologies here refers to an ontology that extends one or several ontology modules to capture a larger part of a knowledge domain and/or combine knowledge domains.

## Horizontal Segmentation

Modules that are horizontally layered may depend on each other, i.e., they may rely on the directional import of another horizontal module. Only one horizontal module that is dependent on the SSN ontology is presented in this specification, the *Sample Relations Module*. Other ontologies that add domain-specific terms to SSN, but require the import of SSN, can be considered horizontal modules.

</div>

<div id="Developments" class="section informative">

## 3. Origins of SSN and SOSA

*This section is non-normative.*

Here we briefly review the origins of SSN and SOSA, namely the initial SSN version published by the *W3C Semantic Sensor Network Incubator Group* \[[SSNO](#bib-SSNO)\] and work on Sensor Web Enablement by the OGC. We also highlight the most substantial changes made since the initial release of the SSN ontology.

Starting in 2002, the OGC's Sensor Web Enablement initiative has developed a generic framework for delivering sensor data, dealing with remote-sensing, moving platforms, and in-situ monitoring and sensing. The Sensor Observation Service defines a standard query interface for sensor and observation data, following the pattern established by OGC for their Web Services. The returned XML data conforms with the Sensor Model Language \[[SensorML](#bib-SensorML)\] and OMXML \[[OMXML](#bib-OMXML)\], whereby the latter implements Observations and Measurements \[[OandM](#bib-OandM)\].

SensorML and O&M are complementary viewpoints. SensorML is 'provider-centric' and encodes details of the sensor along with raw observation data. SensorML is self-contained and highly flexible. This makes life easy for data producers but is demanding on consumers. SensorML provides extensive support for serialization of numeric data arrays and is particularly optimized for data that includes multiple parallel streams that must be processed together. For example, the data collected by cameras on airborne vehicles must be geo-referenced based on the instantaneous position of the platform and orientation of the camera. In contrast, O&M was designed to be more 'user-centric' with the target of the observation and the observed property as first-class objects. O&M works at a higher semantic level than SensorML, but only provides abstract classes for sensors, features of interest and observable properties, expecting the details to be provided by specific applications and domains. O&M also provided a model for sampling, since almost all scientific observations are made on a subset of, or proxy for, the ultimate feature of interest.

The initial *W3C Semantic Sensor Network Incubator Group* ontology (SSN) was built around an ontology design pattern called the *Stimulus Sensor Observation* (SSO) pattern \[[SSO-Pattern](#bib-SSO-Pattern)\]. The SSO was developed as a minimal and common ground for heavy-weight ontologies for the use on the Semantic Sensor Web as well as to explicitly address the need for light-weight semantics requested by the Linked Data community. The SSO was also aligned to the *Dolce-Ultralite* upper ontology (DUL).

The new SSN described in this document is based on a revised and expanded version of this pattern, namely the *Sensor, Observation, Sample, and Actuator* (SOSA) ontology. Similar to the original SSO, SOSA acts as a central building block for the SSN but puts more emphasis on light-weight use and the ability to be used standalone. The axiomatization also changed to provide an experience more related to Schema.org. Notable differences include the usage of the Schema.org `domainIncludes` and `rangeIncludes` annotation properties that provide an informal semantics compared to the inferential semantics of their OWL 2 counterparts. In line with the changes implemented for the new SSN, SOSA also drops the direct DUL alignment although an optional alignment can be achieved via the SSN-DUL alignment provided in [Section 6.1](#DUL_Alignment). SOSA is also more explicit than SSO in its support for virtual and human sensor. Finally, and most notably, SOSA extends SSO's original scope beyond sensors and their observations by including classes and properties for actuators and sampling. SOSA also distinguishes between `phenomenonTime` and `resultTime`.

Drawing on considerable implementation and application experience with SSN and sensor and observation ontologies more broadly, the new SSN and SOSA ontologies presented here are set out to address changes in scope and audience, shortcomings of the initial work, as well as new technical developments. The list below highlights the most important (but by far not exclusive) updates.

-   **Addressing changes in scope and audience**
    -   The initial SSN was developed with ontology engineers in mind as the primary audience. Due to the widespread adoption of SSN, the increasing role of citizen science, the strong focus on lightweight vocabularies by the Linked Data community, and vocabularies such as Schema.org, the ontology was streamlined. SOSA is added as a core, and is also useful as a standalone ontology targeting Web developers, citizen science, lightweight Linked Data publishing, resource-constraint IoT devices, data intensive applications (with the possibility of using lightweight reasoning), and so on. The new SSN introduces additional classes and relations on top of SOSA to model the capabilities of sensors and actuators, the compositionality of systems, and so forth to suit more complex needs or cases in which more provenance data is required, e.g., to improve reproducibility.
    -   Almost all scientific observations make heavy use of sampling strategies, and, therefore, the Sampling, Sampler, and Sample classes, as well as their corresponding properties, have been added to SOSA and SSN.
    -   Due to the increasing importance of the Web of Things and smart instrumentation and environments more generally, the classes Actuator and Actuation have been added to SOSA and SSN.
-   **Addressing shortcomings of the initial SSN**
    -   The new SSN streamlines the relations (and need for) the old Device, Platform, and Systems classes.
    -   The old SSN was perceived as too heavyweight (on its axiomatization) and too dependent on OWL reasoning by some users. To strike a balance, DL expressivity of the new lightweight SOSA ontology is ALI(D) which is efficiently supported by modern triple stores, while the new SSN is ALRIN(D). In contrast, the old SSN is SRIQ.
    -   The SSN previously imported DUL and many SSN terms inherited from DUL terms. Due to frequent user requests, this has been redesigned so that SSN (and SOSA) can be used entirely independently of DUL if desired. Some of the alignments with DUL have been reconsidered. Those parts of SSN that use DUL terms have been separated into the [SSN Alignment with DUL ontology.](https://www.w3.org/ns/ssn/dul) This alignment and therefore the role of DUL in SSN have been declared non-normative.
    -   The definitions for many classes and properties have changed slightly to improve explanation or to correct minor errors. Examples have been separated from the main definitions.
    -   The initial SSN has been criticized for its partially inconsistent handling of virtual sensors (including software and simulations) and related classes and properties. The new SSN and SOSA address this issue by allowing all major classes to be virtual, and to better support humans and other animals as agents.
    -   The notion of Procedure (formerly Plan) has been clarified to describe a workflow, protocol, plan, algorithm, or computational method specifying how to make an Observation, create a Sample, or make a change to the state of the world via an Actuator.
    -   The Observation class in the initial SSN was conceptualized as a subclass of the DUL Situation class. To improve alignment with O&M and user expectations, as well as to follow a consistent modeling strategy for observations, sampling, and actuation, the Observation class defined in SOSA and the new SSN are now conceptualized as activities.
-   **Addressing technical developments**
    -   The initial SSN used local/guarded domain and range restrictions. The lightweight SOSA ontology uses an even more restrained axiomatization to foster wide reuse and adaptation among an audience that is not necessarily familiar with OWL. SOSA makes use of the `domainIncludes` and `rangeIncludes` annotation properties defined in Schema.org. These had not been available before.
    -   Given the increased interest in using Semantic Web technologies directly on the level of individual sensors, actuators, or platforms, SOSA's axiomatization does not use many of the more complex language elements introduced by SSN.

</div>

<div id="Axiomatization" class="section normative">

## 4. Axiomatization

This section introduces the specifications for SOSA and SSN.

<div id="namespaces" class="section">

### 4.1 Namespaces

The namespace for SSN terms is http://www.w3.org/ns/ssn/.  
The namespace for SOSA terms is http://www.w3.org/ns/sosa/.

The suggested prefix for the SSN namespace is ssn.  
The suggested prefix for the SOSA namespace is sosa.

The SSN ontology is available at [http://www.w3.org/ns/ssn/](https://www.w3.org/ns/ssn/).  
The SOSA ontology is available at [http://www.w3.org/ns/sosa/](https://www.w3.org/ns/sosa/).

</div>

<div id="overview-of-classes-and-properties" class="section informative">

### 4.2 Overview of Classes and Properties

*This section is non-normative.*

<div id="index-of-classes-and-properties">

<div class="azlist">

Classes: [sosa:ActuatableProperty](#SOSAActuatableProperty) , [sosa:Actuation](#SOSAActuation) , [sosa:Actuator](#SOSAActuator) , [ssn:Deployment](#SSNDeployment) , [sosa:FeatureOfInterest](#SOSAFeatureOfInterest) , [ssn:Input](#SSNInput) , [sosa:ObservableProperty](#SOSAObservableProperty) , [sosa:Observation](#SOSAObservation) , [ssn:Output](#SSNOutput) , [sosa:Platform](#SOSAPlatform) , [ssn:Property](#SSNProperty) , [sosa:Procedure](#SOSAProcedure) , [sosa:Result](#SOSAResult) , [sosa:Sample](#SOSASample) , [sosa:Sampler](#SOSASampler) , [sosa:Sampling](#SOSASampling) , [sosa:Sensor](#SOSASensor) , [ssn:Stimulus](#SSNStimulus) , [ssn:System](#SSNSystem)

<div class="buttonpanel">

\[[Show all SOSA and SSN terms](#)\] \[[Show only core SOSA terms](#)\]

</div>

</div>

<div class="azlist">

Object Properties: [sosa:actsOnProperty](#SOSAactsOnProperty) , [sosa:madeByActuator](#SOSAmadeByActuator) , [ssn:deployedOnPlatform](#SSNdeployedOnPlatform) , [ssn:deployedSystem](#SSNdeployedSystem) , [ssn:detects](#SSNdetects) , [ssn:forProperty](#SSNforProperty) , [ssn:hasDeployment](#SSNhasDeployment) , [sosa:hasFeatureOfInterest](#SOSAhasFeatureOfInterest) , [ssn:hasInput](#SSNhasInput) , [ssn:hasOutput](#SSNhasOutput) , [ssn:hasProperty](#SSNhasProperty) , [sosa:hasResult](#SOSAhasResult) , [sosa:hasSample](#SOSAhasSample) , [ssn:hasSubSystem](#SSNhasSubSystem) , [sosa:hosts](#SOSAhosts) , [ssn:implementedBy](#SSNimplementedBy) , [ssn:implements](#SSNimplements) , [ssn:inDeployment](#SSNinDeployment) , [sosa:isActedOnBy](#SOSAisActedOnBy) , [sosa:isFeatureOfInterestOf](#SOSAisFeatureOfInterestOf) , [sosa:isHostedBy](#SOSAisHostedBy) , [sosa:isObservedBy](#SOSAisObservedBy) , [ssn:isPropertyOf](#SSNisPropertyOf) , [ssn:isProxyFor](#SSNisProxyFor) , [sosa:isResultOf](#SOSAisResultOf) , [sosa:isSampleOf](#SOSAisSampleOf) , [sosa:madeActuation](#SOSAmadeActuation) , [sosa:madeBySampler](#SOSAmadeBySampler) , [sosa:madeBySensor](#SOSAmadeBySensor) , [sosa:madeObservation](#SOSAmadeObservation) , [sosa:madeSampling](#SOSAmadeSampling) , [sosa:observedProperty](#SOSAobservedProperty) , [sosa:observes](#SOSAobserves) , [sosa:phenomenonTime](#SOSAphenomenonTime) , [sosa:usedProcedure](#SOSAusedProcedure) , [ssn:wasOriginatedBy](#SSNwasOriginatedBy)

<div class="buttonpanel">

\[[Show all SOSA and SSN terms](#)\] \[[Show only core SOSA terms](#)\]

</div>

</div>

<div class="azlist">

Datatype Properties: [sosa:hasSimpleResult](#SOSAhasSimpleResult) , [sosa:resultTime](#SOSAresultTime)

</div>

</div>

Several conceptual modules have been defined to cover key sensor, actuation and sampling concepts. The different conceptual modules of SOSA/SSN can be seen in the following figure.


An overview of the main classes and properties inside the ontology modules can be seen in the following figures, from the perspectives of Observation, Actuation and Sampling. In the figures, and in the rest of the document, SOSA-related components and restrictions are shown in green, while SSN-only components are shown in blue.







</div>

<div id="Observations" class="section">

### 4.3 Observations

<div id="Observations-overview" class="section informative">

#### 4.3.1 Overview and examples

*This section is non-normative.*

The following figure provides an overview of the core classes and properties that are specifically related to modeling Observations. SOSA axioms are shown in green, while SSN-only axioms are shown in blue.

<div class="buttonpanel" style="justify-content: center;">

\[[Show all SOSA and SSN terms](#Observations)\] \[[Show only core SOSA terms](#Observations)\]

</div>

<div>



</div>

The following examples illustrate how the terms related to Observation can be used:

-   [iPhone Barometer](#iphone_barometer-sosa)
-   [Coal Oil Point Reserve](#coil_oil_plant-sosa)
-   [Apartment 134](#apartment-134)
-   [Tree height measurement](#tree-height)
-   [Number of sunspots](#sunspots)
-   [Seismographs](#seismograph)
-   [Wind sensor spinning cups](#spinning-cups)
-   [IP68 Smart Sensor](#ip68-smart-sensor)

</div>

<div id="Observations-specification" class="section">

#### 4.3.2 Specification

This section introduces the following classes and properties:

<div class="azlist">

[sosa:ObservableProperty](#SOSAObservableProperty), [sosa:Observation](#SOSAObservation), [sosa:observedProperty](#SOSAobservedProperty), [sosa:phenomenonTime](#SOSAphenomenonTime), [sosa:Sensor](#SOSASensor), [sosa:observes](#SOSAobserves), [sosa:isObservedBy](#SOSAisObservedBy), [sosa:madeObservation](#SOSAmadeObservation), [sosa:madeBySensor](#SOSAmadeBySensor), [ssn:Stimulus](#SSNStimulus), [ssn:isProxyFor](#SSNisProxyFor), [ssn:wasOriginatedBy](#SSNwasOriginatedBy), [ssn:detects](#SSNdetects)

<div class="buttonpanel">

\[[Show all SOSA and SSN terms](#)\] \[[Show only core SOSA terms](#)\]

</div>

</div>

<div id="SOSAObservableProperty" class="section specterm sosa" about="sosa:ObservableProperty" typeof="owl:Class rdfs:Class">

##### 4.3.2.1 [sosa:ObservableProperty](#SOSAObservableProperty)

**IRI:** http://www.w3.org/ns/sosa/ObservableProperty

**a OWL Class**

*Observable Property* - An observable quality (property, characteristic) of a [`FeatureOfInterest`](#SOSAFeatureOfInterest).

| Example | The height of a tree, the depth of a water body, or the temperature of a surface are examples of observable properties, while the value of a classic car is not (directly) observable but asserted. |
| --- | --- |
| Sub class of | ssn:Property |
| Restrictions | sosa:isObservedBy ONLY sosa:Sensor；inverse Of sosa:observedProperty ONLY sosa:Observation；inverse Of ssn:isProxyFor ONLY ssn:Stimulus |
| is Defined By | http://www.w3.org/ns/sosa/ |

<div class="buttonpanel">

\[[Show additional SSN axioms](#)\] \[[Hide additional SSN axioms](#)\] \[[Back to module overview and examples](#Observations)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SOSAObservation" class="section specterm sosa" about="sosa:Observation" typeof="owl:Class rdfs:Class">

##### 4.3.2.2 [sosa:Observation](#SOSAObservation)

**IRI:** http://www.w3.org/ns/sosa/Observation

**a OWL Class**

*Observation* - Act of carrying out an (Observation) [`Procedure`](#SOSAProcedure) to estimate or calculate a value of a property of a [`FeatureOfInterest`](#SOSAFeatureOfInterest). Links to a [`Sensor`](#SOSASensor) to describe what made the [`Observation`](#SOSAObservation) and how; links to an [`ObservableProperty`](#SOSAObservableProperty) to describe what the result is an estimate of, and to a [`FeatureOfInterest`](#SOSAFeatureOfInterest) to detail what that property was associated with.  

| Example | The activity of estimating the intensity of an Earthquake using the Mercalli intensity scale is an Observation as is measuring the moment magnitude, i.e., the energy released by said earthquake. |
| --- | --- |
| Restrictions | sosa:madeBySensor EXACTLY 1；sosa:madeBySensor ONLY sosa:Sensor；sosa:usedProcedure ONLY sosa:Procedure；sosa:hasFeatureOfInterest EXACTLY 1；sosa:hasFeatureOfInterest ONLY sosa:FeatureOfInterest；sosa:observedProperty EXACTLY 1；sosa:observedProperty ONLY sosa:ObservableProperty；ssn:wasOriginatedBy EXACTLY 1；ssn:wasOriginatedBy ONLY ssn:Stimulus；sosa:phenomenonTime EXACTLY 1；sosa:hasResult MIN 1；sosa:hasResult ONLY sosa:Result；sosa:resultTime EXACTLY 1 |

<div class="buttonpanel">

\[[Show additional SSN axioms](#)\] \[[Hide additional SSN axioms](#)\] \[[Back to module overview and examples](#Observations)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SOSAobservedProperty" class="section specterm sosa" about="sosa:observedProperty" typeof="owl:ObjectProperty">

##### 4.3.2.3 [sosa:observedProperty](#SOSAobservedProperty)

**IRI:** http://www.w3.org/ns/sosa/observedProperty

**a OWL Object Property**

*observed property* - Relation linking an [`Observation`](#SOSAObservation) to the property that was observed. The [`ObservableProperty`](#SOSAObservableProperty) should be a property of the [`FeatureOfInterest`](#SOSAFeatureOfInterest) (linked by [`hasFeatureOfInterest`](#SOSAhasFeatureOfInterest)) of this [`Observation`](#SOSAObservation).

|                 |                                                    |
|-----------------|----------------------------------------------------|
| Domain Includes | [sosa:Observation](#SOSAObservation)               |
| Range Includes  | [sosa:ObservableProperty](#SOSAObservableProperty) |

<div class="buttonpanel">

\[[Back to module overview and examples](#Observations)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SOSAphenomenonTime" class="section specterm sosa" about="sosa:phenomenonTime" typeof="owl:ObjectProperty">

##### 4.3.2.4 [sosa:phenomenonTime](#SOSAphenomenonTime)

**IRI:** http://www.w3.org/ns/sosa/phenomenonTime

**a OWL Object Property**

*phenomenon time* - The time that the [`Result`](#SOSAResult) of an [`Observation`](#SOSAObservation), [`Actuation`](#SOSAActuation), or [`Sampling`](#SOSASampling) applies to the [`FeatureOfInterest`](#SOSAFeatureOfInterest). Not necessarily the same as the [`resultTime`](#SOSAresultTime). May be an interval or an instant, or some other compound temporal entity \[[owl-time](#bib-owl-time)\].  

|                 |                                                                                                        |
|-----------------|--------------------------------------------------------------------------------------------------------|
| Domain Includes | [sosa:Actuation](#SOSAActuation), [sosa:Observation](#SOSAObservation), [sosa:Sampling](#SOSASampling) |
| Range Includes  | [time:TemporalEntity](https://www.w3.org/TR/owl-time/#time:TemporalEntity)                             |

<div class="buttonpanel">

\[[Back to module overview and examples](#Observations)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SOSASensor" class="section specterm sosa" about="sosa:Sensor" typeof="owl:Class rdfs:Class">

##### 4.3.2.5 [sosa:Sensor](#SOSASensor)

**IRI:** http://www.w3.org/ns/sosa/Sensor

**a OWL Class**

*Sensor* - Device, agent (including humans), or software (simulation) involved in, or implementing, a [`Procedure`](#SOSAProcedure). [`Sensors`](#SOSASensor) respond to a [`Stimulus`](#SSNStimulus), e.g., a change in the environment, or [`Input`](#SSNInput) data composed from the [`Results`](#SOSAResult) of prior [`Observations`](#SOSAObservation), and generate a [`Result`](#SOSAResult). [`Sensors`](#SOSASensor) can be hosted by [`Platforms`](#SOSAPlatform).

| Example | Accelerometers, gyroscopes, barometers, magnetometers, and so forth are Sensors that are typically mounted on a modern smart phone (which acts as Platform). Other examples of Sensors include the human eyes. |
| --- | --- |
| Sub class of | ssn:System |
| Restrictions | ssn:implements MIN 1；sosa:observes ONLY sosa:ObservableProperty；ssn:detects ONLY ssn:Stimulus；sosa:madeObservation ONLY sosa:Observation |

<div class="buttonpanel">

\[[Show additional SSN axioms](#)\] \[[Hide additional SSN axioms](#)\] \[[Back to module overview and examples](#Observations)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SOSAobserves" class="section specterm sosa" about="sosa:observes" typeof="owl:ObjectProperty">

##### 4.3.2.6 [sosa:observes](#SOSAobserves)

**IRI:** http://www.w3.org/ns/sosa/observes

**a OWL Object Property**

*observes* - Relation between a [`Sensor`](#SOSASensor) and an [`ObservableProperty`](#SOSAObservableProperty) that it is capable of sensing.  

|                     |                                                    |
|---------------------|----------------------------------------------------|
| Domain Includes     | [sosa:Sensor](#SOSASensor)                         |
| Range Includes      | [sosa:ObservableProperty](#SOSAObservableProperty) |
| Inverse property of | [sosa:isObservedBy](#SOSAisObservedBy)             |
| Sub property of     | [ssn:forProperty](#SSNforProperty)                 |

<div class="buttonpanel">

\[[Show additional SSN axioms](#)\] \[[Hide additional SSN axioms](#)\] \[[Back to module overview and examples](#Observations)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SOSAisObservedBy" class="section specterm sosa" about="sosa:isObservedBy" typeof="owl:ObjectProperty">

##### 4.3.2.7 [sosa:isObservedBy](#SOSAisObservedBy)

**IRI:** http://www.w3.org/ns/sosa/isObservedBy

**a OWL Object Property**

*is observed by* - Relation between an [`ObservableProperty`](#SOSAObservableProperty) and the [`Sensor`](#SOSASensor) able to observe it.  

|                     |                                                    |
|---------------------|----------------------------------------------------|
| Domain Includes     | [sosa:ObservableProperty](#SOSAObservableProperty) |
| Range Includes      | [sosa:Sensor](#SOSASensor)                         |
| Inverse property of | [sosa:observes](#SOSAobserves)                     |

<div class="buttonpanel">

\[[Back to module overview and examples](#Observations)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SOSAmadeObservation" class="section specterm sosa" about="sosa:madeObservation" typeof="owl:ObjectProperty">

##### 4.3.2.8 [sosa:madeObservation](#SOSAmadeObservation)

**IRI:** http://www.w3.org/ns/sosa/madeObservation

**a OWL Object Property**

*made observation* - Relation between a [`Sensor`](#SOSASensor) and an [`Observation`](#SOSAObservation) made by the [`Sensor`](#SOSASensor).  

|                     |                                        |
|---------------------|----------------------------------------|
| Domain Includes     | [sosa:Sensor](#SOSASensor)             |
| Range Includes      | [sosa:Observation](#SOSAObservation)   |
| Inverse property of | [sosa:madeBySensor](#SOSAmadeBySensor) |

<div class="buttonpanel">

\[[Back to module overview and examples](#Observations)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SOSAmadeBySensor" class="section specterm sosa" about="sosa:madeBySensor" typeof="owl:ObjectProperty">

##### 4.3.2.9 [sosa:madeBySensor](#SOSAmadeBySensor)

**IRI:** http://www.w3.org/ns/sosa/madeBySensor

**a OWL Object Property**

*made by [`Sensor`](#SOSASensor)* - Relation between an [`Observation`](#SOSAObservation) and the [`Sensor`](#SOSASensor) which made the [`Observations`](#SOSAObservation).  

|                     |                                              |
|---------------------|----------------------------------------------|
| Domain Includes     | [sosa:Observation](#SOSAObservation)         |
| Range Includes      | [sosa:Sensor](#SOSASensor)                   |
| Inverse property of | [sosa:madeObservation](#SOSAmadeObservation) |

<div class="buttonpanel">

\[[Back to module overview and examples](#Observations)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SSNStimulus" class="section specterm ssn" about="ssn:Stimulus" typeof="owl:Class">

##### 4.3.2.10 [ssn:Stimulus](#SSNStimulus)

**IRI:** http://www.w3.org/ns/ssn/Stimulus

**a OWL Class**

*Stimulus* - An event in the real world that 'triggers' the [`Sensor`](#SOSASensor). The properties associated to the [`Stimulus`](#SSNStimulus) may be different to the eventual observed [`ObservableProperty`](#SOSAObservableProperty). It is the event, not the object, that triggers the [`Sensor`](#SOSASensor).

| Restrictions | ssn:isProxyFor ONLY sosa:ObservableProperty；inverse Of ssn:wasOriginatedBy ONLY sosa:Observation；inverse Of ssn:detects ONLY sosa:Sensor |
| --- | --- |
| is Defined By | http://www.w3.org/ns/ssn/ |

<div class="buttonpanel">

\[[Back to module overview and examples](#Observations)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SSNisProxyFor" class="section specterm ssn" about="ssn:isProxyFor" typeof="owl:ObjectProperty">

##### 4.3.2.11 [ssn:isProxyFor](#SSNisProxyFor)

**IRI:** http://www.w3.org/ns/ssn/isProxyFor

**a OWL Object Property**

*isProxyFor* - A relation from a [`Stimulus`](#SSNStimulus) to the [`Property`](#SSNProperty) that the [`Stimulus`](#SSNStimulus) is serving as a proxy for.

|               |                                                                                                                                                                                                                                                                                        |
|---------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Example       | For example, the expansion of quicksilver is a [`Stimulus`](#SSNStimulus) that serves as a proxy for some temperature [`Property`](#SSNProperty). An increase or decrease in the velocity of spinning cups on a wind [`Sensor`](#SOSASensor) is serving as a proxy for the wind speed. |
| is Defined By | [http://www.w3.org/ns/ssn/](https://www.w3.org/ns/ssn/)                                                                                                                                                                                                                                |

<div class="buttonpanel">

\[[Back to module overview and examples](#Observations)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SSNwasOriginatedBy" class="section specterm ssn" about="ssn:wasOriginatedBy" typeof="owl:ObjectProperty">

##### 4.3.2.12 [ssn:wasOriginatedBy](#SSNwasOriginatedBy)

**IRI:** http://www.w3.org/ns/ssn/wasOriginatedBy

**a OWL Object Property**

*was originated by* - Relation between an [`Observation`](#SOSAObservation) and the [`Stimulus`](#SSNStimulus) that originated it.

|               |                                                         |
|---------------|---------------------------------------------------------|
| is Defined By | [http://www.w3.org/ns/ssn/](https://www.w3.org/ns/ssn/) |

<div class="buttonpanel">

\[[Back to module overview and examples](#Observations)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SSNdetects" class="section specterm ssn" about="ssn:detects" typeof="owl:ObjectProperty">

##### 4.3.2.13 [ssn:detects](#SSNdetects)

**IRI:** http://www.w3.org/ns/ssn/detects

**a OWL Object Property**

*detects* - A relation from a [`Sensor`](#SOSASensor) to the [`Stimulus`](#SSNStimulus) that the [`Sensor`](#SOSASensor) detects. The [`Stimulus`](#SSNStimulus) itself will be serving as a proxy ([`isProxyFor`](#SSNisProxyFor)) for some [`ObservableProperty`](#SOSAObservableProperty).

|               |                                                         |
|---------------|---------------------------------------------------------|
| is Defined By | [http://www.w3.org/ns/ssn/](https://www.w3.org/ns/ssn/) |

<div class="buttonpanel">

\[[Back to module overview and examples](#Observations)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

</div>

</div>

<div id="Actuations" class="section">

### 4.4 Actuations

<div id="Actuations-overview" class="section informative">

#### 4.4.1 Overview and examples

*This section is non-normative.*

The following figure provides an overview of the core classes and properties that are secifically related to modeling Actuations. SOSA axioms are shown in green, while SSN-only axioms are shown in blue.

<div class="buttonpanel" style="justify-content: center;">

\[[Show all SOSA and SSN terms](#Actuations)\] \[[Show only core SOSA terms](#Actuations)\]

</div>



The following example illustrate how the terms related to Actuations can be used:

-   [apartment 134](#apartment-134)

</div>

<div id="Actuations-specification" class="section">

#### 4.4.2 Specification

This section introduces the following classes and properties:

<div class="azlist">

[sosa:ActuatableProperty](#SOSAActuatableProperty), [sosa:Actuation](#SOSAActuation), [sosa:actsOnProperty](#SOSAactsOnProperty), [sosa:isActedOnBy](#SOSAisActedOnBy), [sosa:Actuator](#SOSAActuator), [sosa:madeActuation](#SOSAmadeActuation), [sosa:madeByActuator](#SOSAmadeByActuator)

</div>

<div id="SOSAActuatableProperty" class="section specterm sosa" about="sosa:ActuatableProperty" typeof="owl:Class rdfs:Class">

##### 4.4.2.1 [sosa:ActuatableProperty](#SOSAActuatableProperty)

**IRI:** http://www.w3.org/ns/sosa/ActuatableProperty

**a OWL Class**

*Actuatable Property* - An actuatable quality (property, characteristic) of a [`FeatureOfInterest`](#SOSAFeatureOfInterest).  

|               |                                                                                                                                                                                      |
|---------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Example       | A window actuator acts by changing the state between a frame and a window. The ability of the window to be opened and closed is its [`ActuatableProperty`](#SOSAActuatableProperty). |
| Sub class of  | [ssn:Property](#SSNProperty)                                                                                                                                                         |
| Restriction   |  [sosa:isActedOnBy](#SOSAisActedOnBy) ***ONLY*** [sosa:Actuation](#SOSAActuation)                                                                                                    |
| is Defined By | [http://www.w3.org/ns/sosa/](https://www.w3.org/ns/sosa/)                                                                                                                            |

<div class="buttonpanel">

\[[Show additional SSN axioms](#)\] \[[Hide additional SSN axioms](#)\] \[[Back to module overview and examples](#Actuations)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SOSAActuation" class="section specterm sosa" about="sosa:Actuation" typeof="owl:Class rdfs:Class">

##### 4.4.2.2 [sosa:Actuation](#SOSAActuation)

**IRI:** http://www.w3.org/ns/sosa/Actuation

**a OWL Class**

*Actuation* - An [`Actuation`](#SOSAActuation) carries out an (Actuation) [`Procedure`](#SOSAProcedure) to change the state of the world using an [`Actuator`](#SOSAActuator).  

| Example | The activity of automatically closing a window if the temperature in a room drops below 20 degree Celsius. The activity is the Actuation and the device that closes the window is the Actuator. The Procedure is the rule, plan, or specification that defines the Conditions that triggers the Actuation, here a drop in temperature. |
| --- | --- |
| Restrictions | sosa:madeByActuator EXACTLY 1；sosa:madeByActuator ONLY sosa:Actuator；sosa:usedProcedure ONLY sosa:Procedure；sosa:hasFeatureOfInterest EXACTLY 1；sosa:hasFeatureOfInterest ONLY sosa:FeatureOfInterest；sosa:actsOnProperty MIN 1；sosa:actsOnProperty ONLY sosa:ActuatableProperty；sosa:hasResult MIN 1；sosa:hasResult ONLY sosa:Result；sosa:resultTime EXACTLY 1 |

<div class="buttonpanel">

\[[Show additional SSN axioms](#)\] \[[Hide additional SSN axioms](#)\] \[[Back to module overview and examples](#Actuations)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SOSAactsOnProperty" class="section specterm sosa" about="sosa:actsOnProperty" typeof="owl:ObjectProperty">

##### 4.4.2.3 [sosa:actsOnProperty](#SOSAactsOnProperty)

**IRI:** http://www.w3.org/ns/sosa/actsOnProperty

**a OWL Object Property**

*acts on property* - Relation between an [`Actuation`](#SOSAActuation) and the property of a [`FeatureOfInterest`](#SOSAFeatureOfInterest) it is acting upon.  

|                     |                                                                                                                                                                                                                                                                                          |
|---------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Example             | In the activity ([`Actuation`](#SOSAActuation)) of automatically closing a window if the temperature in a room drops below 20 degrees Celsius, the property on which the [`Actuator`](#SOSAActuator) acts upon is the state of the window as it changes from being open to being closed. |
| Domain Includes     | [sosa:Actuation](#SOSAActuation)                                                                                                                                                                                                                                                         |
| Range Includes      | [sosa:ActuatableProperty](#SOSAActuatableProperty)                                                                                                                                                                                                                                       |
| Inverse property of | [sosa:isActedOnBy](#SOSAisActedOnBy)                                                                                                                                                                                                                                                     |

<div class="buttonpanel">

\[[Back to module overview and examples](#Actuations)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SOSAisActedOnBy" class="section specterm sosa" about="sosa:isActedOnBy" typeof="owl:ObjectProperty">

##### 4.4.2.4 [sosa:isActedOnBy](#SOSAisActedOnBy)

**IRI:** http://www.w3.org/ns/sosa/isActedOnBy

**a OWL Object Property**

*is acted on by* - Relation between an [`ActuatableProperty`](#SOSAActuatableProperty) of a [`FeatureOfInterest`](#SOSAFeatureOfInterest) and an [`Actuation`](#SOSAActuation) changing its state.  

|                     |                                                                                                                                                                                                                                                                        |
|---------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Example             | In the activity (`Actuation`) of automatically closing a window if the temperature in a room drops below 20 degrees Celsius, the property on which the [`Actuator`](#SOSAActuator) acts upon is the state of the window as it changes from being open to being closed. |
| Domain Includes     | [sosa:ActuatableProperty](#SOSAActuatableProperty)                                                                                                                                                                                                                     |
| Range Includes      | [sosa:Actuation](#SOSAActuation)                                                                                                                                                                                                                                       |
| Inverse property of | [sosa:actsOnProperty](#SOSAactsOnProperty)                                                                                                                                                                                                                             |

<div class="buttonpanel">

\[[Back to module overview and examples](#Actuations)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SOSAActuator" class="section specterm sosa" about="sosa:Actuator" typeof="owl:Class rdfs:Class">

##### 4.4.2.5 [sosa:Actuator](#SOSAActuator)

**IRI:** http://www.w3.org/ns/sosa/Actuator

**a OWL Class**

*Actuator* - A device that is used by, or implements, an (Actuation) [`Procedure`](#SOSAProcedure) that changes the state of the world.  

| Example | A window actuator for automatic window control, i.e., opening or closing the window. |
| --- | --- |
| Sub class of | ssn:System |
| Restrictions | ssn:implements MIN 1；ssn:forProperty ONLY sosa:ActuatableProperty；sosa:madeActuation ONLY sosa:Actuation |

<div class="buttonpanel">

\[[Show additional SSN axioms](#)\] \[[Hide additional SSN axioms](#)\] \[[Back to module overview and examples](#Actuations)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SOSAmadeActuation" class="section specterm sosa" about="sosa:madeActuation" typeof="owl:ObjectProperty">

##### 4.4.2.6 [sosa:madeActuation](#SOSAmadeActuation)

**IRI:** http://www.w3.org/ns/sosa/madeActuation

**a OWL Object Property**

*made actuation* - Relation between an [`Actuator`](#SOSAActuator) and the [`Actuation`](#SOSAActuation) made by the [`Actuator`](#SOSAActuator).  

|                     |                                            |
|---------------------|--------------------------------------------|
| Domain Includes     | [sosa:Actuator](#SOSAActuator)             |
| Range Includes      | [sosa:Actuation](#SOSAActuation)           |
| Inverse property of | [sosa:madeByActuator](#SOSAmadeByActuator) |

<div class="buttonpanel">

\[[Back to module overview and examples](#Actuations)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SOSAmadeByActuator" class="section specterm sosa" about="sosa:madeByActuator" typeof="owl:ObjectProperty">

##### 4.4.2.7 [sosa:madeByActuator](#SOSAmadeByActuator)

**IRI:** http://www.w3.org/ns/sosa/madeByActuator

**a OWL Object Property**

*made by actuator* - Relation linking an [`Actuation`](#SOSAActuation) to the [`Actuator`](#SOSAActuator) that made that [`Actuation`](#SOSAActuation).  

|                     |                                          |
|---------------------|------------------------------------------|
| Domain Includes     | [sosa:Actuation](#SOSAActuation)         |
| Range Includes      | [sosa:Actuator](#SOSAActuator)           |
| Inverse property of | [sosa:madeActuation](#SOSAmadeActuation) |

<div class="buttonpanel">

\[[Back to module overview and examples](#Actuations)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

</div>

</div>

<div id="Sampling" class="section">

### 4.5 Samplings

<div id="Sampling-overview" class="section informative">

#### 4.5.1 Overview and examples

*This section is non-normative.*

The following figure provides an overview of the core classes and properties that are secifically related to modeling Samplings. SOSA axioms are shown in green, while SSN-only axioms are shown in blue.

<div class="buttonpanel" style="justify-content: center;">

\[[Show all SOSA and SSN terms](#Sampling)\] \[[Show only core SOSA terms](#Sampling)\]

</div>



The following examples illustrate how the terms related to Samplings can be used:

-   [iPhone Barometer](#iphone_barometer-sosa)
-   [Coal Oil Point Reserve](#coil_oil_plant-sosa)
-   [Seismographs](#seismograph)
-   [Ice Core](#ice-core)
-   [DHT22 Deployment](#dht22-deployment)
-   [IP68 Smart Sensor](#ip68-smart-sensor)

</div>

<div id="Sampling-specification" class="section">

#### 4.5.2 Specification

This section introduces the following classes and properties:

<div class="azlist">

[sosa:Sample](#SOSASample), [sosa:hasSample](#SOSAhasSample), [sosa:isSampleOf](#SOSAisSampleOf), [sosa:Sampling](#SOSASampling), [sosa:Sampler](#SOSASampler), [sosa:madeSampling](#SOSAmadeSampling), [sosa:madeBySampler](#SOSAmadeBySampler)

</div>

<div id="SOSASample" class="section specterm sosa" about="sosa:Sample" typeof="owl:Class rdfs:Class">

##### 4.5.2.1 [sosa:Sample](#SOSASample)

**IRI:** http://www.w3.org/ns/sosa/Sample

**a OWL Class**

*Sample* - Feature which is intended to be representative of a [`FeatureOfInterest`](#SOSAFeatureOfInterest) on which [`Observations`](#SOSAObservation) may be made.  

| Comment | Samples are typically subsets or extracts from the feature of interest of an observation. They are used in situations where observations cannot be made directly on the ultimate feature of interest, either because the entire feature cannot be observed, or because it is more convenient to use a proxy. Samples are thus artifacts of an observational strategy, and usually have no significant function outside of their role in the observation process. The characteristics of the samples themselves are generally of little interest, except to the manager of a sampling campaign, or sample curator.；A Sample is intended to sample some FeatureOfInterest, so there is an expectation of at least one isSampleOf property. However, in some cases the identity, and even the exact type, of the sampled feature may not be known when observations are made using the sampling features.；Physical samples are sometimes known as 'specimens'. |
| --- | --- |
| Example | A 'station' is essentially an identifiable locality where a Sensor system or procedure may be deployed and an observation made. In the context of the observation model, it connotes the 'world in the vicinity of the station', so the observed properties relate to the physical medium at the station, and not to any physical artifact such as a mooring, buoy, benchmark, monument, well, etc.；A statistical sample is often designed to be characteristic of an entire population, so that Observations can be made regarding the sample that provide a good estimate of the properties of the population. |
| Sub class of | sosa:FeatureOfInterest, sosa:Result |
| Restrictions | sosa:isResultOf ONLY sosa:Sampling；sosa:isResultOf MIN 1 sosa:Sampling；sosa:isSampleOf ONLY sosa:FeatureOfInterest；sosa:isSampleOf MIN 1 |
| is Defined By | http://www.w3.org/ns/sosa/ |

<div class="buttonpanel">

\[[Show additional SSN axioms](#)\] \[[Hide additional SSN axioms](#)\] \[[Back to module overview and examples](#Sampling)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SOSAhasSample" class="section specterm sosa" about="sosa:hasSample" typeof="owl:ObjectProperty">

##### 4.5.2.2 [sosa:hasSample](#SOSAhasSample)

**IRI:** http://www.w3.org/ns/sosa/hasSample

**a OWL Object Property**

*has sample* - Relation between a [`FeatureOfInterest`](#SOSAFeatureOfInterest) and the [`Sample`](#SOSASample) used to represent it.  

|                                                                                                  |                                                  |
|--------------------------------------------------------------------------------------------------|--------------------------------------------------|
| Domain Includes                                                                                  | [sosa:FeatureOfInterest](#SOSAFeatureOfInterest) |
| Range Includes                                                                                   | [sosa:Sample](#SOSASample)                       |
| Inverse property of                                                                              | [sosa:isSampleOf](#SOSAisSampleOf)               |
| is [Inverse-Functional](https://www.w3.org/TR/owl2-syntax/#Inverse-Functional_Object_Properties) |                                                  |

<div class="buttonpanel">

\[[Show additional SSN axioms](#)\] \[[Hide additional SSN axioms](#)\] \[[Back to module overview and examples](#Sampling)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SOSAisSampleOf" class="section specterm sosa" about="sosa:isSampleOf" typeof="owl:ObjectProperty">

##### 4.5.2.3 [sosa:isSampleOf](#SOSAisSampleOf)

**IRI:** http://www.w3.org/ns/sosa/isSampleOf

**a OWL Object Property**

*is sample of* - Relation from a [`Sample`](#SOSASample) to the [`FeatureOfInterest`](#SOSAFeatureOfInterest) that it is intended to be representative of.  

|                                                                                  |                                                  |
|----------------------------------------------------------------------------------|--------------------------------------------------|
| Domain Includes                                                                  | [sosa:Sample](#SOSAActuation)                    |
| Range Includes                                                                   | [sosa:FeatureOfInterest](#SOSAFeatureOfInterest) |
| Inverse property of                                                              | [sosa:hasSample](#SOSAhasSample)                 |
| is [Functional](https://www.w3.org/TR/owl2-syntax/#Functional_Object_Properties) |                                                  |

<div class="buttonpanel">

\[[Back to module overview and examples](#Sampling)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SOSASampling" class="section specterm sosa" about="sosa:Sampling" typeof="owl:Class rdfs:Class">

##### 4.5.2.4 [sosa:Sampling](#SOSASampling)

**IRI:** http://www.w3.org/ns/sosa/Sampling

**a OWL Class**

*Sampling* - An act of [`Sampling`](#SOSASampling) carries out a (Sampling) [`Procedure`](#SOSAProcedure) to create or transform one or more [`Samples`](#SOSASample).

| Example | Crushing a rock sample in a ball mill.；Digging a pit through a soil sequence.；Dividing a field site into quadrants.；Drawing blood from a patient.；Drilling an observation well.；Establishing a station for environmental monitoring.；Registering an image of the landscape.；Sieving a powder to separate the subset finer than 100-mesh.；Selecting a subset of a population.；Splitting a piece of drill-core to create two new samples.；Taking a diamond-drill core from a rock outcrop. |
| --- | --- |
| Restrictions | sosa:madeBySampler EXACTLY 1；sosa:madeBySampler ONLY sosa:Sampler；sosa:usedProcedure ONLY sosa:Procedure；sosa:hasFeatureOfInterest EXACTLY 1；sosa:hasFeatureOfInterest ONLY sosa:FeatureOfInterest；sosa:hasResult MIN 1 sosa:Sample；sosa:hasResult ONLY sosa:Sample；sosa:resultTime EXACTLY 1 |

<div class="buttonpanel">

\[[Show additional SSN axioms](#)\] \[[Hide additional SSN axioms](#)\] \[[Back to module overview and examples](#Sampling)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SOSASampler" class="section specterm sosa" about="sosa:Sampler" typeof="owl:Class rdfs:Class">

##### 4.5.2.5 [sosa:Sampler](#SOSASampler)

**IRI:** http://www.w3.org/ns/sosa/Sampler

**a OWL Class**

*Sampler* - A device that is used by, or implements, a (Sampling) [`Procedure`](#SOSAProcedure) to create or transform one or more samples.  

| Example | A ball mill, diamond drill, hammer, hypodermic syringe and needle, image Sensor or a soil auger can all act as sampling devices (i.e., be Samplers). However, sometimes the distinction between the Sampler and the Sensor is not evident, as they are packaged as a unit. A Sampler need not be a physical device. |
| --- | --- |
| Sub class of | ssn:System |
| Restrictions | ssn:implements MIN 1；sosa:madeSampling ONLY sosa:Sampling |

<div class="buttonpanel">

\[[Show additional SSN axioms](#)\] \[[Hide additional SSN axioms](#)\] \[[Back to module overview and examples](#Sampling)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SOSAmadeSampling" class="section specterm sosa" about="sosa:madeSampling" typeof="owl:ObjectProperty">

##### 4.5.2.6 [sosa:madeSampling](#SOSAmadeSampling)

**IRI:** http://www.w3.org/ns/sosa/madeSampling

**a OWL Object Property**

*made sampling* - Relation between a [`Sampler`](#SOSASampler) (sampling device or entity) and the [`Sampling`](#SOSASampling) act it performed.

|                     |                                          |
|---------------------|------------------------------------------|
| Domain Includes     | [sosa:Sampler](#SOSASampler)             |
| Range Includes      | [sosa:Sampling](#SOSASampling)           |
| Inverse property of | [sosa:madeBySampler](#SOSAmadeBySampler) |

<div class="buttonpanel">

\[[Back to module overview and examples](#Sampling)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SOSAmadeBySampler" class="section specterm sosa" about="sosa:madeBySampler" typeof="owl:ObjectProperty">

##### 4.5.2.7 [sosa:madeBySampler](#SOSAmadeBySampler)

**IRI:** http://www.w3.org/ns/sosa/madeBySampler

**a OWL Object Property**

*made by sampler* - Relation linking an act of [`Sampling`](#SOSASampling) to the [`Sampler`](#SOSASampler) (sampling device or entity) that made it.  

|                     |                                        |
|---------------------|----------------------------------------|
| Domain Includes     | [sosa:Sampling](#SOSASampling)         |
| Range Includes      | [sosa:Sampler](#SOSASampler)           |
| Inverse property of | [sosa:madeSampling](#SOSAmadeSampling) |

<div class="buttonpanel">

\[[Back to module overview and examples](#Sampling)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

</div>

</div>

<div id="Features-of-Interest-and-Properties" class="section">

### 4.6 Features of Interest and Properties

<div id="Features-of-Interest-and-Properties-overview" class="section informative">

#### 4.6.1 Overview and examples

*This section is non-normative.*

<div class="ssn">

The following figure provides an overview of the core classes and properties that are secifically related to modeling Features of Interest and Properties. SOSA axioms are shown in green, while SSN-only axioms are shown in blue.


</div>

<div>

The following examples illustrate how the terms related to Features of Interest and Properties can be used:

-   [iPhone Barometer](#iphone_barometer-sosa)
-   [Coal Oil Point Reserve](#coil_oil_plant-sosa)
-   [apartment 134](#apartment-134)
-   [Tree height measurement](#tree-height)
-   [Seismographs](#seismograph)
-   [Number of sunspots](#sunspots)
-   [Wind sensor spinning cups](#spinning-cups)
-   [Ice Core](#ice-core)
-   [DHT22 Deployment](#dht22-deployment)
-   [IP68 Smart Sensor](#ip68-smart-sensor)

</div>

</div>

<div id="Features-of-Interest-and-Properties-specification" class="section">

#### 4.6.2 Specification

This section introduces the following classes and properties:

<div class="azlist">

[sosa:FeatureOfInterest](#SOSAFeatureOfInterest), [sosa:hasFeatureOfInterest](#SOSAhasFeatureOfInterest), [sosa:isFeatureOfInterestOf](#SOSAisFeatureOfInterestOf), [ssn:Property](#SSNProperty), [ssn:hasProperty](#SSNhasProperty), [ssn:isPropertyOf](#SSNisPropertyOf), [ssn:forProperty](#SSNforProperty)

<div class="buttonpanel">

\[[Show all SOSA and SSN terms](#Features-of-Interest-and-Properties-specification)\] \[[Show only core SOSA terms](#Features-of-Interest-and-Properties-specification)\]

</div>

</div>

<div id="SOSAFeatureOfInterest" class="section specterm sosa" about="sosa:FeatureOfInterest" typeof="owl:Class rdfs:Class">

##### 4.6.2.1 [sosa:FeatureOfInterest](#SOSAFeatureOfInterest)

**IRI:** http://www.w3.org/ns/sosa/FeatureOfInterest

**a OWL Class**

*Feature Of Interest* - The thing whose property is being estimated or calculated in the course of an [`Observation`](#SOSAObservation) to arrive at a [`Result`](#SOSAResult), or whose property is being manipulated by an [`Actuator`](#SOSAActuator), or which is being sampled or transformed in an act of [`Sampling`](#SOSASampling).

| Example | When measuring the height of a tree, the height is the observed ObservableProperty, 20m may be the Result of the Observation, and the tree is the FeatureOfInterest. A window is a FeatureOfInterest for an automatic window control Actuator. |
| --- | --- |
| Restrictions | ssn:hasProperty ONLY ssn:Property；ssn:hasProperty MIN 1；sosa:hasSample ONLY sosa:Sample |
| is Defined By | http://www.w3.org/ns/sosa/ |

<div class="buttonpanel">

\[[Show additional SSN axioms](#)\] \[[Hide additional SSN axioms](#)\] \[[Back to module overview and examples](#Features-of-Interest-and-Properties)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SOSAhasFeatureOfInterest" class="section specterm sosa" about="sosa:hasFeatureOfInterest" typeof="owl:ObjectProperty">

##### 4.6.2.2 [sosa:hasFeatureOfInterest](#SOSAhasFeatureOfInterest)

**IRI:** http://www.w3.org/ns/sosa/hasFeatureOfInterest

**a OWL Object Property**

*has feature of interest* - A relation between an [`Observation`](#SOSAObservation) and the entity whose quality was observed, or between an [`Actuation`](#SOSAActuation) and the entity whose property was modified, or between an act of [`Sampling`](#SOSASampling) and the entity that was sampled.

|                     |                                                                                                                                                                                 |
|---------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Example             | For example, in an [`Observation`](#SOSAObservation) of the weight of a person, the [`FeatureOfInterest`](#SOSAFeatureOfInterest) is the person and the property is its weight. |
| Domain Includes     | [sosa:Observation](#SOSAObservation), [sosa:Actuation](#SOSAActuation), [sosa:Sampling](#SOSASampling)                                                                          |
| Range Includes      | [sosa:FeatureOfInterest](#SOSAFeatureOfInterest), [sosa:Sample](#SOSASample)                                                                                                    |
| Inverse property of | [sosa:isFeatureOfInterestOf](#SOSAisFeatureOfInterestOf)                                                                                                                        |

<div class="buttonpanel">

\[[Back to module overview and examples](#Features-of-Interest-and-Properties)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SOSAisFeatureOfInterestOf" class="section specterm sosa" about="sosa:isFeatureOfInterestOf" typeof="owl:ObjectProperty">

##### 4.6.2.3 [sosa:isFeatureOfInterestOf](#SOSAisFeatureOfInterestOf)

**IRI:** http://www.w3.org/ns/sosa/isFeatureOfInterestOf

**a OWL Object Property**

*is feature of interest of* - A relation between a [`FeatureOfInterest`](#SOSAFeatureOfInterest) and an [`Observation`](#SOSAObservation) about it or an [`Actuation`](#SOSAActuation) acting on it, or an act of [`Sampling`](#SOSASampling) that sampled it.  

|                     |                                                                                                        |
|---------------------|--------------------------------------------------------------------------------------------------------|
| Domain Includes     | [sosa:FeatureOfInterest](#SOSAFeatureOfInterest), [sosa:Sample](#SOSASample)                           |
| Range Includes      | [sosa:Observation](#SOSAObservation), [sosa:Actuation](#SOSAActuation), [sosa:Sampling](#SOSASampling) |
| Inverse property of | [sosa:hasFeatureOfInterest](#SOSAhasFeatureOfInterest)                                                 |

<div class="buttonpanel">

\[[Back to module overview and examples](#Features-of-Interest-and-Properties)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SSNProperty" class="section specterm ssn" about="ssn:Property" typeof="owl:Class">

##### 4.6.2.4 [ssn:Property](#SSNProperty)

**IRI:** http://www.w3.org/ns/ssn/Property

**a OWL Class**

*Property* - A quality of an entity. An aspect of an entity that is intrinsic to and cannot exist without the entity.

|               |                                                                                                  |
|---------------|--------------------------------------------------------------------------------------------------|
| Restrictions: |  [ssn:isPropertyOf](#SSNisPropertyOf) ***ONLY*** [sosa:FeatureOfInterest](#SOSAFeatureOfInterest)|
| is Defined By | [http://www.w3.org/ns/ssn/](https://www.w3.org/ns/ssn/)                                          |

<div class="buttonpanel">

\[[Back to module overview and examples](#Features-of-Interest-and-Properties)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SSNhasProperty" class="section specterm ssn" about="ssn:hasProperty" typeof="owl:ObjectProperty">

##### 4.6.2.5 [ssn:hasProperty](#SSNhasProperty)

**IRI:** http://www.w3.org/ns/ssn/hasProperty

**a OWL Object Property**

*has property* - Relation between an entity and a [`Property`](#SSNProperty) of that entity.

|                     |                                                         |
|---------------------|---------------------------------------------------------|
| Inverse property of | [ssn:isPropertyOf](#SSNisPropertyOf)                    |
| is Defined By       | [http://www.w3.org/ns/ssn/](https://www.w3.org/ns/ssn/) |

<div class="buttonpanel">

\[[Back to module overview and examples](#Features-of-Interest-and-Properties)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SSNisPropertyOf" class="section specterm ssn" about="ssn:isPropertyOf" typeof="owl:ObjectProperty">

##### 4.6.2.6 [ssn:isPropertyOf](#SSNisPropertyOf)

**IRI:** http://www.w3.org/ns/ssn/isPropertyOf

**a OWL Object Property**

*is property of* - Relation between a [`Property`](#SSNProperty) and the entity it belongs to.

|                     |                                                         |
|---------------------|---------------------------------------------------------|
| Inverse property of | [ssn:hasProperty](#SSNhasProperty)                      |
| is Defined By       | [http://www.w3.org/ns/ssn/](https://www.w3.org/ns/ssn/) |

<div class="buttonpanel">

\[[Back to module overview and examples](#Features-of-Interest-and-Properties)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SSNforProperty" class="section specterm ssn" about="ssn:forProperty" typeof="owl:ObjectProperty">

##### 4.6.2.7 [ssn:forProperty](#SSNforProperty)

**IRI:** http://www.w3.org/ns/ssn/forProperty

**a OWL Object Property**

*for property* - A relation between some aspect of an entity and a [`Property`](#SSNProperty).  

|               |                                                                                                                                                                                                                                                                                                                                                                              |
|---------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Example       | For example, from a [`Sensor`](#SOSASensor) to the properties it can observe; from an [`Actuator`](#SOSAActuator) to the properties it can act on; from a [`Deployment`](#SSNDeployment) to the properties it was installed to observe or act on; from a [`SystemCapability`](#SSNSYSTEMSystemCapability) to the [`Property`](#SSNProperty) the capability is described for. |
| is Defined By | [http://www.w3.org/ns/ssn/](https://www.w3.org/ns/ssn/)                                                                                                                                                                                                                                                                                                                      |

<div class="buttonpanel">

\[[Back to module overview and examples](#Features-of-Interest-and-Properties)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

</div>

</div>

<div id="Results" class="section">

### 4.7 Results

<div id="Results-overview" class="section informative">

#### 4.7.1 Overview and examples

*This section is non-normative.*

<div>

The following figure provides an overview of the core classes and properties that are secifically related to modeling Results. SOSA axioms are shown in green, while SSN-only axioms are shown in blue.


</div>

<div>

The following examples illustrate how the terms related to Results can be used:

-   [iPhone Barometer](#iphone_barometer-sosa)
-   [Coal Oil Point Reserve](#coil_oil_plant-sosa)
-   [apartment 134](#apartment-134)
-   [Tree height measurement](#tree-height)
-   [Seismographs](#seismograph)
-   [Number of sunspots](#sunspots)
-   [Wind sensor spinning cups](#spinning-cups)
-   [Ice Core](#ice-core)
-   [IP68 Smart Sensor](#ip68-smart-sensor)

</div>

</div>

<div id="Results-specification" class="section">

#### 4.7.2 Specification

This section introduces the following classes and properties:

<div class="azlist">

[sosa:Result](#SOSAResult), [sosa:hasResult](#SOSAhasResult), [sosa:isResultOf](#SOSAisResultOf), [sosa:hasSimpleResult](#SOSAhasSimpleResult), [sosa:resultTime](#SOSAresultTime)

</div>

<div id="SOSAResult" class="section specterm sosa" about="sosa:Result" typeof="owl:Class rdfs:Class">

##### 4.7.2.1 [sosa:Result](#SOSAResult)

**IRI:** http://www.w3.org/ns/sosa/Result

**a OWL Class**

*Result* - The [`Result`](#SOSAResult) of an [`Observation`](#SOSAObservation), [`Actuation`](#SOSAActuation), or act of [`Sampling`](#SOSASampling). To store an observation's simple result value one can use the [`hasSimpleResult`](#SOSAhasSimpleResult) property.  

|             |                                                                                   |
|-------------|-----------------------------------------------------------------------------------|
| Example     | The value 20 as the height of a certain tree together with the unit, e.g., Meter. |
| Restriction |  [sosa:isResultOf](#SOSAisResultOf) ***MIN 1***                                   |

<div class="buttonpanel">

\[[Show additional SSN axioms](#)\] \[[Hide additional SSN axioms](#)\] \[[Back to module overview and examples](#Results)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SOSAhasResult" class="section specterm sosa" about="sosa:hasResult" typeof="owl:ObjectProperty">

##### 4.7.2.2 [sosa:hasResult](#SOSAhasResult)

**IRI:** http://www.w3.org/ns/sosa/hasResult

**a OWL Object Property**

*has result* - Relation linking an [`Observation`](#SOSAObservation) and a [`Sensor`](#SOSASensor) or [`Actuator`](#SOSAActuator) and a [`Result`](#SOSAResult), which contains a value representing the value associated with the observed `Property`.  

|                     |                                                                                                        |
|---------------------|--------------------------------------------------------------------------------------------------------|
| Domain Includes     | [sosa:Actuation](#SOSAActuation), [sosa:Observation](#SOSAObservation), [sosa:Sampling](#SOSASampling) |
| Range Includes      | [sosa:Result](#SOSAResult), [sosa:Sample](#SOSASample)                                                 |
| Inverse property of | [sosa:isResultOf](#SOSAisResultOf)                                                                     |

<div class="buttonpanel">

\[[Back to module overview and examples](#Results)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SOSAisResultOf" class="section specterm sosa" about="sosa:isResultOf" typeof="owl:ObjectProperty">

##### 4.7.2.3 [sosa:isResultOf](#SOSAisResultOf)

**IRI:** http://www.w3.org/ns/sosa/isResultOf

**a OWL Object Property**

*is result of* - Relation linking a [`Result`](#SOSAResult) to the [`Observation`](#SOSAObservation) or [`Actuation`](#SOSAActuation) that created or caused it.  

|                     |                                                                                                        |
|---------------------|--------------------------------------------------------------------------------------------------------|
| Domain Includes     | [sosa:Result](#SOSAResult), [sosa:Sample](#SOSASample)                                                 |
| Range Includes      | [sosa:Actuation](#SOSAActuation), [sosa:Observation](#SOSAObservation), [sosa:Sampling](#SOSASampling) |
| Inverse property of | [sosa:hasResult](#SOSAhasResult)                                                                       |

<div class="buttonpanel">

\[[Back to module overview and examples](#Results)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SOSAhasSimpleResult" class="section specterm sosa" about="sosa:hasSimpleResult" typeof="owl:DatatypeProperty">

##### 4.7.2.4 [sosa:hasSimpleResult](#SOSAhasSimpleResult)

**IRI:** http://www.w3.org/ns/sosa/hasSimpleResult

**a OWL Datatype Property**

*has simple result* - The simple value of an [`Observation`](#SOSAObservation) or [`Actuation`](#SOSAActuation).  

|                 |                                                                        |
|-----------------|------------------------------------------------------------------------|
| Example         | For instance, the values 23 or true.                                   |
| Domain Includes | [sosa:Observation](#SOSAObservation), [sosa:Actuation](#SOSAActuation) |

<div class="buttonpanel">

\[[Back to module overview and examples](#Results)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SOSAresultTime" class="section specterm sosa" about="sosa:resultTime" typeof="owl:DatatypeProperty">

##### 4.7.2.5 [sosa:resultTime](#SOSAresultTime)

**IRI:** http://www.w3.org/ns/sosa/resultTime

**a OWL Datatype Property**

*result time* - The result time is the instant of time when the [`Observation`](#SOSAObservation), [`Actuation`](#SOSAActuation) or [`Sampling`](#SOSASampling) activity was completed.  

|                 |                                                                                                        |
|-----------------|--------------------------------------------------------------------------------------------------------|
| Domain Includes | [sosa:Actuation](#SOSAActuation), [sosa:Observation](#SOSAObservation), [sosa:Sampling](#SOSASampling) |
| Range           | [xsd:dateTime](https://www.w3.org/TR/xmlschema-2/#dateTime)                                            |

<div class="buttonpanel">

\[[Back to module overview and examples](#Results)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

</div>

</div>

<div id="Procedures" class="section">

### 4.8 Procedures

<div id="Procedures-overview" class="section informative">

#### 4.8.1 Overview and examples

*This section is non-normative.*

<div>

The following figure provides an overview of the core classes and properties that are secifically related to modeling Procedures. SOSA axioms are shown in green, while SSN-only axioms are shown in blue.


</div>

<div>

The following examples illustrate how the terms related to Procedures can be used:

-   [DHT22 Description](#dht22-description)
-   [IP68 Smart Sensor](#ip68-smart-sensor)

</div>

</div>

<div id="Procedures-specification" class="section">

#### 4.8.2 Specification

This section introduces the following classes and properties:

<div class="azlist">

[sosa:Procedure](#SOSAProcedure), [sosa:usedProcedure](#SOSAusedProcedure), [ssn:implements](#SSNimplements), [ssn:implementedBy](#SSNimplementedBy), [ssn:hasInput](#SSNhasInput), [ssn:hasOutput](#SSNhasOutput), [ssn:Input](#SSNInput), [ssn:Output](#SSNOutput),

<div class="buttonpanel">

\[[Show all SOSA and SSN terms](#Features-of-Interest-and-Properties-specification)\] \[[Show only core SOSA terms](#Features-of-Interest-and-Properties-specification)\]

</div>

</div>

<div id="SOSAProcedure" class="section specterm sosa" about="sosa:Procedure" typeof="owl:Class rdfs:Class">

##### 4.8.2.1 [sosa:Procedure](#SOSAProcedure)

**IRI:** http://www.w3.org/ns/sosa/Procedure

**a OWL Class**

*Procedure* - A workflow, protocol, plan, algorithm, or computational method specifying how to make an [`Observation`](#SOSAObservation), create a [`Sample`](#SOSASample), or make a change to the state of the world (via an [`Actuator`](#SOSAActuator)). A [`Procedure`](#SOSAProcedure) is re-usable, and might be involved in many [`Observations`](#SOSAObservation), [`Samplings`](#SOSASampling), or [`Actuations`](#SOSAActuation). It explains the steps to be carried out to arrive at reproducible [`Results`](#SOSAResult).  

| Example | The measured wind speed differs depending on the height of the Sensor above the surface, e.g., due to friction. Consequently, procedures for measuring wind speed define a standard height for anemometers above ground, typically 10m for meteorological measures and 2m in Agrometeorology. This definition of height, Sensor placement, and so forth are defined by the Procedure. |
| --- | --- |
| Note | Many Observations may be created via the same Procedure, the same way as many tables are assembled using the same instructions (as information objects, not their concrete realization). |
| Restrictions | ssn:hasInput ONLY ssn:Input；ssn:hasOutput ONLY ssn:Output；ssn:implementedBy ONLY ssn:System |

<div class="buttonpanel">

\[[Show additional SSN axioms](#)\] \[[Hide additional SSN axioms](#)\] \[[Back to module overview and examples](#Procedures)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SOSAusedProcedure" class="section specterm sosa" about="sosa:usedProcedure" typeof="owl:ObjectProperty">

##### 4.8.2.2 [sosa:usedProcedure](#SOSAusedProcedure)

**IRI:** http://www.w3.org/ns/sosa/usedProcedure

**a OWL Object Property**

*used procedure* - A relation to link to a re-usable [`Procedure`](#SOSAProcedure) used in making an [`Observation`](#SOSAObservation), an [`Actuation`](#SOSAActuation), or a [`Sample`](#SOSASample), typically through a [`Sensor`](#SOSASensor), [`Actuator`](#SOSAActuator) or [`Sampler`](#SOSASampler).  

| Domain Includes | sosa:Actuation, sosa:Observation, sosa:Sampling |
| --- | --- |
| Range Includes | sosa:Procedure |
| Sub property of Chain | sosa:madeBySensor o；ssn:implements；sosa:madeByActuator o；ssn:implements；sosa:madeBySampler o；ssn:implements |

<div class="buttonpanel">

\[[Show additional SSN axioms](#)\] \[[Hide additional SSN axioms](#)\] \[[Back to module overview and examples](#Procedures)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SSNimplements" class="section specterm ssn" about="ssn:implements" typeof="owl:ObjectProperty">

##### 4.8.2.3 [ssn:implements](#SSNimplements)

**IRI:** http://www.w3.org/ns/ssn/implements

**a OWL Object Property**

*implements* - Relation between an entity that implements a [`Procedure`](#SOSAProcedure) in some executable way and the [`Procedure`](#SOSAProcedure) (an algorithm, procedure or method).

|                     |                                                         |
|---------------------|---------------------------------------------------------|
| Inverse property of | [ssn:implementedBy](#SSNimplementedBy)                  |
| is Defined By       | [http://www.w3.org/ns/ssn/](https://www.w3.org/ns/ssn/) |

<div class="buttonpanel">

\[[Back to module overview and examples](#Procedures)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SSNimplementedBy" class="section specterm ssn" about="ssn:implementedBy" typeof="owl:ObjectProperty">

##### 4.8.2.4 [ssn:implementedBy](#SSNimplementedBy)

**IRI:** http://www.w3.org/ns/ssn/implementedBy

**a OWL Object Property**

*implemented by* - Relation between a [`Procedure`](#SOSAProcedure) (an algorithm, procedure or method) and an entity that implements that [`Procedure`](#SOSAProcedure) in some executable way.

|                     |                                                         |
|---------------------|---------------------------------------------------------|
| Inverse property of | [ssn:implements](#SSNimplements)                        |
| is Defined By       | [http://www.w3.org/ns/ssn/](https://www.w3.org/ns/ssn/) |

<div class="buttonpanel">

\[[Back to module overview and examples](#Procedures)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SSNhasInput" class="section specterm ssn" about="ssn:hasInput" typeof="owl:ObjectProperty">

##### 4.8.2.5 [ssn:hasInput](#SSNhasInput)

**IRI:** http://www.w3.org/ns/ssn/hasInput

**a OWL Object Property**

*has Input* - Relation between a [`Procedure`](#SOSAProcedure) and an [`Input`](#SSNInput) to it.

|               |                                                         |
|---------------|---------------------------------------------------------|
| is Defined By | [http://www.w3.org/ns/ssn/](https://www.w3.org/ns/ssn/) |

<div class="buttonpanel">

\[[Back to module overview and examples](#Procedures)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SSNInput" class="section specterm ssn" about="ssn:Input" typeof="owl:Class">

##### 4.8.2.6 [ssn:Input](#SSNInput)

**IRI:** http://www.w3.org/ns/ssn/Input

**a OWL Class**

*Input* - Any information that is provided to a [`Procedure`](#SOSAProcedure) for its use.

| Restrictions | inverse Of ssn:hasInput ONLY sosa:Procedure；inverse Of ssn:hasInput MIN 1 |
| --- | --- |
| is Defined By | http://www.w3.org/ns/ssn/ |

<div class="buttonpanel">

\[[Back to module overview and examples](#Procedures)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SSNhasOutput" class="section specterm ssn" about="ssn:hasOutput" typeof="owl:ObjectProperty">

##### 4.8.2.7 [ssn:hasOutput](#SSNhasOutput)

**IRI:** http://www.w3.org/ns/ssn/hasOutput

**a OWL Object Property**

*has Output* - Relation between a [`Procedure`](#SOSAProcedure) and an [`Output`](#SSNOutput) of it.

|               |                                                         |
|---------------|---------------------------------------------------------|
| is Defined By | [http://www.w3.org/ns/ssn/](https://www.w3.org/ns/ssn/) |

<div class="buttonpanel">

\[[Back to module overview and examples](#Procedures)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SSNOutput" class="section specterm ssn" about="ssn:Output" typeof="owl:Class">

##### 4.8.2.8 [ssn:Output](#SSNOutput)

**IRI:** http://www.w3.org/ns/ssn/Output

**a OWL Class**

*Output* - Any information that is reported from a [`Procedure`](#SOSAProcedure).

| Restrictions | inverse Of ssn:hasOutput ONLY sosa:Procedure；inverse Of ssn:hasOutput MIN 1 |
| --- | --- |
| is Defined By | http://www.w3.org/ns/ssn/ |

<div class="buttonpanel">

\[[Back to module overview and examples](#Procedures)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

</div>

</div>

<div id="Systems-and-their-Deployment" class="section">

### 4.9 Systems and their Deployment

<div id="Systems-and-their-Deployment-overview" class="section informative">

#### 4.9.1 Overview and examples

*This section is non-normative.*

<div>

The following figure provides an overview of the core classes and properties that are secifically related to modeling systems and their deployment. SOSA axioms are shown in green, while SSN-only axioms are shown in blue.


</div>

<div>

The following examples illustrate how the terms related to Systems and their Deployment can be used:

-   [DHT22 Description](#dht22-description)
-   [DHT22 Deployment](#dht22-deployment)

</div>

</div>

<div id="Systems-and-their-Deployment-specification" class="section">

#### 4.9.2 Specification

This section introduces the following classes and properties:

<div class="azlist">

[sosa:Platform](#SOSAPlatform), [sosa:hosts](#SOSAhosts), [sosa:isHostedBy](#SOSAisHostedBy), [ssn:System](#SSNSystem), [ssn:hasSubSystem](#SSNhasSubSystem), [ssn:Deployment](#SSNDeployment), [ssn:deployedSystem](#SSNdeployedSystem), [ssn:hasDeployment](#SSNhasDeployment), [ssn:deployedOnPlatform](#SSNdeployedOnPlatform), [ssn:inDeployment](#SSNinDeployment)

<div class="buttonpanel">

\[[Show all SOSA and SSN terms](#Systems-and-their-Deployment-specification)\] \[[Show only core SOSA terms](#Systems-and-their-Deployment-specification)\]

</div>

</div>

<div id="SOSAPlatform" class="section specterm sosa" about="sosa:Platform" typeof="owl:Class rdfs:Class">

##### 4.9.2.1 [sosa:Platform](#SOSAPlatform)

**IRI:** http://www.w3.org/ns/sosa/Platform

**a OWL Class**

*Platform* - A [`Platform`](#SOSAPlatform) is an entity that [`hosts`](#SOSAhosts) other entities, particularly [`Sensors`](#SOSASensor), [`Actuators`](#SOSAActuator), [`Samplers`](#SOSASampler), and other [`Platforms`](#SOSAPlatform).  

| Example | A post, buoy, vehicle, ship, aircraft, satellite, cell-phone, human or animal may act as Platforms for (technical or biological) Sensors or Actuators. |
| --- | --- |
| Restrictions | sosa:hosts ONLY ssn:System；ssn:inDeployment ONLY ssn:Deployment |

<div class="buttonpanel">

\[[Show additional SSN axioms](#)\] \[[Hide additional SSN axioms](#)\] \[[Back to module overview and examples](#Systems-and-their-Deployment)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SOSAhosts" class="section specterm sosa" about="sosa:hosts" typeof="owl:ObjectProperty">

##### 4.9.2.2 [sosa:hosts](#SOSAhosts)

**IRI:** http://www.w3.org/ns/sosa/hosts

**a OWL Object Property**

*hosts* - Relation between a [`Platform`](#SOSAPlatform) and a [`Sensor`](#SOSASensor), [`Actuator`](#SOSAActuator), [`Sampler`](#SOSASampler), or [`Platform`](#SOSAPlatform), hosted or mounted on it.  

|                       |                                                                                                                          |
|-----------------------|--------------------------------------------------------------------------------------------------------------------------|
| Domain Includes       | [sosa:Platform](#SOSAPlatform)                                                                                           |
| Range Includes        | [sosa:Actuator](#SOSAActuator), [sosa:Sensor](#SOSASensor), [sosa:Sampler](#SOSASampler), [sosa:Platform](#SOSAPlatform) |
| Inverse property of   | [sosa:isHostedBy](#SOSAisHostedBy)                                                                                       |
| Sub property of Chain |  [ssn:inDeployment](#SSNinDeployment) o [ssn:deployedSystem](#SSNdeployedSystem)                                         |

<div class="buttonpanel">

\[[Show additional SSN axioms](#)\] \[[Hide additional SSN axioms](#)\] \[[Back to module overview and examples](#Systems-and-their-Deployment)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SOSAisHostedBy" class="section specterm sosa" about="sosa:isHostedBy" typeof="owl:ObjectProperty">

##### 4.9.2.3 [sosa:isHostedBy](#SOSAisHostedBy)

**IRI:** http://www.w3.org/ns/sosa/isHostedBy

**a OWL Object Property**

*is hosted by* - Relation between a [`Sensor`](#SOSASensor), or [`Actuator`](#SOSAActuator), [`Sampler`](#SOSASampler), or [`Platform`](#SOSAPlatform), and the [`Platform`](#SOSAPlatform) that it is mounted on or hosted by.  

|                     |                                                                                                                          |
|---------------------|--------------------------------------------------------------------------------------------------------------------------|
| Domain Includes     | [sosa:Actuator](#SOSAActuator), [sosa:Sensor](#SOSASensor), [sosa:Sampler](#SOSASampler), [sosa:Platform](#SOSAPlatform) |
| Range Includes      | [sosa:Platform](#SOSAPlatform)                                                                                           |
| Inverse property of | [sosa:hosts](#SOSAhosts)                                                                                                 |

<div class="buttonpanel">

\[[Back to module overview and examples](#Systems-and-their-Deployment)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SSNSystem" class="section specterm ssn" about="ssn:System" typeof="owl:Class">

##### 4.9.2.4 [ssn:System](#SSNSystem)

**IRI:** http://www.w3.org/ns/ssn/System

**a OWL Class**

*System* - System is a unit of abstraction for pieces of infrastructure that implement [`Procedures`](#SOSAProcedure). A System may have components, its subsystems, which are other Systems.

| Restrictions | sosa:isHostedBy ONLY sosa:Platform；ssn:implements ONLY sosa:Procedure；ssn:hasSubSystem ONLY ssn:System；inverse Of ssn:hasSubSystem ONLY ssn:System；ssn:hasDeployment ONLY ssn:Deployment |
| --- | --- |
| is Defined By | http://www.w3.org/ns/ssn/ |

<div class="buttonpanel">

\[[Back to module overview and examples](#Systems-and-their-Deployment)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SSNhasSubSystem" class="section specterm ssn" about="ssn:hasSubSystem" typeof="owl:ObjectProperty">

##### 4.9.2.5 [ssn:hasSubSystem](#SSNhasSubSystem)

**IRI:** http://www.w3.org/ns/ssn/hasSubSystem

**a OWL Object Property**

*has subsystem* - Relation between a [`System`](#SSNSystem) and its component parts.

|               |                                                         |
|---------------|---------------------------------------------------------|
| is Defined By | [http://www.w3.org/ns/ssn/](https://www.w3.org/ns/ssn/) |

<div class="buttonpanel">

\[[Back to module overview and examples](#Systems-and-their-Deployment)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SSNDeployment" class="section specterm ssn" about="ssn:Deployment" typeof="owl:Class">

##### 4.9.2.6 [ssn:Deployment](#SSNDeployment)

**IRI:** http://www.w3.org/ns/ssn/Deployment

**a OWL Class**

*Deployment* - Describes the [`Deployment`](#SSNDeployment) of one or more [`Systems`](#SSNSystem) for a particular purpose. [`Deployment`](#SSNDeployment) may be done on a [`Platform`](#SOSAPlatform).

| Example | For example, a temperature Sensor deployed on a wall, or a whole network of Sensors deployed for an Observation campaign. |
| --- | --- |
| Restrictions | ssn:deployedSystem ONLY ssn:System；ssn:deployedOnPlatform ONLY sosa:Platform；ssn:forProperty ONLY ssn:Property |
| is Defined By | http://www.w3.org/ns/ssn/ |

<div class="buttonpanel">

\[[Back to module overview and examples](#Systems-and-their-Deployment)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SSNdeployedSystem" class="section specterm ssn" about="ssn:deployedSystem" typeof="owl:ObjectProperty">

##### 4.9.2.7 [ssn:deployedSystem](#SSNdeployedSystem)

**IRI:** http://www.w3.org/ns/ssn/deployedSystem

**a OWL Object Property**

*deployed system* - Relation between a [`Deployment`](#SSNDeployment) and a deployed [`System`](#SSNSystem).

|                     |                                                         |
|---------------------|---------------------------------------------------------|
| Inverse property of | [ssn:hasDeployment](#SSNhasDeployment)                  |
| is Defined By       | [http://www.w3.org/ns/ssn/](https://www.w3.org/ns/ssn/) |

<div class="buttonpanel">

\[[Back to module overview and examples](#Systems-and-their-Deployment)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SSNhasDeployment" class="section specterm ssn" about="ssn:hasDeployment" typeof="owl:ObjectProperty">

##### 4.9.2.8 [ssn:hasDeployment](#SSNhasDeployment)

**IRI:** http://www.w3.org/ns/ssn/hasDeployment

**a OWL Object Property**

*has deployment* - Relation between a [`System`](#SSNSystem) and a [`Deployment`](#SSNDeployment), recording that the [`System`](#SSNSystem) is deployed in that [`Deployment`](#SSNDeployment).

|                     |                                                         |
|---------------------|---------------------------------------------------------|
| Inverse property of | [ssn:deployedSystem](#SSNdeployedSystem)                |
| is Defined By       | [http://www.w3.org/ns/ssn/](https://www.w3.org/ns/ssn/) |

<div class="buttonpanel">

\[[Back to module overview and examples](#Systems-and-their-Deployment)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SSNdeployedOnPlatform" class="section specterm ssn" about="ssn:deployedOnPlatform" typeof="owl:ObjectProperty">

##### 4.9.2.9 [ssn:deployedOnPlatform](#SSNdeployedOnPlatform)

**IRI:** http://www.w3.org/ns/ssn/deployedOnPlatform

**a OWL Object Property**

*deployed on platform* - Relation between a [`Deployment`](#SSNDeployment) and the [`Platform`](#SOSAPlatform) on which the Systems are deployed.  

|                     |                                                         |
|---------------------|---------------------------------------------------------|
| Inverse property of | [ssn:inDeployment](#SSNinDeployment)                    |
| is Defined By       | [http://www.w3.org/ns/ssn/](https://www.w3.org/ns/ssn/) |

<div class="buttonpanel">

\[[Back to module overview and examples](#Systems-and-their-Deployment)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

<div id="SSNinDeployment" class="section specterm ssn" about="ssn:inDeployment" typeof="owl:ObjectProperty">

##### 4.9.2.10 [ssn:inDeployment](#SSNinDeployment)

**IRI:** http://www.w3.org/ns/ssn/inDeployment

**a OWL Object Property**

*in deployment* - Relation between a [`Platform`](#SOSAPlatform) and a [`Deployment`](#SSNDeployment), meaning that the `deployedSystems` of the [`Deployment`](#SSNDeployment) are hosted on the [`Platform`](#SOSAPlatform).

|                     |                                                                                                                  |
|---------------------|------------------------------------------------------------------------------------------------------------------|
| Example             | For example, a relation between a buoy and a [`Deployment`](#SSNDeployment) of several [`Sensors`](#SOSASensor). |
| Inverse property of | [ssn:deployedOnPlatform](#SSNdeployedOnPlatform)                                                                 |
| is Defined By       | [http://www.w3.org/ns/ssn/](https://www.w3.org/ns/ssn/)                                                          |

<div class="buttonpanel">

\[[Back to module overview and examples](#Systems-and-their-Deployment)\] \[[Back to top](#overview-of-classes-and-properties)\]

</div>

</div>

</div>

</div>

</div>

<div id="HorizontalSegmentation" class="section informative">

## 5. Horizontal Segmentation

*This section is non-normative.*

This section provides details on the currently available horizontal segmentation modules.

<div id="System-capabilities" class="section">

### 5.1 System Capabilities Module

The namespace for system capabilities, operating ranges, and survival ranges terms is http://www.w3.org/ns/ssn/systems/

The suggested prefix for the system capabilities, operating ranges, and survival ranges terms is ssn-system

An [ontology graph for this is available](https://www.w3.org/ns/ssn/System).

<div id="overview-and-examples" class="section informative">

#### 5.1.1 Overview and examples

*This section is non-normative.*

<div>

The following figure provides an overview on the core classes and properties that are specifically related to modeling System capabilities, operating ranges, and survival ranges, under given conditions.



</div>

<div>

The following examples illustrate how the terms related to System capabilities, operating ranges, and survival ranges can be used:

-   [DHT22 Description](#dht22-description)
-   [IP68 Smart Sensor](#ip68-smart-sensor)

</div>

</div>

<div id="specification" class="section">

#### 5.1.2 Specification

This section introduces the following classes and properties:

<div class="azlist">

[ssn-system:inCondition](#SSNSYSTEMinCondition), [ssn-system:Condition](#SSNSYSTEMCondition), [ssn-system:hasSystemCapability](#SSNSYSTEMhasSystemCapability), [ssn-system:SystemCapability](#SSNSYSTEMSystemCapability), [ssn-system:hasSystemProperty](#SSNSYSTEMhasSystemProperty), [ssn-system:SystemProperty](#SSNSYSTEMSystemProperty), [ssn-system:MeasurementRange](#SSNSYSTEMMeasurementRange), [ssn-system:ActuationRange](#SSNSYSTEMActuationRange), [ssn-system:Accuracy](#SSNSYSTEMAccuracy), [ssn-system:DetectionLimit](#SSNSYSTEMDetectionLimit), [ssn-system:Drift](#SSNSYSTEMDrift), [ssn-system:Frequency](#SSNSYSTEMFrequency), [ssn-system:Latency](#SSNSYSTEMLatency), [ssn-system:Precision](#SSNSYSTEMPrecision), [ssn-system:Resolution](#SSNSYSTEMResolution), [ssn-system:ResponseTime](#SSNSYSTEMResponseTime), [ssn-system:Selectivity](#SSNSYSTEMSelectivity), [ssn-system:Sensitivity](#SSNSYSTEMSensitivity), [ssn-system:hasOperatingRange](#SSNSYSTEMhasOperatingRange), [ssn-system:OperatingRange](#SSNSYSTEMOperatingRange), [ssn-system:hasOperatingProperty](#SSNSYSTEMhasOperatingProperty), [ssn-system:OperatingProperty](#SSNSYSTEMOperatingProperty), [ssn-system:MaintenanceSchedule](#SSNSYSTEMMaintenanceSchedule), [ssn-system:OperatingPowerRange](#SSNSYSTEMOperatingPowerRange) [ssn-system:hasSurvivalRange](#SSNSYSTEMhasSurvivalRange), [ssn-system:SurvivalRange](#SSNSYSTEMSurvivalRange), [ssn-system:hasSurvivalProperty](#SSNSYSTEMhasSurvivalProperty), [ssn-system:SurvivalProperty](#SSNSYSTEMSurvivalProperty) [ssn-system:SystemLifetime](#SSNSYSTEMSystemLifetime), [ssn-system:BatteryLifetime](#SSNSYSTEMBatteryLifetime) [ssn-system:qualityOfObservation](#SSNSYSTEMqualityOfObservation)

</div>

<div id="ssn-system" class="section specterm" about="ssn:System" typeof="owl:Class">

##### 5.1.2.1 [ssn:System](#SSNSystem)

**IRI:** http://www.w3.org/ns/ssn/System

**a OWL Class**

*System* - System is a unit of abstraction for pieces of infrastructure that implement [`Procedures`](#SOSAProcedure). A System may have components, its subsystems, which are other Systems.

| Additional Restrictions | ssn-system:hasSystemCapability ONLY ssn-system:SystemCapability；ssn-system:hasOperatingRange ONLY ssn-system:OperatingRange；ssn-system:hasSurvivalRange ONLY ssn-system:SurvivalRange |
| --- | --- |
| is Defined By | http://www.w3.org/ns/ssn/ |

<div class="buttonpanel">

\[[Back to module overview and examples](#System-capabilities)\]

</div>

</div>

<div id="SSNSYSTEMinCondition" class="section specterm" about="ssn-system:inCondition" typeof="owl:ObjectProperty">

##### 5.1.2.2 [ssn-system:inCondition](#SSNSYSTEMinCondition)

**IRI:** http://www.w3.org/ns/ssn/systems/inCondition

**a OWL Object Property**

*in condition* - Describes the prevailing environmental [`Conditions`](#SSNSYSTEMCondition) for [`SystemCapabilites`](#SSNSYSTEMSystemCapability), [`OperatingRanges`](#SSNSYSTEMOperatingRange) and [`SurvivalRanges`](#SSNSYSTEMSurvivalRange).

|               |                                                                                                                                     |
|---------------|-------------------------------------------------------------------------------------------------------------------------------------|
| Example       | Used for example to say that a [`Sensor`](#SOSASensor) has a particular accuracy in particular [`Conditions`](#SSNSYSTEMCondition). |
| is Defined By | [http://www.w3.org/ns/ssn/systems/](https://www.w3.org/ns/ssn/systems/)                                                             |

<div class="buttonpanel">

\[[Back to module overview and examples](#System-capabilities)\]

</div>

</div>

<div id="SSNSYSTEMCondition" class="section specterm" about="ssn-system:Condition" typeof="owl:Class">

##### 5.1.2.3 [ssn-system:Condition](#SSNSYSTEMCondition)

**IRI:** http://www.w3.org/ns/ssn/systems/Condition

**a OWL Class**

*Condition* - Used to specify ranges for qualities that act as [`Conditions`](#SSNSYSTEMCondition) on a Systems' operation.

|               |                                                                                                                                                                                                                                                      |
|---------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Example       | For example, wind speed of 10-60m/s may be used as the `Condition` on a [`SystemProperty`](#SSNSYSTEMSystemProperty), for example, to state that a [`Sensor`](#SOSASensor) has a particular [`Accuracy`](#SSNSYSTEMAccuracy) under that `Condition`. |
| Sub class of  | [ssn:Property](#SSNProperty)                                                                                                                                                                                                                         |
| is Defined By | [http://www.w3.org/ns/ssn/systems/](https://www.w3.org/ns/ssn/systems/)                                                                                                                                                                              |

<div class="buttonpanel">

\[[Back to module overview and examples](#System-capabilities)\]

</div>

</div>

<div id="SSNSYSTEMhasSystemCapability" class="section specterm" about="ssn-system:hasSystemCapability" typeof="owl:ObjectProperty">

##### 5.1.2.4 [ssn-system:hasSystemCapability](#SSNSYSTEMhasSystemCapability)

**IRI:** http://www.w3.org/ns/ssn/systems/hasSystemCapability

**a OWL Object Property**

*has system capability* - Relation from a [`System`](#SSNSystem) to a [`SystemCapability`](#SSNSYSTEMSystemCapability) describing the capabilities of the [`System`](#SSNSystem) under certain [`Conditions`](#SSNSYSTEMCondition).

|                 |                                                                         |
|-----------------|-------------------------------------------------------------------------|
| Sub property of | [ssn:hasProperty](#SSNhasProperty)                                      |
| is Defined By   | [http://www.w3.org/ns/ssn/systems/](https://www.w3.org/ns/ssn/systems/) |

<div class="buttonpanel">

\[[Back to module overview and examples](#System-capabilities)\]

</div>

</div>

<div id="SSNSYSTEMSystemCapability" class="section specterm" about="ssn-system:SystemCapability" typeof="owl:Class">

##### 5.1.2.5 [ssn-system:SystemCapability](#SSNSYSTEMSystemCapability)

**IRI:** http://www.w3.org/ns/ssn/systems/SystemCapability

**a OWL Class**

*System Capability* - Describes normal measurement, actuation, sampling properties such as accuracy, range, precision, etc. of a [`System`](#SSNSystem) under some specified [`Conditions`](#SSNSYSTEMCondition) such as a temperature range.  
The capabilities specified here are those that affect the primary purpose of the [`System`](#SSNSystem), while those in [`OperatingRange`](#SSNSYSTEMOperatingRange) represent the system's normal operating environment, including [`Conditions`](#SSNSYSTEMCondition) that don't affect the [`Observations`](#SOSAObservation) or the [`Actuations`](#SOSAActuation).

| Sub class of | ssn:Property |
| --- | --- |
| Restrictions | ssn:forProperty ONLY ssn:Property；ssn-system:hasSystemProperty ONLY ssn-system:SystemProperty；ssn-system:inCondition ONLY ssn-system:Condition；ssn-system:inCondition MIN 1；inverse Of ssn-system:hasSystemCapability ONLY ssn:System |
| is Defined By | http://www.w3.org/ns/ssn/systems/ |

<div class="buttonpanel">

\[[Back to module overview and examples](#System-capabilities)\]

</div>

</div>

<div id="SSNSYSTEMhasSystemProperty" class="section specterm" about="ssn-system:hasSystemProperty" typeof="owl:ObjectProperty">

##### 5.1.2.6 [ssn-system:hasSystemProperty](#SSNSYSTEMhasSystemProperty)

**IRI:** http://www.w3.org/ns/ssn/systems/hasSystemProperty

**a OWL Object Property**

*has system property* - Relation from an [`SystemCapability`](#SSNSYSTEMSystemCapability) of a [`System`](#SSNSystem) to a [`SystemProperty`](#SSNSYSTEMSystemProperty) describing the capabilities of the [`System`](#SSNSystem).

|                 |                                                                         |
|-----------------|-------------------------------------------------------------------------|
| Sub property of | [ssn:hasProperty](#SSNhasProperty)                                      |
| is Defined By   | [http://www.w3.org/ns/ssn/systems/](https://www.w3.org/ns/ssn/systems/) |

<div class="buttonpanel">

\[[Back to module overview and examples](#System-capabilities)\]

</div>

</div>

<div id="SSNSYSTEMSystemProperty" class="section specterm" about="ssn-system:SystemProperty" typeof="owl:Class">

##### 5.1.2.7 [ssn-system:SystemProperty](#SSNSYSTEMSystemProperty)

**IRI:** http://www.w3.org/ns/ssn/systems/SystemProperty

**a OWL Class**

*System Property* - An identifiable and observable characteristic that represents the [`System`](#SSNSystem)'s ability to operate its primary purpose: a [`Sensor`](#SOSASensor) to make [`Observations`](#SOSAObservation), an [`Actuator`](#SOSAActuator) to make [`Actuations`](#SOSAActuation), or a [`Sampler`](#SOSASampler) to make [`Sampling`](#SOSASampling).

| Sub class of | ssn:Property |
| --- | --- |
| Restrictions | inverse Of ssn-system:hasSystemProperty ONLY ssn-system:SystemCapability；inverse Of ssn-system:hasSystemProperty MIN 1 |
| is Defined By | http://www.w3.org/ns/ssn/systems/ |

<div class="buttonpanel">

\[[Back to module overview and examples](#System-capabilities)\]

</div>

</div>

<div id="SSNSYSTEMMeasurementRange" class="section specterm" about="ssn-system:MeasurementRange" typeof="owl:Class">

##### 5.1.2.8 [ssn-system:MeasurementRange](#SSNSYSTEMMeasurementRange)

**IRI:** http://www.w3.org/ns/ssn/systems/MeasurementRange

**a OWL Class**

*Measurement Range* - The set of values that the [`Sensor`](#SOSASensor) can return as the [`Result`](#SOSAResult) of an [`Observation`](#SOSAObservation) under the defined [`Conditions`](#SSNSYSTEMCondition) with the defined system properties.

|               |                                                                                                                                                                                                                |
|---------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Sub class of  | [ssn-system:SystemProperty](#SSNSYSTEMSystemProperty)                                                                                                                                                          |
| Restrictions  |  ***inverse Of*** [ssn-system:hasSystemProperty](#SSNSYSTEMhasSystemProperty) ***ONLY*** ***inverse Of*** [ssn-system:hasSystemCapability](#SSNSYSTEMhasSystemCapability) ***ONLY*** [sosa:Sensor](#SOSASensor)|
| is Defined By | [http://www.w3.org/ns/ssn/systems/](https://www.w3.org/ns/ssn/systems/)                                                                                                                                        |

<div class="buttonpanel">

\[[Back to module overview and examples](#System-capabilities)\]

</div>

</div>

<div id="SSNSYSTEMActuationRange" class="section specterm" about="ssn-system:ActuationRange" typeof="owl:Class">

##### 5.1.2.9 [ssn-system:ActuationRange](#SSNSYSTEMActuationRange)

**IRI:** http://www.w3.org/ns/ssn/systems/ActuationRange

**a OWL Class**

*Actuation Range* - The range of [`Property`](#SSNProperty) values that can be the [`Result`](#SOSAResult) of an [`Actuation`](#SOSAActuation) under the defined [`Conditions`](#SSNSYSTEMCondition).

|               |                                                                                                                                                                                                                    |
|---------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Sub class of  | [ssn-system:SystemProperty](#SSNSYSTEMSystemProperty)                                                                                                                                                              |
| Restriction   |  ***inverse Of*** [ssn-system:hasSystemProperty](#SSNSYSTEMhasSystemProperty) ***ONLY*** ***inverse Of*** [ssn-system:hasSystemCapability](#SSNSYSTEMhasSystemCapability) ***ONLY*** [sosa:Actuator](#SOSAActuator)|
| is Defined By | [http://www.w3.org/ns/ssn/systems/](https://www.w3.org/ns/ssn/systems/)                                                                                                                                            |

<div class="buttonpanel">

\[[Back to module overview and examples](#System-capabilities)\]

</div>

</div>

<div id="SSNSYSTEMAccuracy" class="section specterm" about="ssn-system:Accuracy" typeof="owl:Class">

##### 5.1.2.10 [ssn-system:Accuracy](#SSNSYSTEMAccuracy)

**IRI:** http://www.w3.org/ns/ssn/systems/Accuracy

**a OWL Class**

*Accuracy* - The closeness of agreement between the [`Result`](#SOSAResult) of an [`Observation`](#SOSAObservation) (resp. the command of an [`Actuation`](#SOSAActuation)) and the true value of the observed [`ObservableProperty`](#SOSAObservableProperty) (resp. of the acted on [`ActuatableProperty`](#SOSAActuatableProperty)) under the defined [`Conditions`](#SSNSYSTEMCondition).

|               |                                                                         |
|---------------|-------------------------------------------------------------------------|
| Sub class of  | [ssn-system:SystemProperty](#SSNSYSTEMSystemProperty)                   |
| is Defined By | [http://www.w3.org/ns/ssn/systems/](https://www.w3.org/ns/ssn/systems/) |

<div class="buttonpanel">

\[[Back to module overview and examples](#System-capabilities)\]

</div>

</div>

<div id="SSNSYSTEMDetectionLimit" class="section specterm" about="ssn-system:DetectionLimit" typeof="owl:Class">

##### 5.1.2.11 [ssn-system:DetectionLimit](#SSNSYSTEMDetectionLimit)

**IRI:** http://www.w3.org/ns/ssn/systems/DetectionLimit

**a OWL Class**

*Detection Limit* - An observed value for which the probability of falsely claiming the absence of a component in a material is beta, given a probability alpha of falsely claiming its presence.

|               |                                                                                                                                                                                                                |
|---------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Sub class of  | [ssn-system:SystemProperty](#SSNSYSTEMSystemProperty)                                                                                                                                                          |
| Restriction   |  ***inverse Of*** [ssn-system:hasSystemProperty](#SSNSYSTEMhasSystemProperty) ***ONLY*** ***inverse Of*** [ssn-system:hasSystemCapability](#SSNSYSTEMhasSystemCapability) ***ONLY*** [sosa:Sensor](#SOSASensor)|
| is Defined By | [http://www.w3.org/ns/ssn/systems/](https://www.w3.org/ns/ssn/systems/)                                                                                                                                        |

<div class="buttonpanel">

\[[Back to module overview and examples](#System-capabilities)\]

</div>

</div>

<div id="SSNSYSTEMDrift" class="section specterm" about="ssn-system:Drift" typeof="owl:Class">

##### 5.1.2.12 [ssn-system:Drift](#SSNSYSTEMDrift)

**IRI:** http://www.w3.org/ns/ssn/systems/Drift

**a OWL Class**

*Drift* - As a [`Sensor`](#SOSASensor) [`Property`](#SSNProperty): a continuous or incremental change in the reported values of [`Observations`](#SOSAObservation) over time for an unchanging [`Property`](#SSNProperty) under the defined [`Conditions`](#SSNSYSTEMCondition).  
As an [`Actuator`](#SOSAActuator) [`Property`](#SSNProperty): a continuous or incremental change in the true value of the acted on [`ActuatableProperty`](#SOSAActuatableProperty) over time for an unchanging command under the defined [`Conditions`](#SSNSYSTEMCondition).

|               |                                                                         |
|---------------|-------------------------------------------------------------------------|
| Sub class of  | [ssn-system:SystemProperty](#SSNSYSTEMSystemProperty)                   |
| is Defined By | [http://www.w3.org/ns/ssn/systems/](https://www.w3.org/ns/ssn/systems/) |

<div class="buttonpanel">

\[[Back to module overview and examples](#System-capabilities)\]

</div>

</div>

<div id="SSNSYSTEMFrequency" class="section specterm" about="ssn-system:Frequency" typeof="owl:Class">

##### 5.1.2.13 [ssn-system:Frequency](#SSNSYSTEMFrequency)

**IRI:** http://www.w3.org/ns/ssn/systems/Frequency

**a OWL Class**

*Frequency* - The smallest possible time between one [`Observation`](#SOSAObservation), [`Actuation`](#SOSAActuation), or [`Sampling`](#SOSASampling) and the next, under the defined [`Conditions`](#SSNSYSTEMCondition).

|               |                                                                         |
|---------------|-------------------------------------------------------------------------|
| Sub class of  | [ssn-system:SystemProperty](#SSNSYSTEMSystemProperty)                   |
| is Defined By | [http://www.w3.org/ns/ssn/systems/](https://www.w3.org/ns/ssn/systems/) |

<div class="buttonpanel">

\[[Back to module overview and examples](#System-capabilities)\]

</div>

</div>

<div id="SSNSYSTEMLatency" class="section specterm" about="ssn-system:Latency" typeof="owl:Class">

##### 5.1.2.14 [ssn-system:Latency](#SSNSYSTEMLatency)

**IRI:** http://www.w3.org/ns/ssn/systems/Latency

**a OWL Class**

*Latency* - The time between a command for an [`Observation`](#SOSAObservation) (resp. [`Actuation`](#SOSAActuation)) and the [`Sensor`](#SOSASensor) providing a [`Result`](#SOSAResult) (resp. the [`Actuator`](#SOSAActuator) operating the [`Actuation`](#SOSAActuation)), under the defined [`Conditions`](#SSNSYSTEMCondition).

|               |                                                                         |
|---------------|-------------------------------------------------------------------------|
| Sub class of  | [ssn-system:SystemProperty](#SSNSYSTEMSystemProperty)                   |
| is Defined By | [http://www.w3.org/ns/ssn/systems/](https://www.w3.org/ns/ssn/systems/) |

<div class="buttonpanel">

\[[Back to module overview and examples](#System-capabilities)\]

</div>

</div>

<div id="SSNSYSTEMPrecision" class="section specterm" about="ssn-system:Precision" typeof="owl:Class">

##### 5.1.2.15 [ssn-system:Precision](#SSNSYSTEMPrecision)

**IRI:** http://www.w3.org/ns/ssn/systems/Precision

**a OWL Class**

*Precision* - As a sensor capability: The closeness of agreement between replicate [`Observations`](#SOSAObservation) on an unchanged or similar quality value: i.e., a measure of a [`Sensor`](#SOSASensor)'s ability to consistently reproduce an [`Observation`](#SOSAObservation), under the defined [`Conditions`](#SSNSYSTEMCondition).  
As an actuator capability: The closeness of agreement between replicate [`Actuations`](#SOSAActuation) for an unchanged or similar command: i.e., a measure of an [`Actuator`](#SOSAActuator)'s ability to consistently reproduce an [`Actuations`](#SOSAActuation), under the defined [`Conditions`](#SSNSYSTEMCondition).

|               |                                                                         |
|---------------|-------------------------------------------------------------------------|
| Sub class of  | [ssn-system:SystemProperty](#SSNSYSTEMSystemProperty)                   |
| is Defined By | [http://www.w3.org/ns/ssn/systems/](https://www.w3.org/ns/ssn/systems/) |

<div class="buttonpanel">

\[[Back to module overview and examples](#System-capabilities)\]

</div>

</div>

<div id="SSNSYSTEMResolution" class="section specterm" about="ssn-system:Resolution" typeof="owl:Class">

##### 5.1.2.16 [ssn-system:Resolution](#SSNSYSTEMResolution)

**IRI:** http://www.w3.org/ns/ssn/systems/Resolution

**a OWL Class**

*Resolution* - As a [`Sensor`](#SOSASensor) [`Property`](#SSNProperty): the smallest difference in the value of a [`ObservableProperty`](#SOSAObservableProperty) being observed that would result in perceptably different values of [`Observation`](#SOSAObservation) [`Results`](#SOSAResult), under the defined [`Conditions`](#SSNSYSTEMCondition).  
As an [`Actuator`](#SOSAActuator) [`Property`](#SSNProperty): the smallest difference in the value of an [`Actuation`](#SOSAActuation) command that would result in a value change of the [`ActuatableProperty`](#SOSAActuatableProperty) being acted on, under the defined [`Conditions`](#SSNSYSTEMCondition).

|               |                                                                         |
|---------------|-------------------------------------------------------------------------|
| Sub class of  | [ssn-system:SystemProperty](#SSNSYSTEMSystemProperty)                   |
| is Defined By | [http://www.w3.org/ns/ssn/systems/](https://www.w3.org/ns/ssn/systems/) |

<div class="buttonpanel">

\[[Back to module overview and examples](#System-capabilities)\]

</div>

</div>

<div id="SSNSYSTEMResponseTime" class="section specterm" about="ssn-system:ResponseTime" typeof="owl:Class">

##### 5.1.2.17 [ssn-system:ResponseTime](#SSNSYSTEMResponseTime)

**IRI:** http://www.w3.org/ns/ssn/systems/ResponseTime

**a OWL Class**

*Response time* - As a [`Sensor`](#SOSASensor) [`Property`](#SSNProperty): the time between a (step) change in the value of an observed [`ObservableProperty`](#SOSAObservableProperty) and a [`Sensor`](#SOSASensor) (possibly with specified error) 'settling' on an observed value, under the defined [`Conditions`](#SSNSYSTEMCondition).  
As an [`Actuator`](#SOSAActuator) [`Property`](#SSNProperty): the time between a (step) change in the command of an [`Actuator`](#SOSAActuator) and the 'settling' of the value of the acted on [`ActuatableProperty`](#SOSAActuatableProperty), under the defined [`Conditions`](#SSNSYSTEMCondition).

|               |                                                                         |
|---------------|-------------------------------------------------------------------------|
| Sub class of  | [ssn-system:SystemProperty](#SSNSYSTEMSystemProperty)                   |
| is Defined By | [http://www.w3.org/ns/ssn/systems/](https://www.w3.org/ns/ssn/systems/) |

<div class="buttonpanel">

\[[Back to module overview and examples](#System-capabilities)\]

</div>

</div>

<div id="SSNSYSTEMSelectivity" class="section specterm" about="ssn-system:Selectivity" typeof="owl:Class">

##### 5.1.2.18 [ssn-system:Selectivity](#SSNSYSTEMSelectivity)

**IRI:** http://www.w3.org/ns/ssn/systems/Selectivity

**a OWL Class**

*Selectivity* - As a [`Sensor`](#SOSASensor) [`Property`](#SSNProperty): Selectivity is a [`Property`](#SSNProperty) of a [`Sensor`](#SOSASensor) whereby it provides observed values for one or more [`ObservableProperties`](#SOSAObservableProperty) such that the [`Result`](#SOSAResult) for each [`ObservableProperty`](#SOSAObservableProperty) are independent of other [`Properties`](#SSNProperty) in the [`FeatureOfInterest`](#SOSAFeatureOfInterest) being investigated, under the defined [`Conditions`](#SSNSYSTEMCondition).  
As an [`Actuator`](#SOSAActuator) [`Property`](#SSNProperty): Selectivity is a [`Property`](#SSNProperty) of an [`Actuator`](#SOSAActuator) whereby it acts on one or more [`ActuatableProperties`](#SOSAActuatableProperty) such as the [`Results`](#SOSAResult) for each [`ActuatableProperty`](#SOSAActuatableProperty) are independent of other [`Properties`](#SSNProperty) in the [`FeatureOfInterest`](#SOSAFeatureOfInterest) being acted on, under the defined [`Conditions`](#SSNSYSTEMCondition).

|               |                                                                         |
|---------------|-------------------------------------------------------------------------|
| Sub class of  | [ssn-system:SystemProperty](#SSNSYSTEMSystemProperty)                   |
| is Defined By | [http://www.w3.org/ns/ssn/systems/](https://www.w3.org/ns/ssn/systems/) |

<div class="buttonpanel">

\[[Back to module overview and examples](#System-capabilities)\]

</div>

</div>

<div id="SSNSYSTEMSensitivity" class="section specterm" about="ssn-system:Sensitivity" typeof="owl:Class">

##### 5.1.2.19 [ssn-system:Sensitivity](#SSNSYSTEMSensitivity)

**IRI:** http://www.w3.org/ns/ssn/systems/Sensitivity

**a OWL Class**

*Sensitivity* - As a [`Sensor`](#SOSASensor) [`Property`](#SSNProperty): Sensitivity is the quotient of the change in a [`Result`](#SOSAResult) of [`Observations`](#SOSAObservation) and the corresponding change in a value of an [`ObservableProperty`](#SOSAObservableProperty) being observed, under the defined [`Conditions`](#SSNSYSTEMCondition).  
As an [`Actuator`](#SOSAActuator) [`Property`](#SSNProperty): Sensitivity is the quotient of the change in a command of [`Actuation`](#SOSAActuation) and the corresponding change in a value of an [`ActuatableProperty`](#SOSAActuatableProperty) being acted on, under the defined [`Conditions`](#SSNSYSTEMCondition).

|               |                                                                         |
|---------------|-------------------------------------------------------------------------|
| Sub class of  | [ssn-system:SystemProperty](#SSNSYSTEMSystemProperty)                   |
| is Defined By | [http://www.w3.org/ns/ssn/systems/](https://www.w3.org/ns/ssn/systems/) |

<div class="buttonpanel">

\[[Back to module overview and examples](#System-capabilities)\]

</div>

</div>

<div id="SSNSYSTEMhasOperatingRange" class="section specterm" about="ssn-system:hasOperatingRange" typeof="owl:ObjectProperty">

##### 5.1.2.20 [ssn-system:hasOperatingRange](#SSNSYSTEMhasOperatingRange)

**IRI:** http://www.w3.org/ns/ssn/systems/hasOperatingRange

**a OWL Object Property**

*has operating range* - Relation from a [`System`](#SSNSystem) to an [`OperatingRange`](#SSNSYSTEMOperatingRange) describing the normal operating environment of the [`System`](#SSNSystem).

|                 |                                                                         |
|-----------------|-------------------------------------------------------------------------|
| Sub property of | [ssn:hasProperty](#SSNhasProperty)                                      |
| is Defined By   | [http://www.w3.org/ns/ssn/systems/](https://www.w3.org/ns/ssn/systems/) |

<div class="buttonpanel">

\[[Back to module overview and examples](#System-capabilities)\]

</div>

</div>

<div id="SSNSYSTEMOperatingRange" class="section specterm" about="ssn-system:OperatingRange" typeof="owl:Class">

##### 5.1.2.21 [ssn-system:OperatingRange](#SSNSYSTEMOperatingRange)

**IRI:** http://www.w3.org/ns/ssn/systems/OperatingRange

**a OWL Class**

*Operating Range* - Describes normal [`OperatingProperties`](#SSNSYSTEMOperatingProperty) of a [`System`](#SSNSystem) under some specified [`Conditions`](#SSNSYSTEMCondition). For example, to the power requirement or maintenance schedule of a `System` under a specified temperature range.  
In the absence of [`OperatingProperties`](#SSNSYSTEMOperatingProperty), it simply describes the [`Conditions`](#SSNSYSTEMCondition) in which a [`System`](#SSNSystem) is expected to operate.  
The [`System`](#SSNSystem) continues to operate as defined using [`SystemCapability`](#SSNSYSTEMSystemCapability). If, however, the [`OperatingProperty`](#SSNSYSTEMOperatingProperty) is violated, the System is operating 'out of operating range' and [`SystemCapability`](#SSNSYSTEMSystemCapability) specifications may no longer hold.

| Sub class of | ssn:Property |
| --- | --- |
| Restrictions: | ssn-system:hasOperatingProperty ONLY ssn-system:OperatingProperty；ssn-system:inCondition ONLY ssn-system:Condition；ssn-system:inCondition MIN 1；inverse Of ssn-system:hasOperatingRange ONLY ssn:System |
| is Defined By | http://www.w3.org/ns/ssn/systems/ |

<div class="buttonpanel">

\[[Back to module overview and examples](#System-capabilities)\]

</div>

</div>

<div id="SSNSYSTEMhasOperatingProperty" class="section specterm" about="ssn-system:hasOperatingProperty" typeof="owl:ObjectProperty">

##### 5.1.2.22 [ssn-system:hasOperatingProperty](#SSNSYSTEMhasOperatingProperty)

**IRI:** http://www.w3.org/ns/ssn/systems/hasOperatingProperty

**a OWL Object Property**

*has operating property* - Relation from an [`OperatingRange`](#SSNSYSTEMOperatingRange) of a [`System`](#SSNSystem) to an [`OperatingProperty`](#SSNSYSTEMOperatingProperty) describing the operating range of the [`System`](#SSNSystem).

|                 |                                                                         |
|-----------------|-------------------------------------------------------------------------|
| Sub property of | [ssn:hasProperty](#SSNhasProperty)                                      |
| is Defined By   | [http://www.w3.org/ns/ssn/systems/](https://www.w3.org/ns/ssn/systems/) |

<div class="buttonpanel">

\[[Back to module overview and examples](#System-capabilities)\]

</div>

</div>

<div id="SSNSYSTEMOperatingProperty" class="section specterm" about="ssn-system:OperatingProperty" typeof="owl:Class">

##### 5.1.2.23 [ssn-system:OperatingProperty](#SSNSYSTEMOperatingProperty)

**IRI:** http://www.w3.org/ns/ssn/systems/OperatingProperty

**a OWL Class**

*Operating Property* - An identifiable characteristic that represents how the [`System`](#SSNSystem) operates under the specified [`Conditions`](#SSNSYSTEMCondition). May describe power ranges, power sources, standard configurations, attachments and the like.

| Sub class of | ssn:Property |
| --- | --- |
| Restrictions | inverse Of ssn-system:hasOperatingProperty ONLY ssn-system:OperatingRange；inverse Of ssn-system:hasOperatingProperty MIN 1 |
| is Defined By | http://www.w3.org/ns/ssn/systems/ |

<div class="buttonpanel">

\[[Back to module overview and examples](#System-capabilities)\]

</div>

</div>

<div id="SSNSYSTEMMaintenanceSchedule" class="section specterm" about="ssn-system:MaintenanceSchedule" typeof="owl:Class">

##### 5.1.2.24 [ssn-system:MaintenanceSchedule](#SSNSYSTEMMaintenanceSchedule)

**IRI:** http://www.w3.org/ns/ssn/systems/MaintenanceSchedule

**a OWL Class**

*Maintenance Schedule* - Schedule of maintenance for a [`System`](#SSNSystem) in the specified [`Conditions`](#SSNSYSTEMCondition).

|               |                                                                         |
|---------------|-------------------------------------------------------------------------|
| Sub class of  | [ssn-system:OperatingProperty](#SSNSYSTEMOperatingProperty)             |
| is Defined By | [http://www.w3.org/ns/ssn/systems/](https://www.w3.org/ns/ssn/systems/) |

<div class="buttonpanel">

\[[Back to module overview and examples](#System-capabilities)\]

</div>

</div>

<div id="SSNSYSTEMOperatingPowerRange" class="section specterm" about="ssn-system:OperatingPowerRange" typeof="owl:Class">

##### 5.1.2.25 [ssn-system:OperatingPowerRange](#SSNSYSTEMOperatingPowerRange)

**IRI:** http://www.w3.org/ns/ssn/systems/OperatingPowerRange

**a OWL Class**

*Operating Power Range* - Power range in which [`System`](#SSNSystem) is expected to operate in the specified [`Conditions`](#SSNSYSTEMCondition).

|               |                                                                         |
|---------------|-------------------------------------------------------------------------|
| Sub class of  | [ssn-system:OperatingProperty](#SSNSYSTEMOperatingProperty)             |
| is Defined By | [http://www.w3.org/ns/ssn/systems/](https://www.w3.org/ns/ssn/systems/) |

<div class="buttonpanel">

\[[Back to module overview and examples](#System-capabilities)\]

</div>

</div>

<div id="SSNSYSTEMhasSurvivalRange" class="section specterm" about="ssn-system:hasSurvivalRange" typeof="owl:ObjectProperty">

##### 5.1.2.26 [ssn-system:hasSurvivalRange](#SSNSYSTEMhasSurvivalRange)

**IRI:** http://www.w3.org/ns/ssn/systems/hasSurvivalRange

**a OWL Object Property**

*has survival range* - Relation from a [`System`](#SSNSystem) to a [`SurvivalRange`](#SSNSYSTEMSurvivalRange).

|                 |                                                                         |
|-----------------|-------------------------------------------------------------------------|
| Sub property of | [ssn:hasProperty](#SSNhasProperty)                                      |
| is Defined By   | [http://www.w3.org/ns/ssn/systems/](https://www.w3.org/ns/ssn/systems/) |

<div class="buttonpanel">

\[[Back to module overview and examples](#System-capabilities)\]

</div>

</div>

<div id="SSNSYSTEMSurvivalRange" class="section specterm" about="ssn-system:SurvivalRange" typeof="owl:Class">

##### 5.1.2.27 [ssn-system:SurvivalRange](#SSNSYSTEMSurvivalRange)

**IRI:** http://www.w3.org/ns/ssn/systems/SurvivalRange

**a OWL Class**

*Survival Range* - Describes [`SurvivalProperties`](#SSNSYSTEMSurvivalProperty) of a [`System`](#SSNSystem) under some specified [`Conditions`](#SSNSYSTEMCondition). For example, the lifetime of a System under a specified temperature range.  
In the absence of [`SurvivalProperties`](#SSNSYSTEMSurvivalProperty), simply describes the [`Conditions`](#SSNSYSTEMCondition) a [`System`](#SSNSystem) can be exposed to without damage. For example, the temperature range a System can withstand before being considered damaged.  
The System continues to operate as defined using [`SystemCapability`](#SSNSYSTEMSystemCapability). If, however, the SurvivalRange is violated, the [`System`](#SSNSystem) is 'damaged' and [`SystemCapability`](#SSNSYSTEMSystemCapability) specifications may no longer hold.  

| Sub class of | ssn:Property |
| --- | --- |
| Restrictions | ssn-system:hasSurvivalProperty ONLY ssn-system:SurvivalProperty；ssn-system:inCondition ONLY ssn-system:Condition；ssn-system:inCondition MIN 1；inverse Of ssn-system:hasSurvivalRange ONLY ssn:System |
| is Defined By | http://www.w3.org/ns/ssn/systems/ |

<div class="buttonpanel">

\[[Back to module overview and examples](#System-capabilities)\]

</div>

</div>

<div id="SSNSYSTEMhasSurvivalProperty" class="section specterm" about="ssn-system:hasSurvivalProperty" typeof="owl:ObjectProperty">

##### 5.1.2.28 [ssn-system:hasSurvivalProperty](#SSNSYSTEMhasSurvivalProperty)

**IRI:** http://www.w3.org/ns/ssn/systems/hasSurvivalProperty

**a OWL Object Property**

*has survival property* - Relation from a [`SurvivalRange`](#SSNSYSTEMSurvivalRange) of a [`System`](#SSNSystem) to a [`SurvivalProperty`](#SSNSYSTEMSurvivalProperty) describing the survival range of the [`System`](#SSNSystem).

|                 |                                                                         |
|-----------------|-------------------------------------------------------------------------|
| Sub property of | [ssn:hasProperty](#SSNhasProperty)                                      |
| is Defined By   | [http://www.w3.org/ns/ssn/systems/](https://www.w3.org/ns/ssn/systems/) |

<div class="buttonpanel">

\[[Back to module overview and examples](#System-capabilities)\]

</div>

</div>

<div id="SSNSYSTEMSurvivalProperty" class="section specterm" about="ssn-system:SurvivalProperty" typeof="owl:Class">

##### 5.1.2.29 [ssn-system:SurvivalProperty](#SSNSYSTEMSurvivalProperty)

**IRI:** http://www.w3.org/ns/ssn/systems/SurvivalProperty

**a OWL Class**

*Survival Property* - An identifiable characteristic that represents the extent of the [`System`](#SSNSystem)'s useful life under the specified [`Conditions`](#SSNSYSTEMCondition). May describe for example total battery life or number of recharges, or, for [`Sensors`](#SOSASensor) that are used only a fixed number of times, the number of [`Observations`](#SOSAObservation) that can be made before the sensing capability is depleted.

| Sub class of | ssn:Property |
| --- | --- |
| Restrictions | inverse Of ssn-system:hasSurvivalProperty ONLY ssn-system:SurvivalRange；inverse Of ssn-system:hasSurvivalProperty MIN 1 |
| is Defined By | http://www.w3.org/ns/ssn/systems/ |

<div class="buttonpanel">

\[[Back to module overview and examples](#System-capabilities)\]

</div>

</div>

<div id="SSNSYSTEMSystemLifetime" class="section specterm" about="ssn-system:SystemLifetime" typeof="owl:Class">

##### 5.1.2.30 [ssn-system:SystemLifetime](#SSNSYSTEMSystemLifetime)

**IRI:** http://www.w3.org/ns/ssn/systems/SystemLifetime

**a OWL Class**

*System Lifetime* - Total useful life of a [`System`](#SSNSystem) (expressed as total life since manufacture, time in use, number of operations, etc.) in the specified [`Conditions`](#SSNSYSTEMCondition).

|               |                                                                         |
|---------------|-------------------------------------------------------------------------|
| Sub class of  | [ssn-system:SurvivalProperty](#SSNSYSTEMSurvivalProperty)               |
| is Defined By | [http://www.w3.org/ns/ssn/systems/](https://www.w3.org/ns/ssn/systems/) |

<div class="buttonpanel">

\[[Back to module overview and examples](#System-capabilities)\]

</div>

</div>

<div id="SSNSYSTEMBatteryLifetime" class="section specterm" about="ssn-system:BatteryLifetime" typeof="owl:Class">

##### 5.1.2.31 [ssn-system:BatteryLifetime](#SSNSYSTEMBatteryLifetime)

**IRI:** http://www.w3.org/ns/ssn/systems/BatteryLifetime

**a OWL Class**

*Battery Lifetime* - Total useful life of a [`System`](#SSNSystem)'s battery in the specified [`Conditions`](#SSNSYSTEMCondition).

|               |                                                                         |
|---------------|-------------------------------------------------------------------------|
| Sub class of  | [ssn-system:SurvivalProperty](#SSNSYSTEMSurvivalProperty)               |
| is Defined By | [http://www.w3.org/ns/ssn/systems/](https://www.w3.org/ns/ssn/systems/) |

<div class="buttonpanel">

\[[Back to module overview and examples](#System-capabilities)\]

</div>

</div>

<div id="SSNSYSTEMqualityOfObservation" class="section specterm" about="ssn-system:qualityOfObservation" typeof="owl:ObjectProperty">

##### 5.1.2.32 [ssn-system:qualityOfObservation](#SSNSYSTEMqualityOfObservation)

**IRI:** http://www.w3.org/ns/ssn/systems/qualityOfObservation

**a OWL Object Property**

*quality of observation* - Relation linking an [`Observation`](#SOSAObservation) to the adjudged quality of the [`Result`](#SOSAResult). This is complementary to the [`SystemCapability`](#SSNSYSTEMSystemCapability) information recorded for the [`Sensor`](#SOSASensor) that made the [`Observation`](#SOSAObservation).

|                 |                                                                         |
|-----------------|-------------------------------------------------------------------------|
| Sub property of | [ssn:hasProperty](#SSNhasProperty)                                      |
| is Defined By   | [http://www.w3.org/ns/ssn/systems/](https://www.w3.org/ns/ssn/systems/) |

<div class="buttonpanel">

\[[Back to module overview and examples](#System-capabilities)\]

</div>

</div>

</div>

</div>

<div id="Sample_Relations" class="section informative">

### 5.2 Sample Relations Module

*This section is non-normative.*

Samples are often related to other samples, by sub-sampling, topological relationships (stations along a traverse, pixels within an image, probe spots on a polished section, specimens retrieved within a borehole) or as parts of sample processing chains (crushing, splitting, dissecting, disolving). There are an essentially unlimited set of relationships between samples, so the nature of the relationship has its own class. This section describes a flexible model to describe such relationships between samples. The model is based on the [QualifiedRelation pattern](http://patterns.dataincubator.org/book/qualified-relation.html).

The namespace for Sample relationships terms is http://www.w3.org/ns/sosa/sampling/

The suggested prefix for the sample relationships namespace is sampling

An [ontology graph for this is available](https://www.w3.org/ns/sosa/sampling/).

The following figure provides an overview on the classes and properties that are specifically related to modeling Sample relationships.


<div id="sample_relationships_def" class="section">

#### 5.2.1 Sample Relationships Specification

This section introduces the following classes and properties:

<div class="azlist">

[sampling:RelationshipNature](#SAMPRelationshipNature), [sampling:hasSampleRelationship](#SAMPhasSampleRelationship), [sampling:natureOfRelationship](#SAMPnatureOfRelationship), [sampling:relatedSample](#SAMPrelatedSample)

</div>

<div id="SAMPRelationshipNature" class="section specterm" about="sampling:RelationshipNature" typeof="owl:Class">

##### 5.2.1.1 [sampling:RelationshipNature](#SAMPRelationshipNature)

**IRI:** http://www.w3.org/ns/sosa/sampling/RelationshipNature

**a OWL Class**

*Nature of relationship (between samples)* - Members of this class indicate the nature of a relationship between two [`Samples.`](#SOSASample)

| Sub class of | skos:Concept |
| --- | --- |
| Examples | Adjacent flight-line；Females；Juveniles；Males；Pixel within image or scene；Probe spot on polished specimen；Specimen taken from borehole；Split of core sample；Station along a traverse；Sub-sample with grain size smaller than specified seive mesh |
| is Defined By | http://www.w3.org/ns/sosa/sampling/ |

<div class="buttonpanel">

\[[Back to module overview](#Sample_Relations)\]

</div>

</div>

<div id="SAMPSampleRelationship" class="section specterm" about="sampling:SampleRelationship" typeof="owl:Class">

##### 5.2.1.2 [sampling:SampleRelationship](#SAMPSampleRelationship)

**IRI:** http://www.w3.org/ns/sosa/sampling/SampleRelationship

**a OWL Class**

*Sample relationship* - Members of this class represent a relationship between a [`Sample`](#SOSASample) and another.

|               |                                                                             |
|---------------|-----------------------------------------------------------------------------|
| is Defined By | [http://www.w3.org/ns/sosa/sampling/](https://www.w3.org/ns/sosa/sampling/) |

<div class="buttonpanel">

\[[Back to module overview](#Sample_Relations)\]

</div>

</div>

<div id="SAMPhasSampleRelationship" class="section specterm" about="sampling:hasSampleRelationship" typeof="owl:ObjectProperty">

##### 5.2.1.3 [sampling:hasSampleRelationship](#SAMPhasSampleRelationship)

**IRI:** http://www.w3.org/ns/sosa/sampling/hasSampleRelationship

**a OWL Object Property**

*has sample relationship* - Links a sample to a [`Sample Relationship`](#SAMPSampleRelationship) (which links to a related [`Sample`](#SOSASample)).  

|                 |                                                                             |
|-----------------|-----------------------------------------------------------------------------|
| Domain Includes | [sosa:Sample](#SOSASample)                                                  |
| Range Includes  | [sampling:SampleRelationship](#SAMPSampleRelationship)                      |
| is Defined By   | [http://www.w3.org/ns/sosa/sampling/](https://www.w3.org/ns/sosa/sampling/) |

<div class="buttonpanel">

\[[Back to module overview](#Sample_Relations)\]

</div>

</div>

<div id="SAMPnatureOfRelationship" class="section specterm" about="sampling:natureOfRelationship" typeof="owl:ObjectProperty">

##### 5.2.1.4 [sampling:natureOfRelationship](#SAMPnatureOfRelationship)

**IRI:** http://www.w3.org/ns/sosa/sampling/natureOfRelationship

**a OWL Object Property**

*nature of (sample) relationship* - Links a [`Sample Relationship`](#SAMPSampleRelationship) to an indication of the nature of the relationship.  

|                 |                                                                             |
|-----------------|-----------------------------------------------------------------------------|
| Domain Includes | [sampling:SampleRelationship](#SAMPSampleRelationship)                      |
| Range Includes  | [sampling:SampleRelationship](#SAMPRelationshipNature)                      |
| is Defined By   | [http://www.w3.org/ns/sosa/sampling/](https://www.w3.org/ns/sosa/sampling/) |

<div class="buttonpanel">

\[[Back to module overview](#Sample_Relations)\]

</div>

</div>

<div id="SAMPrelatedSample" class="section specterm" about="sampling:relatedSample" typeof="owl:ObjectProperty">

##### 5.2.1.5 [sampling:relatedSample](#SAMPrelatedSample)

**IRI:** http://www.w3.org/ns/sosa/sampling/relatedSample

**a OWL Object Property**

*related sample* - Links a [`Sample Relationship`](#SAMPSampleRelationship) to the related [`Sample.`](#SOSASample)  

|                 |                                                                             |
|-----------------|-----------------------------------------------------------------------------|
| Domain Includes | [sampling:SampleRelationship](#SAMPSampleRelationship)                      |
| Range Includes  | [sosa:Sample](#SOSASample)                                                  |
| is Defined By   | [http://www.w3.org/ns/sosa/sampling/](https://www.w3.org/ns/sosa/sampling/) |

<div class="buttonpanel">

\[[Back to module overview](#Sample_Relations)\]

</div>

</div>

</div>

</div>

</div>

<div id="VerticalSegmentation" class="section">

## 6. Vertical Segmentation

This section introduces the specifications for the vertical segmentation modules that align SOSA and SSN to a variety of related ontologies and specifications.

<div id="DUL_Alignment" class="section informative">

### 6.1 Dolce-Ultralite Alignment Module

*This section is non-normative.*

This section introduces the alignment of SSN to the DOLCE UltraLite upper ontology (DUL) which is the core dependency of the previous version of SSN. This serves to axiomatically clarify the intended meaning of SSN terms and will assist SSN users wishing to interoperate with other DUL-aligned ontologies. It is also imported in the SSNX alignment module that aligns SSN to the previous version of SSN. Note, however, that the DUL alignment can be used independently to align SSN with more generic concepts/properties of DUL.

The DUL alignment, known as "ssn-dul" is available at [http://www.w3.org/ns/ssn/dul](https://www.w3.org/ns/ssn/dul).

<div id="DUL_Alignment-namespaces" class="section informative">

#### 6.1.1 Namespaces

*This section is non-normative.*

The following namespace prefixes are used in the alignment to SOSA and SSN

|        |                                                                                                                 |
|--------|-----------------------------------------------------------------------------------------------------------------|
| Prefix | Namespace                                                                                                       |
| sosa:  | [http://www.w3.org/ns/sosa/](https://www.w3.org/ns/sosa/)                                                       |
| ssn:   | [http://www.w3.org/ns/ssn/](https://www.w3.org/ns/ssn/)                                                         |
| dul:   | [http://www.ontologydesignpatterns.org/ont/dul/DUL.owl#](http://www.ontologydesignpatterns.org/ont/dul/DUL.owl) |

</div>

<div id="DUL-Classes-Alignment" class="section informative">

#### 6.1.2 Class Alignments

*This section is non-normative.*

The following classes in SOSA and SSN can be aligned via a subclass relation as follows.

|                  |             |             |
|------------------|-------------|-------------|
| sosa:Procedure   | subclass of | dul:Method  |
| sosa:Sensor      | subclass of | dul:Object  |
| sosa:Observation | subclass of | dul:Event   |
| ssn:Property     | subclass of | dul:Quality |
| ssn:Stimulus     | subclass of | dul:Event   |
| ssn:System       | subclass of | dul:Object  |
| sosa:Platform    | subclass of | dul:Object  |
| ssn:Deployment   | subclass of | dul:Event   |

For more complex alignments, the axiomatic alignments are defined as follows.

|                                                                           |             |                                                           |
|---------------------------------------------------------------------------|-------------|-----------------------------------------------------------|
| sosa:FeatureOfInterest                                                    | subclass of | owl:unionOf ( dul:Event dul:Object dul:InformationEntity) |
| sosa:Result                                                               | subclass of | owl:unionOf ( dul:Region dul:Object )                     |
| (not (oldssn:Observation)) and (old-ssn:observationResult some owl:Thing) | subclass of | sosa:Observation                                          |

</div>

<div id="DUL_Alignment_property" class="section informative">

#### 6.1.3 Property Alignments

*This section is non-normative.*

Additional alignments from SOSA/SSN to DUL properties are defined as follows.

|                        |                 |                    |
|------------------------|-----------------|--------------------|
| ssn:hasProperty        | sub-property of | dul:hasQuality     |
| ssn:isPropertyOf       | sub-property of | dul:isQualityOf    |
| sosa:hosts             | sub-property of | dul:isLocationOf   |
| sosa:isHostedBy        | sub-property of | dul:hasLocation    |
| ssn:implementedBy      | sub-property of | dul:describes      |
| ssn:implements         | sub-property of | dul:isDescribedBy  |
| sosa:usedProcedure     | sub-property of | dul:hasParticipant |
| sosa:madeObservation   | sub-property of | dul:associatedWith |
| sosa:madeBySensor      | sub-property of | dul:associatedWith |
| sosa:observedProperty  | sub-property of | dul:associatedWith |
| sosa:hasResult         | sub-property of | dul:associatedWith |
| sosa:phenomenonTime    | sub-property of | dul:hasRegion      |
| ssn:hasSubSystem       | sub-property of | dul:hasPart        |
| ssn:deployedOnPlatform | sub-property of | dul:associatedWith |
| ssn:deployedSystem     | sub-property of | dul:associatedWith |
| ssn:hasDeployment      | sub-property of | dul:associatedWith |
| ssn:inDeployment       | sub-property of | dul:associatedWith |

</div>

</div>

<div id="SSNX_Alignment" class="section informative">

### 6.2 SSNX Alignment Module

*This section is non-normative.*

This section formally relates the SSN ontology to the previous version of SSN that was published by the SSN-XG ("old SSN"). This may be useful for backward-compatibility and transition purposes. While the namespaces for SSN and DUL have changed since the SSN-XG first published the old SSN, the SSN alignment, known as "SSN-SSNX" is available at [http://www.w3.org/2017/01/ssn-ssnx/](https://www.w3.org/2017/01/ssn-ssnx/). Note that SSN-SSNX imports SSN-DUL.

<div id="SSNX" class="section informative">

#### 6.2.1 Namespaces

*This section is non-normative.*

The following namespace prefixes are used in the alignment to SOSA and SSN

|         |                                                                         |
|---------|-------------------------------------------------------------------------|
| Prefix  | Namespace                                                               |
| sosa:   | [http://www.w3.org/ns/sosa/](https://www.w3.org/ns/sosa/)               |
| ssn:    | [http://www.w3.org/ns/ssn/](https://www.w3.org/ns/ssn/)                 |
| oldssn: | [http://purl.oclc.org/NET/ssnx/ssn#](http://purl.oclc.org/NET/ssnx/ssn) |

</div>

<div id="SSNX-Classes-Alignment" class="section informative">

#### 6.2.2 Class Alignments

*This section is non-normative.*

The primary classes from SSN-XG have direct equivalent classes in SOSA and SSN as shown below.

|                            |                  |                                |
|----------------------------|------------------|--------------------------------|
| oldssn:FeatureOfInterest   | equivalent class | sosa:FeatureOfInterest         |
| oldssn:Property            | equivalent class | ssn:Property                   |
| oldssn:System              | equivalent class | ssn:System                     |
| oldssn:Platform            | equivalent class | sosa:Platform                  |
| oldssn:Input               | equivalent class | ssn:Input                      |
| oldssn:Output              | equivalent class | ssn:Output                     |
| oldssn:Stimulus            | equivalent class | ssn:Stimulus                   |
| oldssn:MeasurementRange    | equivalent class | ssn-system:MeasurementRange    |
| oldssn:Sensor              | equivalent class | sosa:Sensor                    |
| oldssn:Condition           | equivalent class | ssn-system:Condition           |
| oldssn:Precision           | equivalent class | ssn-system:Precision           |
| oldssn:Sensitivity         | equivalent class | ssn-system:Sensitivity         |
| oldssn:OperatingProperty   | equivalent class | ssn-system:OperatingProperty   |
| oldssn:MaintenanceSchedule | equivalent class | ssn-system:MaintenanceSchedule |
| oldssn:OperatingPowerRange | equivalent class | ssn-system:OperatingPowerRange |
| oldssn:SurvivalProperty    | equivalent class | ssn-system:SurvivalProperty    |
| oldssn:BatteryLifetime     | equivalent class | ssn-system:BatteryLifetime     |
| oldssn:SystemLifetime      | equivalent class | ssn-system:SystemLifetime      |

The following classes in SOSA and SSN are interpreted as superclasses of the corresponding ones in SSN-XG.

|                            |             |                           |
|----------------------------|-------------|---------------------------|
| oldssn:Device              | subclass of | sosa:Platform; ssn:System |
| oldssn:Sensing             | subclass of | sosa:Procedure            |
| oldssn:ObservationValue    | subclass of | sosa:Result               |
| oldssn:MeasurementProperty | subclass of | ssn-system:SystemProperty |
| oldssn:Accuracy            | subclass of | ssn-system:Accuracy       |
| oldssn:DetectionLimit      | subclass of | ssn-system:DetectionLimit |
| oldssn:Drift               | subclass of | ssn-system:Drift          |
| oldssn:Frequency           | subclass of | ssn-system:Frequency      |
| oldssn:Latency             | subclass of | ssn-system:Latency        |
| oldssn:Resolution          | subclass of | ssn-system:Resolution     |
| oldssn:ResponseTime        | subclass of | ssn-system:ResponseTime   |
| oldssn:Selectivity         | subclass of | ssn-system:Selectivity    |

The more complex aligments of SSN-XG classes are expressed as combinations of axiomatic statements as follows.

|                              |                  |                                                                                                                                                                 |
|------------------------------|------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------|
| oldssn:Process               | equivalent class | sosa:Procedure                                                                                                                                                  |
|                              | subclass of      | \[ a owl:Restriction ; owl:onProperty oldssn:hasOutput ; owl:someValuesFrom oldssn:Output \]                                                                    |
|                              | subclass of      | \[ a owl:Restriction ; owl:onProperty oldssn:hasInput ; owl:allValuesFrom oldssn:Input \]                                                                       |
|                              | subclass of      | \[ a owl:Restriction ; owl:onProperty oldssn:hasOutput ; owl:allValuesFrom oldssn:Output \]                                                                     |
| oldssn:Observation           | subclass of      | \[ a owl:Restriction ; owl:onProperty oldssn:featureOfInterest ; owl:allValuesFrom oldssn:FeatureOfInterest \]                                                  |
|                              | subclass of      | \[ a owl:Restriction ; owl:onProperty oldssn:observationResult ; owl:allValuesFrom oldssn:SensorOutput \]                                                       |
|                              | subclass of      | \[ a owl:Restriction ; owl:onProperty oldssn:observedBy ; owl:allValuesFrom oldssn:Sensor \]                                                                    |
|                              | subclass of      | \[ a owl:Restriction ; owl:onProperty oldssn:observedProperty ; owl:allValuesFrom oldssn:Property \]                                                            |
|                              | subclass of      | \[ a owl:Restriction ; owl:onProperty oldssn:sensingMethodUsed ; owl:allValuesFrom oldssn:Sensing \]                                                            |
|                              | subclass of      | \[ a owl:Restriction ; owl:onProperty oldssn:observationResultTime ; owl:minCardinality "0"^^xsd:nonNegativeInteger \]                                          |
|                              | subclass of      | \[ a owl:Restriction ; owl:onProperty oldssn:observationSamplingTime ; owl:minCardinality "0"^^xsd:nonNegativeInteger \]                                        |
|                              | subclass of      | \[ a owl:Restriction ; owl:onProperty oldssn:qualityOfObservation ; owl:minCardinality "0"^^xsd:nonNegativeInteger \]                                           |
|                              | subclass of      | \[ a owl:Restriction ; owl:onProperty oldssn:featureOfInterest ; owl:qualifiedCardinality "1"^^xsd:nonNegativeInteger ; owl:onClass oldssn:FeatureOfInterest \] |
|                              | subclass of      | \[ a owl:Restriction ; owl:onProperty oldssn:observedBy ; owl:qualifiedCardinality "1"^^xsd:nonNegativeInteger ; owl:onClass oldssn:Sensor \]                   |
|                              | subclass of      | \[ a owl:Restriction ; owl:onProperty oldssn:observedProperty ; owl:qualifiedCardinality "1"^^xsd:nonNegativeInteger ; owl:onClass oldssn:Property \]           |
|                              | subclass of      | \[ a owl:Restriction ; owl:onProperty oldssn:sensingMethodUsed ; owl:qualifiedCardinality "1"^^xsd:nonNegativeInteger ; owl:onClass oldssn:Sensing \]           |
| oldssn:SensorOutput          | subclass of      | sosa:Result                                                                                                                                                     |
|                              | subclass of      | \[ a owl:Restriction ; owl:onProperty oldssn:hasValue ; owl:someValuesFrom oldssn:ObservationValue \]                                                           |
|                              | subclass of      | \[ a owl:Restriction ; owl:onProperty oldssn:isProducedBy ; owl:someValuesFrom oldssn:Sensor \]                                                                 |
| oldssn:ObservationValue      | subclass of      | sosa:Result                                                                                                                                                     |
|                              | subclass of      | \[ a owl:Restriction ; owl:onProperty dul:isRegionFor ; owl:someValuesFrom oldssn:SensorOutput \]                                                               |
| oldssn:Deployment            | equivalent class | ssn:Deployment                                                                                                                                                  |
|                              | subclass of      | \[ a owl:Restriction ; owl:onProperty oldssn:deployedOnPlatform ; owl:allValuesFrom oldssn:Platform \]                                                          |
|                              | subclass of      | \[ a owl:Restriction ; owl:onProperty oldssn:deployedSystem ; owl:allValuesFrom oldssn:System \]                                                                |
| oldssn:MeasurementCapability | subclass of      | ssn-system:SystemCapability                                                                                                                                     |
|                              | subclass of      | \[ a owl:Restriction ; owl:onProperty oldssn:forProperty ; owl:allValuesFrom oldssn:Property \]                                                                 |
|                              | subclass of      | \[ a owl:Restriction ; owl:onProperty oldssn:hasMeasurementProperty ; owl:allValuesFrom oldssn:MeasurementProperty \]                                           |
|                              | subclass of      | \[ a owl:Restriction ; owl:onProperty oldssn:inCondition ; owl:allValuesFrom oldssn:Condition \]                                                                |
| oldssn:OperatingRange        | equivalent class | ssn-system:OperatingRange                                                                                                                                       |
|                              | subclass of      | \[ a owl:Restriction ; owl:onProperty oldssn:hasOperatingProperty ; owl:allValuesFrom oldssn:OperatingProperty \]                                               |
|                              | subclass of      | \[ a owl:Restriction ; owl:onProperty oldssn:inCondition ; owl:allValuesFrom oldssn:Condition \]                                                                |
| oldssn:SurvivalRange         | equivalent class | ssn-system:SurvivalRange                                                                                                                                        |
|                              | subclass of      | \[ a owl:Restriction ; owl:onProperty oldssn:hasSurvivalProperty ; owl:allValuesFrom oldssn:SurvivalProperty \]                                                 |
|                              | subclass of      | \[ a owl:Restriction ; owl:onProperty oldssn:inCondition ; owl:allValuesFrom oldssn:Condition \]                                                                |

</div>

<div id="SSNX_Alignment_property" class="section informative">

#### 6.2.3 Property Alignments

*This section is non-normative.*

The following properties from SSN-XG have direct equivalent properties in SOSA and SSN.

|                                |                     |                                 |
|--------------------------------|---------------------|---------------------------------|
| oldssn:hasProperty             | equivalent property | ssn:hasProperty                 |
| oldssn:isPropertyOf            | equivalent property | ssn:isPropertyOf                |
| oldssn:attachedSystem          | equivalent property | sosa:hosts                      |
| oldssn:onPlatform              | equivalent property | sosa:isHostedBy                 |
| oldssn:hasInput                | equivalent property | ssn:hasInput                    |
| oldssn:hasOutput               | equivalent property | ssn:hasOutput                   |
| oldssn:implements              | equivalent property | ssn:implements                  |
| oldssn:implementedBy           | equivalent property | ssn:implementedBy               |
| oldssn:sensingMethodUsed       | equivalent property | sosa:usedProcedure              |
| oldssn:featureOfInterest       | equivalent property | sosa:hasFeatureOfInterest       |
| oldssn:madeObservation         | equivalent property | sosa:madeObservation            |
| oldssn:observedBy              | equivalent property | sosa:madeBySensor               |
| oldssn:observedProperty        | equivalent property | sosa:observedProperty           |
| oldssn:detects                 | equivalent property | ssn:detects                     |
| oldssn:isProxyFor              | equivalent property | ssn:isProxyFor                  |
| oldssn:hasValue                | equivalent property | sosa:hasResult                  |
| oldssn:isProducedBy            | equivalent property | sosa:isResultOf                 |
| oldssn:observationResult       | equivalent property | sosa:hasResult                  |
| oldssn:observationSamplingTime | equivalent property | sosa:phenomenonTime             |
| oldssn:qualityOfObservation    | equivalent property | ssn-system:qualityOfObservation |
| oldssn:hasSubSystem            | equivalent property | ssn:hasSubSystem                |
| oldssn:deployedOnPlatform      | equivalent property | ssn:deployedOnPlatform          |
| oldssn:deployedSystem          | equivalent property | ssn:deployedSystem              |
| oldssn:hasDeployment           | equivalent property | ssn:hasDeployment               |
| oldssn:inDeployment            | equivalent property | ssn:inDeployment                |
| oldssn:forProperty             | equivalent property | ssn:forProperty                 |
| oldssn:inCondition             | equivalent property | ssn-system:inCondition          |
| oldssn:hasSurvivalRange        | equivalent property | ssn-system:hasSurvivalRange     |
| oldssn:hasSurvivalProperty     | equivalent property | ssn-system:hasSurvivalProperty  |
| oldssn:hasOperatingRange       | equivalent property | ssn-system:hasOperatingRange    |
| oldssn:hasOperatingProperty    | equivalent property | ssn-system:hasOperatingProperty |

Additional alignments from SSG-XG properties to SOSA and SSN are defined as follows.

|                                 |                 |                                |
|---------------------------------|-----------------|--------------------------------|
| oldssn:hasMeasurementCapability | sub-property of | ssn-system:hasSystemCapability |
| oldssn:hasMeasurementProperty   | sub-property of | ssn-system:hasSystemProperty   |
| oldssn:hasSurvivalRange         | sub-property of | sosa:hasResult                 |

The more complicated alignments are presented in combination with the property-chain axioms as follows.

|                 |                      |                                                        |
|-----------------|----------------------|--------------------------------------------------------|
| oldssn:observes | equivalent property  | sosa:observes                                          |
|                 | property chain axiom | ( oldssn:hasMeasurementCapability oldssn:forProperty ) |
|                 | property chain axiom | ( oldssn:madeObservation oldssn:observedProperty )     |

</div>

</div>

<div id="OM_Alignment" class="section normative">

### 6.3 O&M Alignment Module

This section introduces the alignment of SOSA/SSN to OGC Observations and Measurements \[[OandM](#bib-OandM)\] (also known as ISO 19156:2011).

The XML implementation of O&M \[[OMXML](#bib-OMXML)\] is used for the payload for Sensor Observation Services, of which there are many operational deployments. Integration of these with observation data formalized using SOSA and SSN is highly desirable, and would be expected to significantly enrich the set of resources represented using SOSA/SSN. The alignment presented here provides a basis for transforming OM-XML data into RDF resources or OWL individuals according to the SOSA/SSN ontologies.

<div id="OM_Alignment_UML_URI" class="section normative">

#### 6.3.1 Identifying the UML elements

O&M is specified as a UML model, following the patterns specified in ISO 19109 Geographic Information - Rules for Application Schema \[[ISO-19109](#bib-ISO-19109)\]. This means that the classes represent concepts from the application domain, so can be approximately equated with classes in an ontology.

An OWL implementation of O&M may be generated by explicit translation of the UML following rules specified in \[[ISO-19150-2](#bib-ISO-19150-2)\] - see \[[OM-Heavy](#bib-OM-Heavy)\]. This translation generates an RDF entity denoted by a URI for every class, class attribute, and association-role from the original O&M UML model. The form of the URIs is also specified in \[[ISO-19150-2](#bib-ISO-19150-2)\], and appear explicitly in the [official OWL implementation of ISO 19156 (O&M) maintained by the ISO/TC 211 Group on Ontology Management](https://github.com/ISO-TC211/GOM/tree/master/isotc211_GOM_harmonizedOntology/19156/2011). These URIs are therefore convenient identifiers for elements of the O&M in a formal alignment.

The explicit translation from the UML model comes at the cost of a large set of dependencies on similar OWL translations of other UML models from the ISO 19100 series standards. Furthermore, the ontology structure reflects artefacts of the UML-style of modeling. This implementation *may* introduce entailments that are inconsistent with SOSA/SSN (though no inconsistencies have been identified yet) so it is important to understand that use of these URIs here are principally intended to denote the original UML classes and properties, rather than this OWL implementation.

NOTE: In response to the complexity of the explicit translation, a handcrafted version in more idiomatic OWL, without the dependencies, is also available \[[OM-Lite](#bib-OM-Lite)\].

NOTE: At time of writing, the ISO-specified URIs do not de-reference. However, ISO/TC 211 are currently developing a publication system to enable this and thus the use of these URIs as Linked Data.

</div>

<div id="OM_Alignment_ns" class="section normative">

#### 6.3.2 Namespaces

The following namespace prefixes are used in the alignment to SOSA.

|               |                                                                 |
|---------------|-----------------------------------------------------------------|
| Prefix        | Namespace                                                       |
| sosa:         | [http://www.w3.org/ns/sosa/](https://www.w3.org/ns/sosa/)       |
| sosa-om:      | [http://www.w3.org/ns/sosa/om#](https://www.w3.org/ns/sosa/om#) |
| iso19156-gfi: | http://def.isotc211.org/iso19156/2011/GeneralFeatureInstance#   |
| iso19156-om:  | http://def.isotc211.org/iso19156/2011/Observation#              |
| iso19156-sf:  | http://def.isotc211.org/iso19156/2011/SamplingFeature#          |
| iso19156-sfs: | http://def.isotc211.org/iso19156/2011/SpatialSamplingFeature#   |
| iso19156-sp:  | http://def.isotc211.org/iso19156/2011/Specimen#                 |

</div>

<div id="OM_Alignment_utility" class="section normative">

#### 6.3.3 Utility Classes

Three utility classes are defined locally to support the formalization of the alignment.

|                              |                                                                  |
|------------------------------|------------------------------------------------------------------|
| sosa-om:ActuationProcedure   | Actuation procedures or recipes                                  |
| sosa-om:ObservationProcedure | Observation procedures or recipes                                |
| sosa-om:SamplingProcedure    | Sampling, sample preparation or processing procedures or recipes |

</div>

<div id="OM_Alignment_class" class="section normative">

#### 6.3.4 Class Alignments

The primary classes from \[[OandM](#bib-OandM)\] have direct equivalents in SOSA classes supplemented by the utility classes described above, as follows.

|                                |                  |                                                          |
|--------------------------------|------------------|----------------------------------------------------------|
| iso19156-om:OM_Observation     | equivalent class | sosa:Observation                                         |
| iso19156-om:OM_Process         | equivalent class | Union of ( sosa:Sensor or sosa-om:ObservationProcedure ) |
| iso19156-sf:SF_SamplingFeature | equivalent class | sosa:Sample                                              |
| iso19156-sf:SF_Process         | equivalent class | Union of ( sosa:Sampler or sosa-om:SamplingProcedure )   |

Additional alignments from SOSA/SSN classes to O&M classes are as follows.

|                             |             |               |
|-----------------------------|-------------|---------------|
| iso19156_sp:PreparationStep | subclass of | sosa:Sampling |

iso19156_sp:PreparationStep is a subclass since the act of Sampling applies to all sample types, not only physical specimens.

|                        |             |                                |
|------------------------|-------------|--------------------------------|
| sosa:FeatureOfInterest | subclass of | iso19156_gfi:GFI_DomainFeature |

where iso19156_gfi:GFI_DomainFeature has the definition:

   
*The class GFI_DomainFeature represents 'real-world' features which are the ultimate subject of an observation campaign, i.e. the features from an application domain that are not artefacts of the observation process (sampling features).*

sosa:FeatureOfInterest is a subclass of iso19156_gfi:GFI_DomainFeature since not all domain features are subjects of observation.

|               |             |                          |
|---------------|-------------|--------------------------|
| sosa:Actuator | subclass of | iso19156_gfi:GFI_Feature |
| sosa:Platform | subclass of | iso19156_gfi:GFI_Feature |

where iso19156_gfi:GFI_Feature has the definition

   
*The class GFI_Feature represents the set of all classes which are feature types. In an implementation this abstract class shall be substituted by a concrete class representing a feature type from an application schema associated with a domain of discourse (ISO 19109, ISO 19101).*

</div>

<div id="OM_Alignment_property" class="section normative">

#### 6.3.5 Property Alignments

The following properties from \[[OandM](#bib-OandM)\] have direct equivalents in SOSA properties.

|                                               |                     |                           |
|-----------------------------------------------|---------------------|---------------------------|
| iso19156-om:OM_Observation.featureOfInterest  | equivalent property | sosa:hasFeatureOfInterest |
| iso19156-om:OM_Observation.observedProperty   | equivalent property | sosa:observedProperty     |
| iso19156-om:OM_Observation.phenomenonTime     | equivalent property | sosa:phenomenonTime       |
| iso19156-sf:SF_SamplingFeature.sampledFeature | equivalent property | sosa:isSampleOf           |

Additional alignments from O&M properties to SOSA are as follows.

|                                           |                 |                    |
|-------------------------------------------|-----------------|--------------------|
| iso19156-om:OM_Observation.procedure      | sub-property of | sosa:usedProcedure |
| iso19156-sp:SF_Specimen.samplingMethod    | sub-property of | sosa:usedProcedure |
| iso19156-om:OM_Observation.result         | sub-property of | sosa:hasResult     |
| iso19156-om:OM_Observation.resultTime     | sub-property of | sosa:resultTime    |
| iso19156-sp:SF_Specimen.samplingTime      | sub-property of | sosa:resultTime    |
| iso19156-sp:PreparationStep.time          | sub-property of | sosa:resultTime    |
| iso19156-sp:SF_Specimen.processingDetails | sub-property of | sosa:isResultOf    |

These are modeled as sub-properties because sosa:usedProcedure, sosa:hasResult, sosa:isResultOf and sosa:resultTime applies to actuation, observation or sampling activities.

|                                                        |                 |            |
|--------------------------------------------------------|-----------------|------------|
| iso19156-sfs:SF_SpatialSamplingFeature.hostedProcedure | sub-property of | sosa:hosts |

This is modeled as a sub-property because the domain of iso19156-sfs:SF_SpatialSamplingFeature.hostedProcedure is a spatial sampling feature, such as a station, rather than a more general platform.

An RDF file containing a [graph corresponding to this alignment is available](https://www.w3.org/ns/sosa/om).

</div>

</div>

<div id="OBOE_Alignment" class="section informative">

### 6.4 OBOE Alignment Module

*This section is non-normative.*

This section introduces the alignment of SOSA to [OBOE](https://github.com/NCEAS/oboe/).

OBOE, the Extensible Observation Ontology, is used within the biodiversity community for semantic representation of observation data. The ontology is composed of multiple modules. The core observation elements are in the module OBOE-core.

<div id="OBOE_Alignment_ns" class="section">

#### 6.4.1 Namespaces

The following namespace prefixes are used in the alignment to SOSA.

|        |                                                           |
|--------|-----------------------------------------------------------|
| Prefix | Namespace                                                 |
| sosa:  | [http://www.w3.org/ns/sosa/](https://www.w3.org/ns/sosa/) |
| oboe:  | <http://ecoinformatics.org/oboe/oboe.1.0/oboe-core.owl#>  |

</div>

<div id="OBOE_Alignment_class" class="section informative">

#### 6.4.2 Class Alignments

*This section is non-normative.*

An oboe:Observation is composed of a collection of oboe:Measurements with the same feature of interest. Each oboe:Measurement concerns a distinct observed-property ("characteristic") and uses a distinct procedure ("protocol"). We therefore choose to align sosa:Observation with oboe:Measurement.


The primary classes from \[[OBOE](#bib-OBOE)\] are aligned with SOSA classes as follows.

|                     |                  |                         |
|---------------------|------------------|-------------------------|
| oboe:Measurement    | subclass of      | sosa:Observation        |
| oboe:Characteristic | equivalent class | sosa:ObservableProperty |
| oboe:Protocol       | equivalent class | sosa:Procedure          |

The class oboe:Entity appears in OBOE as the range of the oboe:ofEntity and oboe:hasValue properties, so we interpret it as a general superclass.

|                        |             |             |
|------------------------|-------------|-------------|
| sosa:FeatureOfInterest | subclass of | oboe:Entity |
| sosa:Result            | subclass of | oboe:Entity |

</div>

<div id="OBOE_Alignment_property" class="section informative">

#### 6.4.3 Property Alignments

*This section is non-normative.*

The following properties from \[[OBOE](#bib-OBOE)\] may be directly aligned with SOSA properties.

|                       |                     |                       |
|-----------------------|---------------------|-----------------------|
| oboe:ofCharacteristic | equivalent property | sosa:observedProperty |
| oboe:hasValue         | equivalent property | sosa:hasResult        |
| oboe:usesProtocol     | equivalent property | sosa:usedProcedure    |
| oboe:usesMethod       | equivalent property | sosa:usedProcedure    |

oboe:hasValue, oboe:usesProtocol and oboe:usesMethod are sub-properties of the corresponding SOSA properties which apply to actuation and sampling as well as observation.

The feature of interest is linked to the oboe:Observation that contains a oboe:Measurement, rather than to the oboe:Measurement directly, so a property-chain axiom is required to express the alignment.

|                           |                      |                                        |
|---------------------------|----------------------|----------------------------------------|
| sosa:hasFeatureOfInterest | property-chain axiom | \[oboe:measurementFor, oboe:ofEntity\] |

The properties oboe:hasMeasurement and its inverse oboe:measurementFor link an oboe:Observation to its member oboe:Measurements. These could be modeled as sub-properties related to rdfs:member and its inverse as follows.

|                     |                 |                                 |
|---------------------|-----------------|---------------------------------|
| oboe:hasMeasurement | sub-property of | rdfs:member                     |
| oboe:measurementFor | sub-property of | \[ owl:inverseOf rdfs:member \] |

An RDF file containing a [graph corresponding to this alignment is available](https://www.w3.org/ns/sosa/oboe).

</div>

</div>

<div id="PROV_Alignment" class="section informative">

### 6.5 PROV Alignment Module

*This section is non-normative.*

This section introduces the alignment of SOSA to W3C PROV (\[[prov-overview](#bib-prov-overview)\], \[[prov-dm](#bib-prov-dm)\], \[[prov-o](#bib-prov-o)\]).

The underlying structure of PROV is based around a process-flow model, with three base classes: [Entity](https://www.w3.org/TR/prov-o/#Entity), which is the class of physical, digital, conceptual, or other kinds of things with some fixed aspects; [Activity](https://www.w3.org/TR/prov-o/#Activity), which is the class of things that occur over a period of time and act upon or with entities, and it may include consuming, processing, transforming, modifying, relocating, using, or generating entities; and [Agent](https://www.w3.org/TR/prov-o/#Agent), the class of things that bear some form of responsibility for an activity taking place, for the existence of an entity, or for another agent's activity.


The SOSA/SSN ontologies conceive observations, actuations, and acts of sampling as activities or events, that results in information being produced, or a change in the world, or the production or transformation of a sample. Thus, an alignment of SOSA to PROV is natural. Compton et al. \[[SSN-PROV](#bib-SSN-PROV)\] and Cox \[[OM-Lite](#bib-OM-Lite)\] have previously described alignments of the SSNX and O&M models with \[[prov-o](#bib-prov-o)\]. The alignment here is based on that work, also extended to consider actuation.

<div id="PROV_Alignment_ns" class="section informative">

#### 6.5.1 Namespaces

*This section is non-normative.*

The following namespace prefixes are used in the alignment of SOSA to PROV.

|        |                                                                 |
|--------|-----------------------------------------------------------------|
| Prefix | Namespace                                                       |
| sosa:  | [http://www.w3.org/ns/sosa/](https://www.w3.org/ns/sosa/)       |
| prov:  | [http://www.w3.org/ns/prov#](https://www.w3.org/ns/prov-o)      |
| sp:    | [http://www.w3.org/ns/sosa/prov/](https://www.w3.org/ns/prov-o) |

</div>

<div id="PROV_Alignment_class" class="section informative">

#### 6.5.2 Class Alignments

*This section is non-normative.*

The primary classes from SOSA are aligned with the PROV classes as follows.

1\. Acts of Observation, Actuation and Sampling are each kinds of Activity, thus:

|                  |             |               |
|------------------|-------------|---------------|
| sosa:Observation | subclass of | prov:Activity |
| sosa:Actuation   |             |               |
| sosa:Sampling    |             |               |

2\. Sensors, Actuators and Samplers are entities that are responsible for the corresponding activities, thus:

|               |             |                          |
|---------------|-------------|--------------------------|
| sosa:Sensor   | subclass of | prov:Agent , prov:Entity |
| sosa:Actuator |             |                          |
| sosa:Sampler  |             |                          |

3\. Procedures for observation, actuation or sampling are a kind of prov:Plan, thus:

|                |             |           |
|----------------|-------------|-----------|
| sosa:Procedure | subclass of | prov:Plan |

4\. The other classes from the core SOSA ontology represent either real or information resources, so are interpreted as kinds of prov:Entity, thus:

|                         |             |             |
|-------------------------|-------------|-------------|
| sosa:FeatureOfInterest  | subclass of | prov:Entity |
| sosa:ObservableProperty | subclass of | prov:Entity |
| sosa:Platform           | subclass of | prov:Entity |
| sosa:Result             | subclass of | prov:Entity |
| sosa:Sample             | subclass of | prov:Entity |

</div>

<div id="PROV_Alignment_property" class="section informative">

#### 6.5.3 Property Alignments

*This section is non-normative.*

The following properties from SOSA have simple alignments with PROV properties:

|                           |                |                        |
|---------------------------|----------------|------------------------|
| sosa:madeByActuator       | subproperty of | prov:wasAssociatedWith |
| sosa:hasFeatureOfInterest | subproperty of | prov:used              |
| sosa:hasResult            | subproperty of | prov:generated         |
| sosa:invokedBy            | subproperty of | prov:wasAssociatedWith |
| sosa:isResultOf           | subproperty of | prov:wasGeneratedBy    |
| sosa:isSampleOf           | subproperty of | prov:wasDerivedFrom    |
| sosa:madeBySampler        | subproperty of | prov:wasAssociatedWith |
| sosa:madeBySensor         | subproperty of | prov:wasAssociatedWith |
| sosa:resultTime           | subproperty of | prov:endedAtTime       |

The final property alignment first requires some sub-properties of PROV properties to be defined:

|                     |                |                                                                  |
|---------------------|----------------|------------------------------------------------------------------|
| sp:eventAssociation | subproperty of | prov:qualifiedAssociation                                        |
|                     | domain         | Union of ( sosa:Observation or sosa:Actuation or sosa:Sampling ) |
| sp:hadProcedure     | subproperty of | prov:hadPlan                                                     |
|                     | range          | sosa:Procedure                                                   |

Then sosa:usedProcedure is given by a property chain axiom:

|                    |                      |                                             |
|--------------------|----------------------|---------------------------------------------|
| sosa:usedProcedure | property chain axiom | \[ sp:eventAssociation , sp:hadProcedure \] |

An RDF file containing a [graph corresponding to this alignment is available](https://www.w3.org/ns/sosa/prov/).

</div>

</div>

</div>

<div id="common-modeling-questions" class="section informative">

## 7. Common Modeling Questions

*This section is non-normative.*

This section informally discusses how to handle common modeling questions such as locations, forecasts, and quantity values with a unit of measure.

<div id="location" class="section">

### 7.1 Location

Many of the key classes provided by SOSA and SSN represent entities that can be located in space such as sensors, features of interest, actuators, samples, and so forth, or activities that can be located via their participating entities, e.g., platforms. These entities will usually be described using models and ontologies defined for application domains, including technical disciplines, social and business contexts. In these contexts there are a number of implementations that support the expression of spatial properties, including location. These are discussed further in the Spatial Data on the Web Best Practices note \[[SDW-BP](#bib-SDW-BP)\].

In particular, GeoSPARQL \[[GeoSPARQL](#bib-GeoSPARQL)\] provides a flexible and relatively complete platform for geospatial objects, that fosters interoperability between geo-datasets. To do so, these entities can be declared as instances of geo:Feature and geometries can be assigned to them via the geo:hasGeometry property. In case of classes, e.g., specific features of interests such as rivers, these can be defined as subclasses of geo:Feature.

</div>

<div id="forecasts" class="section informative">

### 7.2 Forecasts

*This section is non-normative.*

One may also represent forecasts as observations if the value of `sosa:phenomenonTime` is later in time than the `sosa:resultTime`. Given the definition of these terms, it means that: *The time when the Observation act was completed is before the time that the Result of the observation applies to the FeatureOfInterest.*

<div class="note">

<div id="h-note1" class="note-title marker" aria-level="4" role="heading">

Note

</div>

Other means to represent forecasts are reported, but not in the scope of this specification. For example \[ [Lefrancois-et-al-2017](#bib-Lefrancois-et-al-2017)\] derives the SSN `Sensing/Sensor/Observation` pattern and define `Forecasting/Forecaster/Forecast` classes.

</div>

<div class="note">

<div id="h-note2" class="note-title marker" aria-level="4" role="heading">

Note

</div>

Describing a plan for some actuation or observation in the future is not covered by this specification.

</div>

</div>

<div id="quantity-values-and-unit-of-measures" class="section informative">

### 7.3 Quantity Values and Unit of Measures

*This section is non-normative.*

The result of an [`sosa:Observation`](#SOSAObservation) or an [`sosa:Actuation`](#SOSAActuation) can be a quantity value with a numeric value and a unit of measure.

<div class="note">

<div id="h-note3" class="note-title marker" aria-level="4" role="heading">

Note

</div>

It is not in the scope of this specification to recommend any particular way of modeling results as quantity values. There exists external vocabularies that are specifically designed for modeling quantity values as OWL individuals. Examples include the Quantities, Units, Dimensions and Data Types Ontologies (QUDT, \[[QUDT](#bib-QUDT)\]) and the Ontology of Units of Measure (OM, \[[Rijgersberg-et-al-2013](#bib-Rijgersberg-et-al-2013)\]).  
With QUDT 1.1, a [`sosa:Result`](#SOSAResult) would be a [`qudt:QuantityValue`](http://qudt.org/).  
With OM 2, a [`sosa:Result`](#SOSAResult) would be a [`om:Measure` or `om:Point`](http://www.wurvoc.org/vocabularies/).

</div>

<div class="example">

<div class="example-title marker">

Example 1

</div>

``` hljs
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#>.
@prefix qudt-1-1: <http://qudt.org/1.1/schema/qudt#> .
@prefix qudt-unit-1-1: <http://qudt.org/1.1/vocab/unit#> .

<Observation/234534> a sosa:Observation ;
   rdfs:comment "Observation of the difference between 
                    the outside temperature and the inside temperature."@en ;
   sosa:hasFeatureOfInterest <apartment/134> ;
   sosa:hasResult [
      a qudt-1-1:QuantityValue ;
      qudt-1-1:unit qudt-unit-1-1:DegreeCelsius ;
      qudt-1-1:numericValue "-29.9"^^xsd:double ] .

<Observation/83985> a sosa:Observation ;
   rdfs:comment "Observation of the temperature inside apartment #134."@en ;
   sosa:hasFeatureOfInterest <apartment/134> ;
   sosa:hasResult [
      a qudt-1-1:QuantityValue ;
      qudt-1-1:unit qudt-unit-1-1:DegreeCelsius ;
      qudt-1-1:numericValue "22.4"^^xsd:double ] .
```

</div>

<div class="example">

<div class="example-title marker">

Example 2

</div>

``` hljs
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#>.
@prefix om: <http://www.ontology-of-units-of-measure.org/resource/om-2/> .

<Observation/234534> a sosa:Observation ;
   rdfs:comment "Observation of the difference between
                    the outside temperature and the inside temperature."@en ;
   sosa:hasFeatureOfInterest <apartment/134> ;
   sosa:hasResult [
      a om:Measure ;
      om:hasUnit om:degreeCelsius ;
      om:hasNumericalValue "-29.9"^^xsd:double ] .

<Observation/83985> a sosa:Observation ;
   rdfs:comment "Observation of the temperature inside apartment #134."@en ;
   sosa:hasFeatureOfInterest <apartment/134> ;
   sosa:hasResult [
      a om:Point ;
      om:hasScale om:CelsiusScale ;
      om:hasNumericalValue "22.4"^^xsd:double ] .
```

</div>

<div class="note">

<div id="h-note4" class="note-title marker" aria-level="4" role="heading">

Note

</div>

Other means to represent quantity values as literals are reported, but not in the scope of this specification. This solution would require the use of some custom datatype whose value space is some set of quantity values. Such a datatype should be supported by RDF and SPARQL engines to support the comparison of quantity values. On the other hand, this approach is not compatible with the OWL specifications, that restrict the set of datatypes that can be used. See sec. 5.2 in \[[owl2-syntax](#bib-owl2-syntax)\] for more details.

</div>

<div class="example">

<div class="example-title marker">

Example 3

</div>

``` hljs
@prefix cdt: <http://w3id.org/lindt/custom_datatypes#> .
@prefix sosa: <http://www.w3.org/ns/sosa/> .

<observation/123> a sosa:Observation ;
  sosa:hasSimpleResult "12.4 m"^^cdt:length .
```

</div>

</div>

<div id="SSNProperty-instances" class="section informative">

### 7.4 Generic or Specific Instances of ssn:Property

*This section is non-normative.*

This specification does not specify whether an instance of [`ssn:Property`](#SSNProperty) should be generic to all features of interest (e.g., `ex:Temperature`, `ex:OnOffStatus`), or specific to a single feature of interest (e.g., `<myBodyTemperature>`, `<LightStatus>`). Implementers are free to choose one way of modeling things or the other.

On the other hand, one *SHOULD NOT* use [OWL punning](https://www.w3.org/TR/owl2-new-features/#F12:_Punning) to make `ex:Temperature` denote both a subclass of [`ssn:Property`](#SSNProperty) and an instance of [`ssn:Property`](#SSNProperty). In fact, merging the two examples below in a single RDF Graph would make an OWL reasoner infer that `ex:Temperature`, `<office/1/temperature>`, and `<office/2/temperature>`, denote the same individual.

This also holds for subclasses of [`ssn:Property`](#SSNProperty): [`sosa:ObservableProperty`](#SOSAObservableProperty), and [`sosa:ActuatableProperty`](#SOSAActuatableProperty).

This first example is modeling instances of [`ssn:Property`](#SSNProperty) as generic to all features of interest:

<div class="example">

<div class="example-title marker">

Example 4

</div>

``` hljs
ex:Temperature a ssn:Property .

<office/1> a sosa:FeatureOfInterest;
  ssn:hasProperty ex:Temperature . 

<Observation/1> a sosa:Observation ;
  sosa:observedProperty ex:Temperature ;
  sosa:hasFeatureOfInterest <office/1> .

<office/2> a sosa:FeatureOfInterest;
  ssn:hasProperty ex:Temperature . 

<Observation/2> a sosa:Observation ;
  sosa:observedProperty ex:Temperature ;
  sosa:hasFeatureOfInterest <office/2> .
```

</div>

This second example is modeling instances of [`ssn:Property`](#SSNProperty) as specific to a features of interest:

<div class="example">

<div class="example-title marker">

Example 5

</div>

``` hljs
ex:Temperature a owl:Class ;
  rdfs:subClassOf ssn:Property .

<office/1> a sosa:FeatureOfInterest;
  ssn:hasProperty <office/1/temperature> . 

<office/1/temperature> a ex:Temperature , ssn:Property .

<Observation/1> a sosa:Observation ;
  sosa:observedProperty <office/1/temperature> ;
  sosa:hasFeatureOfInterest <office/1> .

<office/2> a sosa:FeatureOfInterest;
  ssn:hasProperty <office/2/temperature> . 

<office/2/temperature> a ex:Temperature , ssn:Property .

<Observation/2> a sosa:Observation ;
  sosa:observedProperty <office/2/temperature> ;
  sosa:hasFeatureOfInterest <office/2> .
```

</div>

</div>

<div id="SSNSystem-instances" class="section informative">

### 7.5 Generic or Specific Instances of ssn:System

*This section is non-normative.*

This specification does not specify whether an instance of [`ssn:System`](#SSNSystem) should be generic (e.g., `ex:TemperatureSensor`, `ex:LightActuator`), or specific to a single feature of interest (e.g., `<temperatureSensor/84>`, `<light/112>`). Implementers are free to choose one way of modeling things or the other.

On the other hand, one *SHOULD NOT* use [OWL punning](https://www.w3.org/TR/owl2-new-features/#F12:_Punning) to make `ex:Temperature` denote both a subclass of [`ssn:Property`](#SSNProperty) and an instance of ssn:Property. In fact, merging the two examples below in a single RDF Graph would make an OWL reasoner infer that `ex:TemperatureSensor`, `<TemperatureSensor/1>`, and `<TemperatureSensor/2>`, denote the same individual.

This also holds for subclasses of [`ssn:System`](#SSNSystem): [`sosa:Sensor`](#SOSASensor), [`sosa:Actuator`](#SOSAActuator), and [`sosa:Sampler`](#SOSASampler).

This first example is modeling instances of [`ssn:System`](#SSNSystem) as generic:

<div class="example">

<div class="example-title marker">

Example 6

</div>

``` hljs
ex:TemperatureSensor a ssn:System .

<Observation/1> a sosa:Observation ;
  sosa:madeBySensor ex:TemperatureSensor .

<Observation/2> a sosa:Observation ;
  sosa:madeBySensor ex:TemperatureSensor .

# describing the system capabilities and operating/survival range can be done generically 
# with this modeling choice:

ex:TemperatureSensor ssn-system:hasOperatingRange ex:TemperatureSensorOperatingRange .

ex:TemperatureSensorOperatingRange a ssn-system:OperatingRange ;
  ssn-system:inCondition ex:NormalTemperatureCondition , ex:NormalHumidityCondition .
```

</div>

This second example is modeling instances of [`ssn:System`](#SSNSystem) as specific:

<div class="example">

<div class="example-title marker">

Example 7

</div>

``` hljs
ex:TemperatureSensor a owl:Class ;
  rdfs:subClassOf ssn:System .

<TemperatureSensor/1> a ex:TemperatureSensor , ssn:System .

<Observation/1> a sosa:Observation ;
  sosa:madeBySensor <TemperatureSensor/1> .

<TemperatureSensor/2> a ex:TemperatureSensor , ssn:System .

<Observation/2> a sosa:Observation ;
  sosa:madeBySensor <TemperatureSensor/2> .

# describing the system capabilities and operating/survival range can be done at the level of 
# the class or at the level of each instance with this modeling choice:

ex:TemperatureSensor  rdfs:subClassOf [
    owl:onProperty ssn-system:hasOperatingRange ;
    owl:hasValue ex:TemperatureSensorOperatingRange ] .

<TemperatureSensor/1> 
  ssn-system:hasOperatingRange ex:TemperatureSensorOperatingRange ; # this axiom can be inferred
  ssn-system:hasOperatingRange <moreSpecificTemperatureSensorOperatingRange> .

<moreSpecificTemperatureSensorOperatingRange> a ssn-system:OperatingRange ;
  ssn-system:inCondition <modeSpecificTemperatureCondition> , <modeSpecificHumidityCondition> .
```

</div>

</div>

</div>

<div id="wide-review" class="section appendix">

## A. Wide review

Results of the wide review of SOSA and SSN is [summarized here](https://www.w3.org/2015/spatial/wiki/Wide_Review).

</div>

<div id="examples" class="section appendix">

## B. Complete Examples

<div id="iphone_barometer-sosa" class="section">

### B.1 iPhone Barometer

<div class="ssn">

An RDF file containing a [graph corresponding to this example is available](./integrated/examples/iphone_barometer-sosa.ttl).

<div class="example">

<div class="example-title marker">

Example 8

</div>

``` hljs
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#>.
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix time: <http://www.w3.org/2006/time#>.
@prefix qudt-1-1: <http://qudt.org/1.1/schema/qudt#> .
@prefix qudt-unit-1-1: <http://qudt.org/1.1/vocab/unit#> .
@prefix cdt: <http://w3id.org/lindt/custom_datatypes#> .
@base <http://example.org/data/> .

# The barometric readings from a Bosch Sensortec BMP282 sensor in an Apple IPhone 7
# observed on June 6 2017 using only the SOSA core for modelling.

<earthAtmosphere> rdf:type sosa:FeatureOfInterest ;
  rdfs:label "Atmosphere of Earth"@en .


# An iPhone 7 as the Platform that hosts several sensors,
# among others the Bosch Sensortec BMP282 atmospheric pressure sensor.

<iphone7/35-207306-844818-0> a sosa:Platform ;
  rdfs:label "IPhone 7 - IMEI 35-207306-844818-0"@en ;
  rdfs:comment "IPhone 7 - IMEI 35-207306-844818-0 - John Doe"@en ;
  sosa:hosts <sensor/35-207306-844818-0/BMP282> .

<sensor/35-207306-844818-0/BMP282> rdf:type sosa:Sensor ;
  rdfs:label "Bosch Sensortec BMP282"@en ;
  sosa:observes <sensor/35-207306-844818-0/BMP282/atmosphericPressure> .


# An observation made by the BMP282 atmospheric pressure sensor.

<Observation/346344> rdf:type sosa:Observation ;
  sosa:observedProperty <sensor/35-207306-844818-0/BMP282/atmosphericPressure> ;
  sosa:hasFeatureOfInterest  <earthAtmosphere> ;
  sosa:madeBySensor <sensor/35-207306-844818-0/BMP282> ;
  sosa:hasSimpleResult "1021.45 hPa"^^cdt:ucum ;
  sosa:resultTime "2017-06-06T12:36:12Z"^^xsd:dateTime .


# Another observation made a second later by the BMP282 atmospheric pressure sensor
# using the QUDT Ontology for the Units of Measurement
# and the Time Ontology for the instant.

<Observation/346345> rdf:type sosa:Observation ;
  sosa:observedProperty <sensor/35-207306-844818-0/BMP282/atmosphericPressure> ;
  sosa:hasFeatureOfInterest  <earthAtmosphere> ;
  sosa:madeBySensor <sensor/35-207306-844818-0/BMP282> ;
  sosa:hasResult [
    rdf:type qudt-1-1:QuantityValue ;
    qudt-1-1:numericValue "101936"^^xsd:double ;
    qudt-1-1:unit qudt-unit-1-1:Pascal ] ;
  sosa:resultTime [
    rdf:type time:Instant ;
    time:inXSDDateTimeStamp "2017-06-06T12:36:13+00:00"^^xsd:dateTimeStamp ] .
```

</div>

</div>

</div>

<div id="coil_oil_plant-sosa" class="section">

### B.2 Coal Oil Point Reserve

<div class="ssn">

An RDF file containing a [graph corresponding to this example is available](./integrated/examples/IDEAS.ttl).

<div class="example">

<div class="example-title marker">

Example 9

</div>

``` hljs
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
 @prefix owl: <http://www.w3.org/2002/07/owl#> .
 @prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
 @prefix sosa: <http://www.w3.org/ns/sosa#> .
 @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
 @prefix cdt: <http://w3id.org/lindt/custom_datatypes#>.

@base <http://example.org/data/> .

<IDEA> a owl:Ontology ;
   owl:imports <http://www.w3.org/ns/sosa> .
 
 <COPR> a sosa:FeatureOfInterest ;
   sosa:hasSample <COPR_SL> ;
   rdfs:comment "Coal Oil Point Reserve: UC Santa Barbara Natural Reserve System"@en ;
   rdfs:label "Coal Oil Point Reserve"@en .

 <COPR_Station_Location> a sosa:Sample ;
   rdfs:comment "."@en ;
   rdfs:label "Air around COPR Station"@en ;
   sosa:isSampleOf <COPR> .
 
 <COPR_Station> a sosa:Platform ;
   rdfs:comment "Station at Coal Oil Point Reserve, CA (see http://www.geog.ucsb.edu/ideas/COPR.html for details)"@en ;
   rdfs:label "Coal Oil Point Reserve Wx Station"@en ;
   rdfs:seeAlso <http://www.geog.ucsb.edu/ideas/COPR.html> ;
   sosa:hosts <COPR-HMP45C-L> .
 
 <COPR-HMP45C-L> a sosa:Platform ;
   rdfs:label "HMP45C-L Temperature and Relative Humidity Probe at Coal Oil Point, UCSB, CA"@en ;
   sosa:hosts <HUMICAP-H> ;
   sosa:isHostedBy <COPR_Station> .

 <HUMICAP-H> a sosa:Sensor ;
   rdfs:label "Vaisala HUMICAP H-chip"@en ;
   sosa:isHostedBy <COPR-HMP45C-L> .

 <RelativeHumidity> a sosa:ObservableProperty ;
   rdfs:comment "Humidity is a measure of the moisture content of air."@en ;
   rdfs:label "Relative Humidity"@en .

 <MeasuringRelativeHumidity> a sosa:Procedure ;
   rdfs:comment "Instructions for measuring relative humidity"@en .
  
 <RH_avg_1_COPR_15min_201706020300PM> a sosa:Observation ;
   rdfs:comment "Relative humidity as averaged over 15min at COPR."@en ;
   rdfs:label "Relative humidity, AVG, 15min, COPR, 06.02.2017, 3:00 PM"@en ;
   sosa:madeBySensor <HUMICAP-H> ;
   sosa:hasFeatureOfInterest <COPR_Station_Location> ;
   sosa:hasSimpleResult "92.5 %"^^cdt:ucum ;
   sosa:resultTime "2017-06-02-T03:00:00-7:00"^^xsd:dateTime ;
   sosa:observedProperty <RelativeHumidity> ;
   sosa:usedProcedure <MeasuringRelativeHumidity> .
```

</div>

</div>

</div>

<div id="apartment-134" class="section">

### B.3 apartment 134

<div class="buttonpanel" style="justify-content: center;">

\[[Show all SOSA and SSN terms](#)\] \[[Show only core SOSA terms](#)\]

</div>

<div class="ssn">

An RDF file containing a [graph corresponding to this example is available](./integrated/examples/apartment-134.ttl).

<div class="example">

<div class="example-title marker">

Example 10

</div>

``` hljs
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix time: <http://www.w3.org/2006/time#>.
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix ssn:  <http://www.w3.org/ns/ssn/> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix qudt-1-1: <http://qudt.org/1.1/schema/qudt#> .
@prefix qudt-unit-1-1: <http://qudt.org/1.1/vocab/unit#> .
@base <http://example.org/data/> .

# The electric consumption of apartment #134 on April 15 2017 was 22.4 kWh as 
# observed by sensor #926. The result was available 12 seconds later.

<Observation/235714> rdf:type sosa:Observation ;
  sosa:observedProperty  <apartment/134/electricConsumption> ;
  sosa:madeBySensor <sensor/926> ; 
  sosa:hasResult [
     rdf:type qudt-1-1:QuantityValue ;
     qudt-1-1:numericValue "22.4"^^xsd:double ;
     qudt-1-1:unit qudt-unit-1-1:Kilowatthour ] ;
  sosa:phenomenonTime [
    rdf:type time:Interval ;
    time:hasBeginning [ 
      rdf:type time:Instant ;
      time:inXSDDateTimeStamp "2017-04-15T00:00:00+00:00"^^xsd:dateTimeStamp ] ;
    time:hasEnd [ 
      rdf:type time:Instant ;
      time:inXSDDateTimeStamp "2017-04-16T00:00:00+00:00"^^xsd:dateTimeStamp ] ] ;
  sosa:resultTime "2017-04-16T00:00:12+00:00"^^xsd:dateTimeStamp .


# Sensor #926 observes the electric consumption of apartment #134, and we know that 
# it made some observations.

<sensor/926> rdf:type sosa:Sensor ;
  sosa:observes  <apartment/134/electricConsumption> ;
  sosa:madeObservation <Observation/235714>, <Observation/235715>, <Observation/235716> .

# mobile sensor tempSensor #23 observes the temperature in its surroundings, and we know 
# that it made some observations. 

<tempSensor/23> rdf:type sosa:Sensor ;
  sosa:observes  <tempSensor/23#temperature> ;
  sosa:madeObservation <tempSensor/23/4572>, <tempSensor/23/4573>, <tempSensor/23/4574> .


# Sensor #926 observes the electric consumption of apartment #134

<sensor/926> rdf:type sosa:Sensor ;
  sosa:observes  <apartment/134/electricConsumption> .

# This is equivalent to saying that the electric consumption of apartment #134 is 
# observed by Sensor #926

<apartment/134/electricConsumption> rdf:type sosa:ObservableProperty ;
  sosa:isObservedBy <sensor/926>  .


# Sensor #926 made observations identified by <Observation/235714> and <Observation/235715>.

<sensor/926> rdf:type sosa:Sensor ;
  sosa:madeObservation <Observation/235714>, <Observation/235715> .

# This is equivalent to saying that these observations have been made by sensor #926.

<Observation/235714> rdf:type sosa:Observation ;
  sosa:madeBySensor <sensor/926> .

<Observation/235754> rdf:type sosa:Observation ;
  sosa:madeBySensor <sensor/926> .


# the window opening state is an ActuatableProperty.
# SSN allows to explicitly say that <window/104#state> is a property of <window>

<window> rdf:type sosa:FeatureOfInterest ;
  ssn:hasProperty <window/104#state> .

<window/104#state> rdf:type sosa:ActuatableProperty ;
  sosa:isActedOnBy <actuation/188> .


# WindowCloser #987 made actuation #188
# SSN allows to explicitly say that <windowCloser/987> is designed to automatically open and close window #104.

<windowCloser/987> rdf:type sosa:Actuator ;
  sosa:madeActuation <actuation/188> ;
  ssn:forProperty <window/104#state> .


# Actuation #188 acted on the state of window #104 and returned 'true'.

<actuation/188> rdf:type sosa:Actuation ;
  sosa:actsOnProperty  <window/104#state> ;
  sosa:actuationMadeBy <windowCloser/987> ; 
  sosa:hasSimplResult true ;
  sosa:resultTime "2017-04-18T17:24:00+02:00"^^xsd:dateTimeStamp .
```

</div>

</div>

<div class="sosa" style="display: none">

An RDF file containing a [graph corresponding to this example is available](./integrated/examples/apartment-134-sosa.ttl).

<div class="example">

<div class="example-title marker">

Example 11

</div>

``` hljs
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix time: <http://www.w3.org/2006/time#>.
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix qudt-1-1: <http://qudt.org/1.1/schema/qudt#> .
@prefix qudt-unit-1-1: <http://qudt.org/1.1/vocab/unit#> .
@base <http://example.org/data/> .

# The electric consumption of apartment #134 on April 15 2017 was 22.4 kWh as 
# observed by sensor #926. The result was available 12 seconds later.

<Observation/235714> rdf:type sosa:Observation ;
  sosa:observedProperty  <apartment/134/electricConsumption> ;
  sosa:madeBySensor <sensor/926> ; 
  sosa:hasResult [
     rdf:type qudt-1-1:QuantityValue ;
     qudt-1-1:numericValue "22.4"^^xsd:double ;
     qudt-1-1:unit qudt-unit-1-1:Kilowatthour ] ;
  sosa:phenomenonTime [
    rdf:type time:Interval ;
    time:hasBeginning [ 
      rdf:type time:Instant ;
      time:inXSDDateTimeStamp "2017-04-15T00:00:00+00:00"^^xsd:dateTimeStamp ] ;
    time:hasEnd [ 
      rdf:type time:Instant ;
      time:inXSDDateTimeStamp "2017-04-16T00:00:00+00:00"^^xsd:dateTimeStamp ] ] ;
  sosa:resultTime "2017-04-16T00:00:12+00:00"^^xsd:dateTimeStamp .


# Sensor #926 observes the electric consumption of apartment #134, and we know that 
# it made some observations.

<sensor/926> rdf:type sosa:Sensor ;
  sosa:observes  <apartment/134/electricConsumption> ;
  sosa:madeObservation <Observation/235714>, <Observation/235715>, <Observation/235716> .

# mobile sensor tempSensor #23 observes the temperature in its surroundings, and we know 
# that it made some observations. 

<tempSensor/23> rdf:type sosa:Sensor ;
  sosa:observes  <tempSensor/23#temperature> ;
  sosa:madeObservation <tempSensor/23/4572>, <tempSensor/23/4573>, <tempSensor/23/4574> .


# Sensor #926 observes the electric consumption of apartment #134

<sensor/926> rdf:type sosa:Sensor ;
  sosa:observes  <apartment/134/electricConsumption> .

# This is equivalent to saying that the electric consumption of apartment #134 is 
# observed by Sensor #926

<apartment/134/electricConsumption> rdf:type sosa:ObservableProperty ;
  sosa:isObservedBy <sensor/926>  .


# Sensor #926 made observations identified by <Observation/235714> and <Observation/235715>.

<sensor/926> rdf:type sosa:Sensor ;
  sosa:madeObservation <Observation/235714>, <Observation/235715> .

# This is equivalent to saying that these observations have been made by sensor #926.

<Observation/235714> rdf:type sosa:Observation ;
  sosa:madeBySensor <sensor/926> .

<Observation/235754> rdf:type sosa:Observation ;
  sosa:madeBySensor <sensor/926> .


# the window opening state is an ActuatableProperty.

<window> rdf:type sosa:FeatureOfInterest .

<window/104#state> rdf:type sosa:ActuatableProperty ;
  sosa:isActedOnBy <actuation/188> .


# WindowCloser #987 made actuation #188

<windowCloser/987> rdf:type sosa:Actuator ;
  sosa:madeActuation <actuation/188> .


# Actuation #188 acted on the state of window #104 and returned 'true'.

<actuation/188> rdf:type sosa:Actuation ;
  sosa:actsOnProperty  <window/104#state> ;
  sosa:actuationMadeBy <windowCloser/987> ; 
  sosa:hasSimplResult true ;
  sosa:resultTime "2017-04-18T17:24:00+02:00"^^xsd:dateTimeStamp .
```

</div>

</div>

<div class="buttonpanel" style="justify-content: center;">

\[[Show all SOSA and SSN terms](#)\] \[[Show only core SOSA terms](#)\]

</div>

</div>

<div id="tree-height" class="section">

### B.4 Tree height measurement

<div class="buttonpanel" style="justify-content: center;">

\[[Show all SOSA and SSN terms](#)\] \[[Show only core SOSA terms](#)\]

</div>

<div class="ssn">

An RDF file containing a [graph corresponding to this example is available](./integrated/examples/tree-height.ttl).

<div class="example">

<div class="example-title marker">

Example 12

</div>

``` hljs
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#>.
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix ssn: <http://www.w3.org/ns/ssn/> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix qudt-1-1: <http://qudt.org/1.1/schema/qudt#> .
@prefix qudt-unit-1-1: <http://qudt.org/1.1/vocab/unit#> .
@base <http://example.org/data/> .

# rangefinder #30 is a laser range finder sensor that was used 
# to observe the height of tree #124 and #125.

<rangefinder/30>        rdf:type           sosa:Sensor ;
  rdfs:label "rangefinder #30"@en ;
  rdfs:comment "rangefinder #30 is a laser range finder sensor."@en .

# rangefinder #30 made observation #1087 of the height of tree #124.

<observation/1087>  rdf:type               sosa:Observation ;
  rdfs:label "observation #1087"@en ;
  sosa:hasFeatureOfInterest  <tree/124> ;
  sosa:observedProperty  <tree/124/height> ;
  sosa:madeBySensor <rangefinder/30> ;
  sosa:hasResult [ 
    qudt-1-1:unit qudt-unit-1-1:Meter ; 
    qudt-1-1:numericalValue "15.3"^^xsd:double ] .

# using SSN, one can explicitly link a property and its feature of interest.
 
<tree/124>  rdf:type    sosa:FeatureOfInterest ;
  rdfs:label "tree #124"@en ;
  ssn:hasProperty <tree/124#height> .

<tree/124#height>  rdf:type    sosa:ObservableProperty , ssn:Property ;
  rdfs:label "the height of tree #124"@en ;
  ssn:isPropertyOf <tree/124> .

# rangefinder #30 made observation #1088 of the height of tree #125.

<observation/1088>  rdf:type               sosa:Observation ;
  rdfs:label "observation #1088"@en ;
  sosa:hasFeatureOfInterest  <tree/125> ;
  sosa:observedProperty  <tree/125/height> ;
  sosa:madeBySensor <rangefinder/30> ;
  sosa:hasResult [ 
    qudt-1-1:numericValue "23.0"^^xsd:double ;
    qudt-1-1:unit qudt-unit-1-1:Meter ] .

# using SSN, one can explicitly link a property and its feature of interest.
 
<tree/125>  rdf:type    sosa:FeatureOfInterest ;
  rdfs:label "tree #125"@en ;
  ssn:hasProperty <tree/125#height> .

<tree/125#height>  rdf:type    sosa:ObservableProperty , ssn:Property ;
  rdfs:label "the height of tree #125"@en ;
  ssn:isPropertyOf <tree/124> .
```

</div>

</div>

<div class="sosa" style="display: none">

An RDF file containing a [graph corresponding to this example is available](./integrated/examples/tree-height-sosa.ttl).

<div class="example">

<div class="example-title marker">

Example 13

</div>

``` hljs
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#>.
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix qudt-1-1: <http://qudt.org/1.1/schema/qudt#> .
@prefix qudt-unit-1-1: <http://qudt.org/1.1/vocab/unit#> .
@base <http://example.org/data/> .

# rangefinder #30 is a laser range finder sensor that was used 
# to observe the height of tree #124 and #125.

<rangefinder/30>        rdf:type           sosa:Sensor ;
  rdfs:label "rangefinder #30"@en ;
  rdfs:comment "rangefinder #30 is a laser range finder sensor."@en .

# rangefinder #30 made observation #1087 of the height of tree #124.

<observation/1087>  rdf:type               sosa:Observation ;
  rdfs:label "observation #1087"@en ;
  sosa:hasFeatureOfInterest  <tree/124> ;
  sosa:observedProperty  <tree/124/height> ;
  sosa:madeBySensor <rangefinder/30> ;
  sosa:hasResult [ 
    qudt-1-1:unit qudt-unit-1-1:Meter ; 
    qudt-1-1:numericalValue "15.3"^^xsd:double ] .

<tree/124>  rdf:type    sosa:FeatureOfInterest ;
  rdfs:label "tree #124"@en .

<tree/124#height>  rdf:type    sosa:ObservableProperty , ssn:Property ;
  rdfs:label "the height of tree #124"@en .

# rangefinder #30 made observation #1088 of the height of tree #125.

<observation/1088>  rdf:type               sosa:Observation ;
  rdfs:label "observation #1088"@en ;
  sosa:hasFeatureOfInterest  <tree/125> ;
  sosa:observedProperty  <tree/125/height> ;
  sosa:madeBySensor <rangefinder/30> ;
  sosa:hasResult [ 
    qudt-1-1:numericValue "23.0"^^xsd:double ;
    qudt-1-1:unit qudt-unit-1-1:Meter ] .

<tree/125>  rdf:type    sosa:FeatureOfInterest ;
  rdfs:label "tree #125"@en .

<tree/125#height>  rdf:type    sosa:ObservableProperty , ssn:Property ;
  rdfs:label "the height of tree #125"@en .
```

</div>

</div>

<div class="buttonpanel" style="justify-content: center;">

\[[Show all SOSA and SSN terms](#)\] \[[Show only core SOSA terms](#)\]

</div>

</div>

<div id="seismograph" class="section">

### B.5 Seismographs

<div class="buttonpanel" style="justify-content: center;">

\[[Show all SOSA and SSN terms](#)\] \[[Show only core SOSA terms](#)\]

</div>

<div class="ssn">

An RDF file containing a [graph corresponding to this example is available](./integrated/examples/seismograph.ttl).

<div class="example">

<div class="example-title marker">

Example 14

</div>

``` hljs
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#>.
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix ssn:  <http://www.w3.org/ns/ssn/> .
@prefix geo: <http://www.w3.org/2003/01/geo/wgs84_pos#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix qudt-1-1: <http://qudt.org/1.1/schema/qudt#> .
@prefix qudt-unit-1-1: <http://qudt.org/1.1/vocab/unit#> .
@base <http://example.org/data/> .

# Observation #358 of seismograph VCAB DP1 BP 40 (Vineyard Canyon, Parkfield, Ca) measured
# a earth displacement speed of 0.000500 cm/sec at 8:23 am on April 18, 2017, Pacific
# Daylight Time.

<earth>  rdf:type    sosa:FeatureOfInterest ;
  rdfs:label "earth"@en .

<VCAB-DP1-BP-40> rdf:type sosa:Sensor ;
  rdfs:label "seismograph VCAB DP1 BP 40 (Vineyard Canyon, Parkfield, Ca)"@en ;
  rdfs:seeAlso <https://earthquake.usgs.gov/monitoring/seismograms/153> ;
  sosa:observes <VCAB-DP1-BP-40#groundDisplacementSpeed> .

<VCAB-DP1-BP-40#location> rdf:type sosa:FeatureOfInterest ;
  rdfs:label "location of VCAB-DP1-BP-40"@en ;
  geo:lat 35.8648067 ;
  geo:long -120.6195831 ;
  geo:alt 12.75 ;
  sosa:isSampleOf <earth> .

<VCAB-DP1-BP-40#groundDisplacementSpeed>  rdf:type    sosa:ObservableProperty , ssn:Property ;
  rdfs:label "the ground displacement speed at location of VCAB-DP1-BP-40"@en ;
  sosa:isObservedBy <VCAB-DP1-BP-40> .

<VCAB-DP1-BP-40?t=2017-04-18T08%3A23%3A00-07%3A00> rdf:type sosa:Observation ;
  sosa:madeBySensor <VCAB-DP1-BP-40> ; 
  sosa:hasFeatureOfInterest  <VCAB-DP1-BP-40#location> ;
  sosa:observedProperty  <VCAB-DP1-BP-40#groundDisplacementSpeed> ;
  sosa:hasResult [
     rdf:type qudt-1-1:QuantityValue ;
     qudt-1-1:numericValue "5e-4"^^xsd:double ;
     qudt-1-1:unit qudt-unit-1-1:CentimeterPerSecond ] ;
  sosa:resultTime "2017-04-18T08:23:00-07:00"^^xsd:dateTimeStamp .

# using SSN one can explicitly state that <VCAB-DP1-BP-40#groundDisplacementSpeed> is the property of <VCAB-DP1-BP-40#location> .

<VCAB-DP1-BP-40#location> ssn:hasProperty <VCAB-DP1-BP-40#groundDisplacementSpeed> ;
```

</div>

</div>

<div class="sosa" style="display: none">

An RDF file containing a [graph corresponding to this example is available](./integrated/examples/seismograph-sosa.ttl).

<div class="example">

<div class="example-title marker">

Example 15

</div>

``` hljs
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#>.
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix geo: <http://www.w3.org/2003/01/geo/wgs84_pos#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix qudt-1-1: <http://qudt.org/1.1/schema/qudt#> .
@prefix qudt-unit-1-1: <http://qudt.org/1.1/vocab/unit#> .
@base <http://example.org/data/> .

# Observation #358 of seismograph VCAB DP1 BP 40 (Vineyard Canyon, Parkfield, Ca) measured
# a earth displacement speed of 0.000500 cm/sec at 8:23 am on April 18, 2017, Pacific
# Daylight Time.

<earth>  rdf:type    sosa:FeatureOfInterest ;
  rdfs:label "earth"@en .

<VCAB-DP1-BP-40> rdf:type sosa:Sensor ;
  rdfs:label "seismograph VCAB DP1 BP 40 (Vineyard Canyon, Parkfield, Ca)"@en ;
  rdfs:seeAlso <https://earthquake.usgs.gov/monitoring/seismograms/153> ;
  sosa:observes <VCAB-DP1-BP-40#groundDisplacementSpeed> .

<VCAB-DP1-BP-40#location> rdf:type sosa:FeatureOfInterest ;
  rdfs:label "location of VCAB-DP1-BP-40"@en ;
  geo:lat 35.8648067 ;
  geo:long -120.6195831 ;
  geo:alt 12.75 ;
  sosa:isSampleOf <earth> .

<VCAB-DP1-BP-40#groundDisplacementSpeed>  rdf:type    sosa:ObservableProperty , ssn:Property ;
  rdfs:label "the ground displacement speed at location of VCAB-DP1-BP-40"@en ;
  sosa:isObservedBy <VCAB-DP1-BP-40> .

<VCAB-DP1-BP-40?t=2017-04-18T08%3A23%3A00-07%3A00> rdf:type sosa:Observation ;
  sosa:madeBySensor <VCAB-DP1-BP-40> ; 
  sosa:hasFeatureOfInterest  <VCAB-DP1-BP-40#location> ;
  sosa:observedProperty  <VCAB-DP1-BP-40#groundDisplacementSpeed> ;
  sosa:hasResult [
     rdf:type qudt-1-1:QuantityValue ;
     qudt-1-1:numericValue "5e-4"^^xsd:double ;
     qudt-1-1:unit qudt-unit-1-1:CentimeterPerSecond ] ;
  sosa:resultTime "2017-04-18T08:23:00-07:00"^^xsd:dateTimeStamp .
```

</div>

</div>

<div class="buttonpanel" style="justify-content: center;">

\[[Show all SOSA and SSN terms](#)\] \[[Show only core SOSA terms](#)\]

</div>

</div>

<div id="sunspots" class="section">

### B.6 Number of sunspots

An RDF file containing a [graph corresponding to this example is available](./integrated/examples/sunspots.ttl).

<div class="example">

<div class="example-title marker">

Example 16

</div>

``` hljs
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix time: <http://www.w3.org/2006/time#>.
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@base <http://example.org/data/> .

# The result of an observation of the sunspot number is available a few minutes 
# after the phenomenon time, due to the light travel duration.

<Observation/7536> rdf:type sosa:Observation ;
  sosa:observedProperty  <Sun#sunspotNumber> ;
  sosa:hasSimpleResult 66 ;
  sosa:phenomenonTime [
    rdf:type time:Instant ;
    time:inXSDDateTimeStamp "2017-03-31T11:51:42+00:00"^^xsd:dateTimeStamp ] ;
  sosa:resultTime "2017-03-31T12:00:00+00:00"^^xsd:dateTimeStamp .
```

</div>

</div>

<div id="spinning-cups" class="section">

### B.7 Wind sensor spinning cups

<div class="buttonpanel" style="justify-content: center;">

\[[Show all SOSA and SSN terms](#)\] \[[Show only core SOSA terms](#)\]

</div>

<div class="ssn">

An RDF file containing a [graph corresponding to this example is available](./integrated/examples/spinning-cups.ttl).

<div class="example">

<div class="example-title marker">

Example 17

</div>

``` hljs
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix ssn:  <http://www.w3.org/ns/ssn/> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@base <http://example.org/data/> .

# movements of spinning cups on wind sensor #14 serves as proxies for the wind speed
# at the location of the wind sensor.

<windSensor/14> rdf:type sosa:Sensor ;
  sosa:observes <location/4687#windSpeed> .

# wind sensor #14 detected some movement of spinning cups, from which originated the
# observations #147 and #148.

<windSensor/14> rdf:type sosa:Sensor ;
  sosa:madeObservation <observation/147> , <observation/148> ; 
  ssn:detects <observation/147#spinningCupsMovement> , <observation/148#spinningCupsMovement> .

# observation #147 was originated by the movement of the spinning cups of sensor #14.
# the result of observations #147 and #148 is using some custom datatype that encodes the unit of measure.

<observation/147> rdf:type sosa:Observation ;
  sosa:observedProperty <location/4687#windSpeed> ;
  sosa:madeBySensor <windSensor/14> ;
  ssn:wasOriginatedBy <observation/147#spinningCupsMovement> ;
  sosa:resultTime "2017-04-12T12:00:00Z"^^xsd:dateTime ;
  sosa:hasSimpleResult "47 km/h"^^<speed> .

<observation/147#spinningCupsMovement> rdf:type ssn:Stimulus ;
  ssn:isProxyFor <location/4687#windSpeed> .

<observation/148> rdf:type sosa:Observation ;
  sosa:observedProperty <location/4687#windSpeed> ;
  sosa:madeBySensor <windSensor/14> ;
  ssn:wasOriginatedBy <observation/148#spinningCupsMovement> ;
  sosa:resultTime "2017-04-12T12:01:00Z"^^xsd:dateTime ;
  sosa:hasSimpleResult "43 km/h"^^<speed> .

<observation/148#spinningCupsMovement> rdf:type ssn:Stimulus ;
  ssn:isProxyFor <location/4687#windSpeed> .
```

</div>

</div>

<div class="sosa" style="display: none">

An RDF file containing a [graph corresponding to this example is available](./integrated/examples/spinning-cups-sosa.ttl).

<div class="example">

<div class="example-title marker">

Example 18

</div>

``` hljs
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@base <http://example.org/data/> .

# movements of spinning cups on wind sensor #14 serves as proxies for the wind speed
# at the location of the wind sensor.

<windSensor/14> rdf:type sosa:Sensor ;
  sosa:observes <location/4687#windSpeed> .

# wind sensor #14 made observations #147 and #148.

<windSensor/14> rdf:type sosa:Sensor ;
  sosa:madeObservation <observation/147> , <observation/148> .

# the result of observations #147 and #148 is using some custom datatype that encodes the unit of measure.

<observation/147> rdf:type sosa:Observation ;
  sosa:observedProperty <location/4687#windSpeed> ;
  sosa:madeBySensor <windSensor/14> ;
  sosa:resultTime "2017-04-12T12:00:00Z"^^xsd:dateTime ;
  sosa:hasSimpleResult "47 km/h"^^<speed> .

<observation/148> rdf:type sosa:Observation ;
  sosa:observedProperty <location/4687#windSpeed> ;
  sosa:madeBySensor <windSensor/14> ;
  sosa:resultTime "2017-04-12T12:01:00Z"^^xsd:dateTime ;
  sosa:hasSimpleResult "43 km/h"^^<speed> .
```

</div>

</div>

<div class="buttonpanel" style="justify-content: center;">

\[[Show all SOSA and SSN terms](#)\] \[[Show only core SOSA terms](#)\]

</div>

</div>

<div id="ice-core" class="section">

### B.8 Ice Core

<div class="buttonpanel" style="justify-content: center;">

\[[Show all SOSA and SSN terms](#)\] \[[Show only core SOSA terms](#)\]

</div>

<div class="ssn">

In order to characterize a thing with a large extent, or which is not directly accessible, the usual observational strategy is to obtain one or more samples. Observations may then be made more conveniently on the samples, with the intention of characterizing the larger thing. This intentionality is captured using the property `sosa:isSampleOf`.

In the following example, the ice core is a sample of the Antarctic ice sheet, and observations are made on the ice core.

A convenient side effect of this feature is that all observations related to the larger thing (the ice sheet) can be found, and then potentially joined together in a meta-analysis in order to characterize that.

An RDF file containing a [graph corresponding to this example is available](./integrated/examples/ice-core.ttl).

<div class="example">

<div class="example-title marker">

Example 19

</div>

``` hljs
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix time: <http://www.w3.org/2006/time#>.
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix ssn:  <http://www.w3.org/ns/ssn/> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix geo: <http://www.w3.org/2003/01/geo/wgs84_pos#>.
@base <http://example.org/data/> .


# The CO2 level observed in an ice core is 240 parts per million.
# the ice core is a sample of the polar ice sheet of Antarctica. 

<http://dbpedia.org/resource/Antarctic_ice_sheet> a sosa:FeatureOfInterest ;
  sosa:hasSample <iceCore/12>, <iceCore/13>, <iceCore/14> .

<iceCore/12> rdf:type sosa:Sample ;
  sosa:isSampleOf <http://dbpedia.org/resource/Antarctic_ice_sheet> ;
  sosa:isResultOf <WellDrilling/4578> ;
  sosa:madeBySampler <thermalDrill/2> .

  <WellDrilling/4578> a sosa:Sampling ;
    geo:lat -73.35 ; 
    geo:long 9.32 ;
    sosa:hasResult <iceCore/12> ;
    sosa:madeBySampler <thermalDrill/2> ;
    sosa:resultTime "2017-04-03T11:12:00Z"^^xsd:dateTime ;
    sosa:hasFeatureOfInterest <http://dbpedia.org/resource/Antarctic_ice_sheet> .

<iceCore/12#observation> a sosa:Observation ;
  sosa:observedProperty <iceCore/12#CO2> ;
  sosa:hasSimpleResult 240 .

# using SSN one can explicitly state that <iceCore/12#CO2> is the property of <iceCore/12> .

<iceCore/12#CO2> ssn:isPropertyOf <iceCore/12> .
```

</div>

</div>

<div class="sosa" style="display: none">

An RDF file containing a [graph corresponding to this example is available](./integrated/examples/ice-core-sosa.ttl).

<div class="example">

<div class="example-title marker">

Example 20

</div>

``` hljs
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix time: <http://www.w3.org/2006/time#>.
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix geo: <http://www.w3.org/2003/01/geo/wgs84_pos#>.
@base <http://example.org/data/> .


# The CO2 level observed in an ice core is 240 parts per million.
# the ice core is a sample of the polar ice sheet of Antarctica. 

<http://dbpedia.org/resource/Antarctic_ice_sheet> a sosa:FeatureOfInterest ;
  sosa:hasSample <iceCore/12>, <iceCore/13>, <iceCore/14> .

<iceCore/12> rdf:type sosa:Sample ;
  sosa:isSampleOf <http://dbpedia.org/resource/Antarctic_ice_sheet> ;
  sosa:isResultOf <WellDrilling/4578> ;
  sosa:madeBySampler <thermalDrill/2> .

  <WellDrilling/4578> a sosa:Sampling ;
    geo:lat -73.35 ; 
    geo:long 9.32 ;
    sosa:hasResult <iceCore/12> ;
    sosa:madeBySampler <thermalDrill/2> ;
    sosa:resultTime "2017-04-03T11:12:00Z"^^xsd:dateTime ;
    sosa:hasFeatureOfInterest <http://dbpedia.org/resource/Antarctic_ice_sheet> .

<iceCore/12#observation> a sosa:Observation ;
  sosa:observedProperty <iceCore/12#CO2> ;
  sosa:hasSimpleResult 240 .
```

</div>

</div>

<div class="buttonpanel" style="justify-content: center;">

\[[Show all SOSA and SSN terms](#)\] \[[Show only core SOSA terms](#)\]

</div>

</div>

<div id="dht22-description" class="section">

### B.9 DHT22 Description

<div class="buttonpanel" style="justify-content: center;">

\[[Show all SOSA and SSN terms](#)\] \[[Show only core SOSA terms](#)\]

</div>

<div class="ssn">

An RDF file containing a [graph corresponding to this example is available](./integrated/examples/dht22.ttl).

<div class="example">

<div class="example-title marker">

Example 21

</div>

``` hljs
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#>.
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix qudt-1-1: <http://qudt.org/1.1/schema/qudt#> .
@prefix qudt-unit-1-1: <http://qudt.org/1.1/vocab/unit#> .
@prefix schema: <http://schema.org/>.

@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix ssn: <http://www.w3.org/ns/ssn/> .
@prefix ssn-system: <http://www.w3.org/ns/ssn/systems/> .

@prefix rdfp: <https://w3id.org/rdfp/>.

@base <http://example.org/data/> .


<DHT22#Procedure> a sosa:Procedure ;
  ssn:hasOutput <DHT22#output> .

<DHT22#output> a ssn:Output , rdfp:GraphDescription ;
  rdfs:comment "The output is a RDF Graph that describes both the temperature and the humidity. It can be validated by a SHACL shapes graph."@en ;
  rdfp:presentedBy [
    a rdfp:GraphDescription ;
    rdfp:validationRule <shacl_shapes_graph> ;
  ] .


<DHT22/4578> a ssn:System ;
  rdfs:comment "DHT22 sensor #4578 contains a humidity and a temperature sensor."@en ;
  rdfs:seeAlso <https://www.sparkfun.com/datasheets/Sensors/Temperature/DHT22.pdf> ;
  ssn:hasSubSystem <DHT22/4578#TemperatureSensor>, <DHT22/4578#HumiditySensor> .



<DHT22/4578#TemperatureSensor> a sosa:Sensor , ssn:System ;
  rdfs:comment "The embedded temperature sensor, a specific instance of temperature sensor."@en ;
  ssn-system:hasOperatingRange <DHT22/4578#TemperatureSensorOperatingRange> ; 
  ssn-system:hasSystemCapability <DHT22/4578#TemperatureSensorCapability> ;
  ssn:implements <DHT22#Procedure> .

<DHT22/4578#HumiditySensor> a sosa:Sensor , ssn:System ;
  rdfs:comment "The embedded humidity sensor, a specific instance of humidity sensor."@en ;
  ssn-system:hasOperatingRange <DHT22/4578#HumiditySensorOperatingRange> ;
  ssn:implements <DHT22#Procedure> .



<DHT22/4578#TemperatureSensorOperatingRange> a ssn-system:OperatingRange ;
  rdfs:comment "The conditions in which the DHT22 temperature sensor is expected to operate."@en ;
  ssn-system:inCondition <NormalTemperatureCondition> , <NormalHumidityCondition> .

<DHT22/4578#HumiditySensorOperatingRange> a ssn-system:OperatingRange ;
  rdfs:comment "The conditions in which the DHT22 humidity sensor is expected to operate."@en ;
  ssn-system:inCondition <NormalTemperatureCondition> , <NormalHumidityCondition> .



<NormalOperatingCondition> a ssn-system:Condition , schema:PropertyValue ;
  rdfs:comment "A temperature range of -40 to 80 Celsius."@en ;
  schema:minValue -40.0 ;
  schema:maxValue 80.0 ;
  schema:unitCode qudt-unit-1-1:DegreeCelsius .

<NormalHumidityCondition> a ssn-system:Condition , schema:PropertyValue ;
  rdfs:comment "A relative humidity range of 5 to 85 %."@en ;
  schema:minValue 5.0 ;
  schema:maxValue 85.0 ;
  schema:unitCode qudt-unit-1-1:Percent .



<DHT22/4578#TemperatureSensorCapability> a ssn:Property , ssn-system:SystemCapability , schema:PropertyValue ;
  rdfs:comment "The capabilities of the temperature sensor in normal temperature and humidity conditions." ;
  ssn-system:inCondition <NormalTemperatureCondition> , <NormalHumidityCondition> ;
  ssn-system:hasSystemProperty <DHT22/4578#TemperatureSensorAccuracy> , <DHT22/4578#TemperatureSensorSensitivity> , <DHT22/4578#TemperatureSensorRepeatability> , <DHT22/4578#TemperatureSensorFrequency> .

<DHT22/4578#TemperatureSensorAccuracy> a ssn:Property , ssn-system:Accuracy , schema:PropertyValue ;
  rdfs:comment "The accuracy of the temperature sensor is +-0.5 °C in normal temperature and humidity conditions."@en ;
  schema:minValue -0.5 ;
  schema:maxValue 0.5 ;
  schema:unitCode qudt-unit-1-1:DegreeCelsius .

<DHT22/4578#TemperatureSensorSensitivity> a ssn:Property , ssn-system:Sensitivity , ssn-system:Resolution , schema:PropertyValue ;
  rdfs:comment "The sensitivity and resolution of the temperature sensor is 0.1 °C in normal temperature and humidity conditions."@en ;
  schema:value 0.1 ;
  schema:unitCode qudt-unit-1-1:DegreeCelsius .

<DHT22/4578#TemperatureSensorPrecision> a ssn:Property , ssn-system:Precision , schema:PropertyValue ;
  rdfs:comment "The precision (= repeatability) of the temperature sensor is +-0.2 °C in normal temperature and humidity conditions."@en ;
  schema:minValue 0.2 ;
  schema:maxValue 0.2 ;
  schema:unitCode qudt-unit-1-1:DegreeCelsius .

<DHT22/4578#TemperatureSensorFrequency> a ssn:Property , ssn-system:Frequency , schema:PropertyValue ;
  rdfs:comment "The smallest possible time between one observation and the next is 2 s on average."@en ;
  schema:value 2 ;
  schema:unitCode qudt-unit-1-1:Second .


<observation/1087> rdf:type sosa:Observation ;
  sosa:madeBySensor <DHT22/4578#TemperatureSensor> ;
  sosa:usedProcedure <DHT22#Procedure> ;
  ssn-system:qualityOfObservation <observation/1087#quality> ;


# one may classify the quality of observation using some class:

<observation/1087#quality> rdf:type ex:FairQuality .


# one may use some other ontology to further qualify this quality.

<observation/1087#quality>
  ex:evaluatedBy <Tom> ;
  ex:confidenceValue "6"^^xsd:integer;
  rdfs:comment """Tom gave a confidence value of 6 out of 10 on this observation."""@en .

# one may use some quantity ontology.

@prefix qudt-1-1: <http://qudt.org/1.1/schema/qudt#> .
@prefix qudt-unit-1-1: <http://qudt.org/1.1/vocab/unit#> .

<observation/1087#quality> rdf:type qudt-1-1:Quantity ;
  qudt-1-1:quantityValue [
    rdf:type qudt-1-1:QuantityValue ;
    qudt-1-1:numericValue "98.4"^^xsd:double ;
    qudt-1-1:unit qudt-unit-1-1:Percent ] .
```

</div>

</div>

<div class="sosa" style="display: none">

An RDF file containing a [graph corresponding to this example is available](./integrated/examples/dht22-sosa.ttl).

<div class="example">

<div class="example-title marker">

Example 22

</div>

``` hljs
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#>.
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix qudt-1-1: <http://qudt.org/1.1/schema/qudt#> .
@prefix qudt-unit-1-1: <http://qudt.org/1.1/vocab/unit#> .
@prefix schema: <http://schema.org/>.

@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix ssn: <http://www.w3.org/ns/ssn/> .
@prefix ssn-system: <http://www.w3.org/ns/ssn/systems/> .

@prefix rdfp: <https://w3id.org/rdfp/>.

@base <http://example.org/data/> .


<DHT22#Procedure> a sosa:Procedure .

<DHT22/4578> a sosa:Platform ;
  rdfs:comment "DHT22 sensor #4578 contains a humidity and a temperature sensor."@en ;
  rdfs:seeAlso <https://www.sparkfun.com/datasheets/Sensors/Temperature/DHT22.pdf> .


<DHT22/4578#TemperatureSensor> a sosa:Sensor ;
  sosa:isHostedBy <DHT22/4578> .
  rdfs:comment "The embedded temperature sensor, a specific instance of temperature sensor."@en .


<observation/1087> a sosa:Observation ;
  sosa:madeBySensor <DHT22/4578#TemperatureSensor> ;
  sosa:usedProcedure <DHT22#Procedure> .
```

</div>

</div>

<div class="buttonpanel" style="justify-content: center;">

\[[Show all SOSA and SSN terms](#)\] \[[Show only core SOSA terms](#)\]

</div>

</div>

<div id="dht22-deployment" class="section">

### B.10 DHT22 Deployment

<div class="buttonpanel" style="justify-content: center;">

\[[Show all SOSA and SSN terms](#)\] \[[Show only core SOSA terms](#)\]

</div>

<div class="ssn">

This example shows how the conditions (temperature and humidity) in a room may be measured using one or more sensors. Each sensor observes the conditions in its immediate vicinity, and the values are then used to characterize the room.

In Room 145 one of the walls is external in the building, so there is expected to be a temperature gradient across the room, and there are two sensors on different walls. In room 245 there is one sensor on the south wall. Each of these locations corresponds to a `sosa:Sample` of the entire room. The wall also serves as a `sosa:Platform` on which the sensors are mounted.

An RDF file containing a [graph corresponding to this example is available](./integrated/examples/dht22-deployment.ttl).

<div class="example">

<div class="example-title marker">

Example 23

</div>

``` hljs
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#>.
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix qudt-1-1: <http://qudt.org/1.1/schema/qudt#> .
@prefix qudt-unit-1-1: <http://qudt.org/1.1/vocab/unit#> .
@prefix schema: <http://schema.org/>.

@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix ssn: <http://www.w3.org/ns/ssn/> .
@prefix ssn-system: <http://www.w3.org/ns/ssn/systems/> .

@base <http://example.org/data/> .


<Room145> a sosa:FeatureOfInterest ;
  rdfs:label "Room #145"@en ;
  sosa:hasSample <Room145/east> ;
  sosa:hasSample <Room145/south> .

  <Room145/east> a sosa:Sample , sosa:FeatureOfInterest , sosa:Platform ;
    rdfs:label "East wall of room #145."@en ;
    rdfs:comment "This wall hosts PCB Board 1 with DHT22 temperature and humidity sensor #4578."@en ;
    sosa:hosts <PCBBoard1> .

  <Room145/south> a sosa:Sample , sosa:FeatureOfInterest , sosa:Platform ;
    rdfs:label "South wall of room #145."@en ;
    rdfs:comment "This wall hosts PCB Board 2 with DHT22 temperature and humidity sensor #4579."@en ;
    sosa:hosts <PCBBoard2> .


<Room245> a sosa:FeatureOfInterest ;
  rdfs:label "Room #245"@en ;
  sosa:hasProperty <Room245#temperature> , <Room245#humidity> ;
  sosa:hasSample <Room245/south> .

  <Room245/south> a sosa:Sample , sosa:FeatureOfInterest , sosa:Platform ;
    rdfs:label "South wall of room #245."@en ;
    sosa:hosts <PCBBoard3> .





<PCBBoard1> a ssn:System , sosa:Platform ;
  rdfs:label "PCB Board 1"@en ;
  rdfs:comment "PCB Board 1 hosts DHT22 temperature and humidity sensor #4578 permanently, one can say it has it as one of its subsystems."@en ;
  sosa:hosts <DHT22/4578> ;
  ssn:hasSubSystem <DHT22/4578> .

  <DHT22/4578> a ssn:System ;
    rdfs:label "DHT22 sensor #4578"@en ;
    sosa:isHostedBy <PCBBoard1> .


<PCBBoard2> a ssn:System , sosa:Platform ;
  rdfs:label "PCB Board 2"@en ;
  rdfs:comment "PCB Board 2 hosts DHT22 temperature and humidity sensor #4579 permanently, one can say it has it as one of its subsystems."@en ;
  sosa:hosts <DHT22/4578> ;
  ssn:hasSubSystem <DHT22/4578> .

  <DHT22/4579> a ssn:System ;
    rdfs:label "DHT22 sensor #4579."@en ;
    sosa:isHostedBy <PCBBoard2> .


<PCBBoard3> a ssn:System , sosa:Platform ;
  rdfs:label "PCB Board 3"@en ;
  rdfs:comment "PCB Board 3 hosts DHT22 temperature and humidity sensor #4580 permanently, one can say it has it as one of its subsystems."@en ;
  sosa:hosts <DHT22/4578> ;
  ssn:hasSubSystem <DHT22/4578> .

  <DHT22/4580> a ssn:System ;
    rdfs:label "DHT22 sensor #4580."@en ;
    sosa:isHostedBy <PCBBoard3> .




<Room245Deployment> a ssn:Deployment ;
  rdfs:comment "Deployment of PCB Board 3 on the south wall of room #245 for the purpose of observing the temperature and humidity of room #245."@en ;
  ssn:deployedOnPlatform <Room245/south> ;
  ssn:deployedSystem <PCBBoard3> ;
  ssn:forProperty <Room245#temperature> , <Room245#humidity> .


<Room145Deployment> a ssn:Deployment ;
  rdfs:comment "Deployment of PCB Board 1 and 2 on the east and south wall of room #145, respectively, for the purpose of observing the temperature and humidity of room #145."@en ;
  ssn:deployedOnPlatform <Room245/east> , <Room245/south> ;
  ssn:deployedSystem <PCBBoard1> , <PCBBoard2> ;
  ssn:forProperty <Room145#temperature> , <Room145#humidity> .
```

</div>

</div>

<div class="sosa" style="display: none">

An RDF file containing a [graph corresponding to this example is available](./integrated/examples/dht22-deployment-sosa.ttl).

<div class="example">

<div class="example-title marker">

Example 24

</div>

``` hljs
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#>.
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
@prefix qudt-1-1: <http://qudt.org/1.1/schema/qudt#> .
@prefix qudt-unit-1-1: <http://qudt.org/1.1/vocab/unit#> .
@prefix schema: <http://schema.org/>.

@prefix sosa: <http://www.w3.org/ns/sosa/> .

@base <http://example.org/data/> .


<Room145> a sosa:FeatureOfInterest ;
  rdfs:label "Room #145"@en ;
  sosa:hasSample <Room145/east> ;
  sosa:hasSample <Room145/south> .

  <Room145/east> a sosa:Sample , sosa:FeatureOfInterest , sosa:Platform ;
    rdfs:label "East wall of room #145."@en ;
    rdfs:comment "This wall hosts PCB Board 1 with DHT22 temperature and humidity sensor #4578."@en ;
    sosa:hosts <PCBBoard1> .

  <Room145/south> a sosa:Sample , sosa:FeatureOfInterest , sosa:Platform ;
    rdfs:label "South wall of room #145."@en ;
    rdfs:comment "This wall hosts PCB Board 2 with DHT22 temperature and humidity sensor #4579."@en ;
    sosa:hosts <PCBBoard2> .


<Room245> a sosa:FeatureOfInterest ;
  rdfs:label "Room #245"@en ;
  sosa:hasProperty <Room245#temperature> , <Room245#humidity> ;
  sosa:hasSample <Room245/south> .

  <Room245/south> a sosa:Sample , sosa:FeatureOfInterest , sosa:Platform ;
    rdfs:label "South wall of room #245."@en ;
    sosa:hosts <PCBBoard3> .


<PCBBoard1> a sosa:Platform ;
  rdfs:label "PCB Board 1"@en ;
  rdfs:comment "PCB Board 1 hosts DHT22 temperature and humidity sensor #4578 permanently."@en ;
  sosa:hosts <DHT22/4578> .

  <DHT22/4578> a sosa:Platform ;
    rdfs:label "DHT22 sensor #4578"@en ;
    sosa:isHostedBy <PCBBoard1> .


<PCBBoard2> a sosa:Platform ;
  rdfs:label "PCB Board 2"@en ;
  rdfs:comment "PCB Board 2 hosts DHT22 temperature and humidity sensor #4579 permanentlys."@en ;
  sosa:hosts <DHT22/4578> .

  <DHT22/4579> a sosa:Platform ;
    rdfs:label "DHT22 sensor #4579."@en ;
    sosa:isHostedBy <PCBBoard2> .


<PCBBoard3> a sosa:Platform ;
  rdfs:label "PCB Board 3"@en ;
  rdfs:comment "PCB Board 3 hosts DHT22 temperature and humidity sensor #4580 permanently."@en ;
  sosa:hosts <DHT22/4578> .

  <DHT22/4580> a sosa:Platform ;
    rdfs:label "DHT22 sensor #4580."@en ;
    sosa:isHostedBy <PCBBoard3> .
```

</div>

</div>

</div>

<div id="ip68-smart-sensor" class="section">

### B.11 IP68 Smart Sensor

<div>

This example describes the IP68 Smart Sensor that and some of its capabilities and operating ranges. A specific IP68 Smart Sensor observes the air temperature, and its own battery state.

An RDF file containing a [graph corresponding to this example is available](./integrated/examples/dht22-deployment-sosa.ttl).

<div class="example">

<div class="example-title marker">

Example 25

</div>

``` hljs
@prefix rdf:  <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix geo: <http://www.w3.org/2003/01/geo/wgs84_pos#> .
@prefix gr: <http://purl.org/goodrelations/v1#> .
@prefix org: <http://www.w3.org/ns/org#> .
@prefix schema: <http://schema.org/> .
@prefix sosa: <http://www.w3.org/ns/sosa/> .
@prefix ssn: <http://www.w3.org/ns/ssn/> .
@prefix ssn-system: <http://www.w3.org/ns/ssn/systems/> .
@prefix qudt-unit-1-1: <http://qudt.org/vocab/unit#> .
@prefix prov: <http://www.w3.org/ns/prov#>.
@prefix owl: <http://www.w3.org/2002/07/owl#>.
@prefix seas: <https://w3id.org/seas/>.
@prefix cdt: <http://w3id.org/lindt/custom_datatypes#>.

@base <https://data.grandlyon.com/> .

<Organization/1> a org:Organization ;
    owl:sameAs <http://dbpedia.org/page/Metropolis_of_Lyon> .

<Air> a sosa:FeatureOfInterest ;
  rdfs:label "The air."@en .

<IP68_Outdoor_Temperature_Sensor> a owl:Class , gr:ProductOrServiceModel ;
  gr:name "IP68 Outdoor Temperature Sensor"@en ;
  rdfs:label "IP68 Outdoor Temperature Sensor"@en ;
  rdfs:subClassOf [
    owl:onProperty ssn-system:hasOperatingRange ;
    owl:hasValue <IP68_Outdoor_Temperature_Sensor#operatingRange> ] ;
  rdfs:subClassOf [
    owl:onProperty ssn-system:hasSystemCapability ;
    owl:hasValue <IP68_Outdoor_Temperature_Sensor#systemCapability> ] .

<IP68_Outdoor_Temperature_Sensor#operatingRange> a ssn-system:OperatingRange , ssn:Property ;
  ssn-system:inCondition <IP68_Outdoor_Temperature_Sensor#normalOperatingCondition> .

<IP68_Outdoor_Temperature_Sensor#normalOperatingCondition> a ssn-system:Condition , schema:PropertyValue ;
  rdfs:comment "A temperature range of -20 to 70 Celsius."@en ;
  schema:minValue -20.0 ;
  schema:maxValue 70.0 ;
  schema:unitCode qudt-unit-1-1:DegreeCelsius .

<IP68_Outdoor_Temperature_Sensor#systemCapability> a ssn:Property , ssn-system:SystemCapability ;
  rdfs:comment "The sensor capability in normal operating conditions."@en ;
  ssn-system:hasSystemProperty <IP68_Outdoor_Temperature_Sensor#RFSensitivity> , <IP68_Outdoor_Temperature_Sensor#TemperatureAccuracy> , <IP68_Outdoor_Temperature_Sensor#TemperatureResolution> , <IP68_Outdoor_Temperature_Sensor#BatteryAccuracy> , <IP68_Outdoor_Temperature_Sensor#BatteryResolution> ;
  ssn-system:inCondition <IP68_Outdoor_Temperature_Sensor#normalOperatingCondition> .

<IP68_Outdoor_Temperature_Sensor#RFSensitivity> a ssn:Property , ssn-system:Sensitivity , schema:PropertyValue ;
  schema:value -137 ;
  schema:unitCode qudt-unit-1-1:DecibelReferredToOneMilliwatt .

<IP68_Outdoor_Temperature_Sensor#TemperatureAccuracy> a ssn:Property , ssn-system:Accuracy , schema:PropertyValue ;
  ssn:forProperty <Air?lat=45.75&long=4.85#temperature> ;
  schema:minValue -0.2 ;
  schema:maxValue 0.2 ;
  schema:unitCode qudt-unit-1-1:DegreeCelsius .

<IP68_Outdoor_Temperature_Sensor#TemperatureResolution> a ssn:Property , ssn-system:Resolution , schema:PropertyValue ;
  ssn:forProperty <Air?lat=45.75&long=4.85#temperature> ;
  schema:value 0.0625 ;
  schema:unitCode qudt-unit-1-1:DegreeCelsius .

<IP68_Outdoor_Temperature_Sensor#BatteryResolution> a ssn:Property , ssn-system:Resolution , schema:PropertyValue ;
  ssn:forProperty <Sensor/SL-T-P1#battery> ;
  schema:value 3.937e-3 ;
  schema:unitCode qudt-unit-1-1:Percent .

<Air?lat=45.75&long=4.85> a sosa:Sample ;
  rdfs:label "The air at lat 45.75 and long 4.85."@en ;
  sosa:isSampleOf <Air> ;
  ssn:hasProperty <Air?lat=45.75&long=4.85#temperature> .

<Air?lat=45.75&long=4.85#temperature> a ssn:Property , sosa:ObservableProperty ;
  ssn:isPropertyOf <Air?lat=45.75&long=4.85> .

<Sensor/SL-T-P1> a gr:ProductOrService, sosa:Sensor , seas:LoRaCommunicationDevice , <IP68_Outdoor_Temperature_Sensor> ;
    gr:hasBrand [ a gr:Brand ; gr:name "Sensing Labs"@en ] ;
    geo:alt 100.0 ;
    geo:lat 45.75 ;
    geo:lon 4.85 ;
    ssn:implements <IP68_Outdoor_Temperature_Sensor#temperatureSensingProcedure> ;
    ssn:implements <IP68_Outdoor_Temperature_Sensor#batterySensingProcedure> ;
    ssn:observes <Sensor/SL-T-P1#battery> ;
    ssn:observes <Air?lat=45.75&long=4.85#temperature> .

<Deployment/SL-T-P1/2017-06-06> a ssn:Deployment ;
  ssn:deployedSystem <Sensor/SL-T-P1> ;
  prov:startedAtTime "2017-06-06"^^xsd:date ;
  prov:wasAssociatedWith <Organization/1> ;
  ssn:deployedOnPlatform <Tree/1> .

<Observation/5872357#temperature> a sosa:Observation ;
    sosa:hasSimpleResult "64.5244681928429 Cel"^^cdt:ucum ;
    sosa:madeBySensor <Sensor/SL-T-P1> ;
    sosa:hasFeatureOfInterest <Air?lat=45.75&long=4.85> ;
    sosa:observedProperty <Air?lat=45.75&long=4.85#temperature> ;
    sosa:resultTime "2017-06-20T21:49:18+00:00"^^xsd:dateTime .

<Observation/5872357#battery> a sosa:Observation ;
    sosa:hasSimpleResult "73.2 %"^^cdt:ucum ;
    sosa:madeBySensor <Sensor/SL-T-P1> ;
    sosa:hasFeatureOfInterest <Sensor/SL-T-P1> ;
    sosa:observedProperty <Sensor/SL-T-P1#battery> ;
    sosa:resultTime "2017-06-20T21:49:18+00:00"^^xsd:dateTime .
```

</div>

</div>

</div>

<div id="omxml-examples" class="section">

### B.12 Examples from O&M

An XML implementation of the Observations and Measurements specification is available from OGC \[[OandM](#bib-OandM)\], known as \[[OMXML](#bib-OMXML)\]. Annex C in that document contains a large set of examples. To assist users of O&M to understand SOSA/SSN, and potentially to migrate services based on OMXML to SOSA/SSN, an RDF file containing a [graph corresponding to the OMXML examples is provided](./integrated/examples/om-20.ttl).

Note that in some cases the information contained in the OMXML examples goes beyond what is supported directly by SOSA/SSN, so the examples use terms from some other well known RDF vocabularies, such as \[[GeoSPARQL](#bib-GeoSPARQL)\], \[[QUDT](#bib-QUDT)\], \[[owl-time](#bib-owl-time)\], and \[[prov-o](#bib-prov-o)\], as well as the [sample relations](#Sample_Relations) module. In some cases these only approximate the semantics of the OMXML examples. This is indicated in editorial notes embedded in the RDF file. In a few places where there was no well-known RDF implementation matching the requirements, the details have been omitted.

</div>

</div>

<div id="acknowledgments" class="section appendix">

## C. Acknowledgments

The Editors recognize the major contribution of the members of the original W3C Semantic Sensor Networks Incubator Group. The editors also gratefully acknowledge the contributions made to this document by all members of the SSN subgroup of the Spatial Data on the Web working group.

</div>

<div id="changes" class="section appendix">

## D. Change History

A full change-log is available on [GitHub](https://github.com/w3c/sdw/commits/gh-pages/ssn).

## Changes since Original [(https://www.w3.org/2005/Incubator/ssn/XGR-ssn-20110628/)](https://www.w3.org/2005/Incubator/ssn/XGR-ssn-20110628/)

1.  The DUL ontology, that was imported in SSN, is no longer imported and all axioms using terms from DUL have been removed from SSN and collected in the DUL-SSN alignment module.
2.  The namespace was changed to match the planned namespace for this publication.
3.  The modularization as presented here, including the core, is entirely new.

## Changes since 1st Public Working Draft [(http://www.w3.org/TR/2016/WD-vocab-ssn-20160531/)](https://www.w3.org/TR/2016/WD-vocab-ssn-20160531/)

1.  Correction to include some SSN terms that were unintentionally dropped from the FPWD. Correction to remove an asserted subclass of owl:Thing that was introduced into FPWD (these were both by-products of the DUL removal).
2.  Correction to some https namespace usage that crept into the FPWD.
3.  Transition to the new namespace used by the DUL module.
4.  Inclusion of the DUL alignment and the old SSN (of the SSN-XG) alignment.
5.  ssn:Sensor has been changed to be a subclass of dul:Object instead of dul:Physical Object.
6.  Various typography and spelling errors and consistency of expression in annotation properties have been improved. These do not induce any changes in the intended meaning of the terms.
7.  Specgen 6 has been used to generate the ontology documentation. The popular sketch of SSN structure has been removed.
8.  Object properties ssn:isValueOf, ssn:produces and ssn:featureInObservation, along with a propertychain subproperty of produces and another propertychain subproperty of hasProperty, were introduced unintentionally in the FPWD.

### Changes since 2nd Public Working Draft [(https://www.w3.org/TR/2017/WD-vocab-ssn-20170105/)](https://www.w3.org/TR/2017/WD-vocab-ssn-20170105/)

1.  Changed meta prefix declaration to schema
2.  Added voaf:Vocabulary class to ontology instances
3.  Added dcterms:license statements
4.  Added vann:preferredNamespacePrefix and vann:preferredNamespaceUri statements
5.  Added SOSA and SSN alignment
6.  Added SSN/SOSA alignments with O&M
7.  Consistently added Capitalization of all ontology terms in all rdfs:comments
8.  Addressed naming inconsistency with changes in name to isObservedBy/observes, madeBySensor/madeObservation
9.  Use skos:examples to describe examples of classes/properties
10. Removed history skos:historyNote
11. SOSA-specific changes:
    -   Various typography and spelling errors and consistency of expression in annotation properties have been improved
    -   Added "sosa:hasResult meta:domainIncludes sosa:Actuation" and "sosa:isResultOf meta:rangeIncludes sosa:Actuation"
    -   Changed the defintion of FeatureofInterest to account for actuators
    -   Introduced sosa:actsOnProperty and its inverse property sosa:isActedOnBy
    -   Added madeBySensor property
    -   Renamed invokes and invokedBy to madeActuation and madeByActuator
    -   Changed hostedBy to isHostedBy
    -   Added Sampler (device) and Sampling (act) to SOSA
    -   Added madeSampling and madeBySampler properties
    -   Added Sample to range of hasResult, and to domain or isResultOf
    -   Added hasSimpleResult and hasResult instead of hasValue
    -   Added ObservableProperty and ActuatableProperty
    -   Changed rdfs:comment and skos:definition of sosa:Platform
    -   Refined sosa:Result
    -   Changed sosa:madeByActuator to sosa:actuationMadeBy
    -   Added schema:domainIncludes sosa:Sampling to sosa:observedProperty
    -   Added schema:rangeIncludes time:TemporalEntity and schema:domainIncludes sosa:Sampling to sosa:phenomenonTime
    -   Changed sosa:actuationMadeBy to sosa:madeByActuator
12. SSN-specific changes:
    -   Changed syntax and layout in the alignment to SSN of the SSN-XG
    -   Refine ssn:Property: ObservableProperty in sosa, Property in ssn, old SSN Property equivalent with ssn:Property
    -   Import sosa: "ssn: a owl:Ontology ; owl:imports sosa:."
    -   Update prefix for featureOfInterest in ssn:Observation and ssn:Property definition
    -   Added skos:examples to several rdfs:comments
    -   Changed sub class relation of Accuracy from ssn:MeasurementProperty to ssn:SystemProperty
    -   Changed sub class of ssn:Deployment from DeploymentRelatedProcess to DeploymentRelatedProcedure
    -   Changed DeploymentRelatedProcess Class to DeploymentRelatedProcedure
    -   Changed sub class of ssn:DetectionLimit from ssn:MeasurementProperty to ssn:SystemProperty
    -   Deprecated the ssn:Device class
    -   Changed sub class of ssn:Drift from ssn:MeasurementProperty to ssn:SystemProperty
    -   Changed the rdfs:comment of ssn:Drift to include Actuators
    -   Changed sub class of ssn:Frequency from ssn:MeasurementProperty to ssn:SystemProperty
    -   Changed sub class of ssn:Latency from ssn:MeasurementProperty to ssn:SystemProperty
    -   Changed the rdfs:comment of ssn:Latency to include Actuators
    -   Changed the rdfs:comment of ssn:MaintenanceSchedule to reference the System class only
    -   Changed MeasurementCapability to SystemCapability and changed its axiom from hasMeasurementProperty to hasSystemProperty
    -   Changed MeasurementProperty to SystemProperty
    -   Changed sub class of ssn:MeasurementRange from ssn:MeasurementProperty to ssn:SystemProperty and changed its rdfs:comment
    -   Changed the Observation’s classes qualified property restriction from ssn:featureOfInterest to sosa:hasFeatureOfInterest and ssn:FeatureOfInterest to sosa:FeatureOfInterest
    -   Changed the Observation’s class universal property restrictions from ssn:observationResult to sosa:hasResult and ssn:SensorOutput to sosa:Result
    -   Changed the Observation’s class universal property restriction from ssn:observedProperty to sosa:observedProperty and ssn:ObservedProperty to sosa:ObservableProperty
    -   Changed the Observation’s class qualified property restriction from ssn:observedProperty to sosa:observedProperty and ssn:ObservedProperty to sosa:ObservableProperty
    -   Changed the Observation’s class qualified property restrictions from ssn:observedBy to sosa:madeBySensor and ssn:Sensor to sosa:Sensor
    -   Changed the Observation’s class universal property restrictions from ssn:sensingMethodUsed to sosa:usedProcedure and sosa:usedProcedure
    -   Changed the Observation’s class qualified property restrictions from ssn:sensingMethodUsed to sosa:usedProcedure and sosa:usedProcedure
    -   Changed the minimum cardinality restriction on the Observation class from ssn:observationSamplingTime to sosa:resultTime
    -   Removed ssn:ObservationValue Class
    -   Changed rdfs:comment of ssn:OperatingPowerRange
    -   Changed rdfs:comment of ssn:OperatingProperty
    -   Changed rdfs:comment of ssn:OperatingRange
    -   Changed rdfs:comment of ssn:Output
    -   Changed the Platform’s class universal property restrictions from ssn:attachedSystem
    -   Changed sub class of ssn:Precision from ssn:MeasurementProperty to ssn:SystemProperty
    -   Changed ssn:Process to sosa:Procedure
    -   Changed rdfs:comment for ssn:Property
    -   Changed the Property’s class existential property restrictions class range from ssn:FeatureOfInterest to sosa:FeatureOfInterest
    -   Changed rdfs:comment for ssn:Resolution
    -   Changed sub class of ssn:Resolution from ssn:MeasurementProperty to ssn:SystemProperty
    -   Changed rdfs:comment for ssn:ResponseTime
    -   Changed sub class of ssn:ResponseTime from ssn:MeasurementProperty to ssn:SystemProperty
    -   Changed rdfs:comment for ssn:Selectivity
    -   Changed sub class of ssn:Selectivitye from ssn:MeasurementProperty to ssn:SystemProperty
    -   Removed ssn:Sensing Class
    -   Removed ssn:SensingDevice Class
    -   Changed the Sensor classes existential property restrictions from ssn:hasMeasurementCapability to ssn:SystemCapability and ssn:MeasurementCapability to ssn:SystemCapability
    -   Changed the Sensor classes universal property restriction on ssn:observes to sosa:observes
    -   Changed the Sensor classes existential property restrictions range class from ssn:Sensing to sosa:Procedure
    -   Removed ssn:SensorDataSheet Class
    -   Removed ssn:SensorInput Class
    -   Removed ssn:SensorOutput Class
    -   Changed rdfs:comment for ssn:Stimulus
    -   Changed rdfs:comment for ssn:SurvivalProperty
    -   Changed rdfs:comment for ssn:SurvivalRange
    -   Changed rdfs:comment for ssn:System
    -   Changed the System’s class universal property restriction from ssn:onPlatform to sosa:isHostedBy and ssn:Platform to sosa:Platform
    -   Added a universal property restriction to the System’s class on the hasSystemCapability property with a class range of SystemCapability
    -   Changed rdfs:comment for ssn:SystemLifetime
    -   Added Property Restrictions to SOSA:ActuatableProperty for sosa:isActedOnBy
    -   Added Property Restrictions to SOSA:Actuation for sosa:hasFeatureOfInterest, sosa:hasResult, sosa:resultTime, sosa:usedProcedure, sosa:hasFeatureOfInterest and sosa:actuationMadeBy
    -   Added ssn:ActuationRange Class
    -   Added Property Restrictions to sosa:Actuator for ssn:implements, ssn:forProperty and sosa:MadeActuation and sosa:hasResult
    -   Removed ssn:DeploymentRelatedProcess
    -   Added Property Restrictions to ssn:Input for ssn:hasInput
    -   Added Property Restriction to ssn:MeasurementRange
    -   Added Property Restrictions to sosa:ObservableProperty for isObservedBy, inverseOf sosa:observedProperty and inverseOf ssn:isProxyFor
    -   Added Property Restrictions to ssn:OperatingProperty
    -   Added Property Restrictions to ssn:Precision
    -   Added Property Restrictions to sosa:Result
    -   Added Property Restrictions to sosa:Sample
    -   Added Property Restrictions to sosa:Sampler
    -   Added Property Restrictions to sosa:Sampling
    -   Added Property Restrictions to ssn:SystemProperty
    -   Added sub class of System relation to sosa:Sensor
    -   Added Property Restrictions to ssn:Stimulus
    -   Added Property Restrictions to ssn:SurvivalProperty
    -   Added Property Restrictions to ssn:SurvivalRange
    -   Added Property Restrictions to ssn:System
    -   Removed attachedSystem property
    -   Changed rdfs:comment for ssn:deployedOnPlatform
    -   Removed ssn:deploymentProcessPart
    -   Changed rdfs:comment for ssn:detects
    -   Removed ssn:featureOfInterest property
    -   Changed rdfs:comment for ssn:forProperty and added a skos:example property
    -   Changed rdfs:comment for ssn:hasDeployment
    -   Renamed ssn:hasMeasurementCapability to ssn:hasSystemCapability and changed its rdf:comment
    -   Renamed ssn:hasMeasurementProperty to ssn:hasSystemProperty and changed its rdf:comment
    -   Changed rdfs:comment for ssn:hasOperatingProperty
    -   Changed rdfs:comment for ssn:hasSurvivalProperty
    -   Changed rdfs:comment for ssn:hasSurvivalRange
    -   Changed rdfs:comment for ssn:implementedBy
    -   Changed rdfs:comment for ssn:implements
    -   Changed rdfs:comment for ssn:inCondition and added skos:example property
    -   Changed rdfs:comment for ssn:inDeployment and added skos:example property
    -   Removed ssn:isProducedBy property
    -   Changed rdfs:comment for ssn:isPropertyOf
    -   Changed rdfs:comment for ssn:isProxyFor and added skos:example property
    -   Removed ssn:madeObservation property
    -   Removed ssn:observationResult property
    -   Removed ssn:observationResultTime property
    -   Removed ssn:observationSamplingTime property
    -   Removed ssn:observedProperty property
    -   Changed ssn:observes to sosa:observes, removed sub-property chain for sosa:observes and defined it as sub-property of ssn:forProperty
    -   Removed ssn:ofFeature property
    -   Removed ssn:onPlatform property
    -   Changed rdfs:comment for ssn:qualityOfObservation
    -   Removed ssn:sensingMethodUsed property
    -   Added rdfs:comment for ssn:hasInput
    -   Changed sosa:Platform subclass of dul:PhysicalObject
    -   Removed axiom FunctionalProperty(ssn:isPropertyOf) to account for generic modeling of ssn:Property such as ex:Temperature

### Changes since 3rd Public Working Draft [(https://www.w3.org/TR/2017/WD-vocab-ssn-20170504/)](https://www.w3.org/TR/2017/WD-vocab-ssn-20170504/)

1.  Fixed colouring of O&M module in Figure 1 to be normative
2.  Updated figures in the Axiomatization section
3.  Added examples to Appendix
4.  Added a "at risk" section in Status of This Document section
5.  Reorganized specification sections to have:
    -   One non-normative overview section, with links to the examples that showcase the terms in that section
    -   The normative specification section
    -   Moved ssn:qualityOfObservation, properties related to system capabilities, operating range, and survival range, to horizontal ontology module http://www.w3.org/ns/ssn/systems/ marked at risk
6.  Added new horizontal module for System Capabilities to Figure 1
7.  Fixed errors in class alignments in Dolce-Ultralite Alignment Module, ssn:Sensor to sosa:Sensor, ssn:FeatureOfInterest to sosa:FeatureOfInterest and sosa:Deployment to ssn:Deployment
8.  Fixed errors in property alignments in Dolce-Ultralite Alignment Module, ssn:usedProcedure to sosa:usedProcedure
9.  Applied consistent use of Manchester OWL Syntax in all axioms in SSN/SOSA
10. Fixed error in sosa:actsOnProperty axiom of sosa:Actuation, i.e. changed Qualified Cardinality to Minimum Cardinality
11. Fixed error in the use of Hash URIs and SlashURIs in the System Capabilities module
12. Combined Location and Forecasting in one section and added an example how to model Quantity Values and Unit of Measures
13. Added Wide Review Section and Exit Criteria Section
14. Switched Horizontal Segmentation and Vertical Segmentation sections around
15. Requested bug fixes to correct the SSN/SOSA alignment to DUL

### Changes since W3C Candidate Recommendation 11 July 2017 [(https://www.w3.org/TR/2017/CR-vocab-ssn-20170711/)](https://www.w3.org/TR/2017/CR-vocab-ssn-20170711/)

1.  Made System Capabilities Module informative as of exit criteria
2.  Fixed wrong link in Origins of SSN and SOSA Section to point to Section 6.1
3.  Added Coal Oil Point Reserve and IP68 Smart Sensor examples
4.  Fixed inconsistency in Fig. 6 & 7, i.e. defined the range of property sosa:isActedOnBy as sosa:Actuation
5.  Removed Features at Risk section
6.  Removed Candidate Recommendation Exit Criteria section

</div>

<div id="references" class="section appendix">

## E. References

<div id="normative-references" class="section">

### E.1 Normative references

\[owl-time\]  
[Time Ontology in OWL](https://www.w3.org/TR/owl-time/). Simon Cox; Chris Little. W3C. 19 October 2017. W3C Recommendation. URL: <https://www.w3.org/TR/owl-time/>

</div>

<div id="informative-references" class="section">

### E.2 Informative references

\[GeoSPARQL\]  
[GeoSPARQL - A Geographic Query Language for RDF Data](http://www.opengeospatial.org/standards/geosparql). Matthew Perry; John Herring.10 September 2012. URL: <http://www.opengeospatial.org/standards/geosparql>

\[ISO-19109\]  
[Geographic information -- Rules for application schema](https://www.iso.org/standard/59193.html). ISO. December 2015. URL: <https://www.iso.org/standard/59193.html>

\[ISO-19150-2\]  
[Geographic information -- Ontology -- Part 2: Rules for developing ontologies in the Web Ontology Language (OWL)](https://www.iso.org/standard/57466.html). ISO. July 2015. URL: <https://www.iso.org/standard/57466.html>

\[Lefrancois-et-al-2017\]  
[The SEAS Knowledge Model](https://w3id.org/seas/SEAS-D2_2-SEAS-Knowledge-Model.pdf). Maxime Lefrançois; Jarmo Kalaoja; Takoua Ghariani; Antoine Zimmermann. ITEA2 12004 Smart Energy Aware Systems. 2017. Deliverable 2.2. URL: <https://w3id.org/seas/SEAS-D2_2-SEAS-Knowledge-Model.pdf>

\[OBOE\]  
[OBOE: the Extensible Observation Ontology, version 1.1](https://dx.doi.org/10.5063/F11C1TTM). Mark Schildhauer; Matthew B. Jones; Shawn Bowers; Joshua Madin; Sergeui Krivov; Deana Pennington; Ferdinando Villa; Benjamin Leinfelder; Christopher Jones; Margaret O'Brien.2016. URL: [http://dx.doi.org/10.5063/F11C1TTM](https://dx.doi.org/10.5063/F11C1TTM)

\[OM-Heavy\]  
[An explicit OWL representation of ISO/OGC Observations and Measurements](http://ceur-ws.org/Vol-1063/paper1.pdf) . S.J.D. Cox. CEUR: 6th International Conference on Semantic Sensor Networks. 2013. URL: <http://ceur-ws.org/Vol-1063/paper1.pdf>

\[OM-Lite\]  
[Ontology for observations and sampling features, with alignments to existing models](https://content.iospress.com/articles/semantic-web/sw214). S.J.D. Cox. Semantic Web. 2017. URL: <https://content.iospress.com/articles/semantic-web/sw214>

\[OMXML\]  
[Observations and Measurements - XML Implementation](http://portal.opengeospatial.org/files/41510). S.J.D. Cox. Open Geospatial Consortium. 2010. URL: <http://portal.opengeospatial.org/files/41510>

\[OandM\]  
[Observations and Measurements (O&M)](http://www.opengeospatial.org/standards/om). Simon Cox. Open Geospatial Consortium. 2011. URL: <http://www.opengeospatial.org/standards/om>

\[QUDT\]  
[QUDT - Quantities, Units, Dimensions and Data Types Ontologies](http://www.qudt.org/). Ralph Hodgson; Paul J. Keller; Jack Hodges; Jack Spivak.18 March 2014. URL: <http://www.qudt.org/>

\[Rijgersberg-et-al-2013\]  
[Ontology of Units of Measure and Related Concepts](http://www.semantic-web-journal.net/content/ontology-units-measure-and-related-concepts). Hajo Rijgersberg; Mark van Assem; Jan Top. Semantic Web journal, IOS Press. 2013. URL: <http://www.semantic-web-journal.net/content/ontology-units-measure-and-related-concepts>

\[SDW-BP\]  
[Spatial Data on the Web Best Practices](https://www.w3.org/TR/sdw-bp/). Jeremy Tandy; Linda van den Brink; Payam Barnaghi. W3C. 11 May 2017. W3C Note. URL: <https://www.w3.org/TR/sdw-bp/>

\[SSN-PROV\]  
[Sensor Data Provenance: SSNO and PROV-O Together at Last](http://ceur-ws.org/Vol-1401/paper-05.pdf). Michael Compton; David Corsar; Kerry Taylor. CEUR: 7th International Conference on Semantic Sensor Networks. 2014. URL: <http://ceur-ws.org/Vol-1401/paper-05.pdf>

\[SSNO\]  
[The SSN ontology of the W3C semantic sensor network incubator group](http://www.sciencedirect.com/science/article/pii/S1570826812000571). Michael Compton; Payam Barnaghi; Luis Bermudez; Raúl García-Castro; Oscar Corcho; Simon Cox; John Graybeal; Manfred Hauswirth; Cory Henson; Arthur Herzog; Vincent Huang; Krzysztof Janowicz; W. David Kelsey; Danh Le Phuoc; Laurent Lefort; Myriam Leggieri; Holger Neuhaus; Andriy Nikolov; Kevin Page; Alexandre Passant; Amit Sheth; Kerry Taylor. Web Semantics: Science, Services and Agents on the World Wide Web, 17:25-32 . December 2012. URL: <http://www.sciencedirect.com/science/article/pii/S1570826812000571>

\[SSO-Pattern\]  
[The Stimulus-Sensor-Observation Ontology Design Pattern and its Integration into the Semantic Sensor Network Ontology](http://ceur-ws.org/Vol-668/paper12.pdf). Krzysztof Janowicz; Michael Compton. CEUR: Proceedings of the 3rd International Workshop on Semantic Sensor Networks (SSN10). 2010. URL: <http://ceur-ws.org/Vol-668/paper12.pdf>

\[SensorML\]  
[SensorML: Model and XML Encoding Standard 2.0](http://portal.opengeospatial.org/files/55939). Mike Botts; Alex Robin. OGC. 2014. Encoding Standard, OGC 12-000. URL: <http://portal.opengeospatial.org/files/55939>

\[owl2-syntax\]  
[OWL 2 Web Ontology Language Structural Specification and Functional-Style Syntax (Second Edition)](https://www.w3.org/TR/owl2-syntax/). Boris Motik; Peter Patel-Schneider; Bijan Parsia. W3C. 11 December 2012. W3C Recommendation. URL: <https://www.w3.org/TR/owl2-syntax/>

\[prov-dm\]  
[PROV-DM: The PROV Data Model](https://www.w3.org/TR/prov-dm/). Luc Moreau; Paolo Missier. W3C. 30 April 2013. W3C Recommendation. URL: <https://www.w3.org/TR/prov-dm/>

\[prov-o\]  
[PROV-O: The PROV Ontology](https://www.w3.org/TR/prov-o/). Timothy Lebo; Satya Sahoo; Deborah McGuinness. W3C. 30 April 2013. W3C Recommendation. URL: <https://www.w3.org/TR/prov-o/>

\[prov-overview\]  
[PROV-Overview](https://www.w3.org/TR/prov-overview/). Paul Groth; Luc Moreau. W3C. 30 April 2013. W3C Note. URL: <https://www.w3.org/TR/prov-overview/>

</div>

</div>

[↑](#toc)

