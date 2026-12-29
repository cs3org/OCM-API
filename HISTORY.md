History and Previous Meet-ups
=============================

The Open Cloud Mesh initiative started in 2015 within the [GÉANT Association](https://geant.org). Here follows a brief history of the project, including pointers to all known technical presentations held over the years, with their recordings where available.


### Origins of the project at [GÉANT](https://geant.org)
* In December 2013, the GÉANT Association (formerly known as TERENA) and ownCloud Inc. made an agreement that served to facilitate the desire of various National Research and Education Networking organisations (NRENs) to introduce services based on ownCloud technology and/or to offer the technology to their constituencies. Such technology appeared to be the most promising in order to provide on-premise file-based sync&share.
* As part of this collaboration effort, in January 2015, ownCloud initiated an idea to interconnect the individual on-premise private cloud domains at the server side in order to provide [federated sharing functionalities](https://web.archive.org/web/20251108154406/https://oc.owncloud.com/opencloudmesh.html) between different administrative domains, with an initial implementation draft dating July 2015 [as subsequently reported](https://www.linkedin.com/posts/activity-7356779623252205569-9IR-?utm_source=share&utm_medium=member_desktop&rcm=ACoAAAAvgGsBZsTux1Tum8XIs52CT8ei7SPuHTo): a [blog post](https://owncloud.com/blogs/blog-it-is-time-to-federate-our-clouds) provides the details of this first prototype.
* The initiative was presented at the [17th TF-Storage Meeting, October 2015](https://wiki.geant.org/display/CISS/17th+TF-Storage+meeting) ([slides available from the web archive](https://web.archive.org/web/20200930061326/https:/www.terena.org/activities/tf-storage/ws19/slides/20151014-ocm.pdf)) and at the [Cloud Sync&Share Storage (CS3) Workshop 2016](https://cs3.ethz.ch/program.html) to an emerging community of vendors, NRENs and other institutions, led by [CERN](https://home.cern).
* Following that initial effort, implementations appeared in the market featuring a `1.0-proposal1` OCM API version, prior to official standardization. A [blog post](https://schiessle.eu/en/articles/2016/03/14/federated-sharing-whats-new-in-owncloud-9-0/) describes one such implementation.
* A follow-up presentation took place at [CS3 2017](https://indico.cern.ch/event/565381/contributions/2401967).
* At [CS3 2018](https://indico.cern.ch/event/663264/timetable/#20180131.detailed) multiple presentations were given to provide an overview of the work so far: implementations include ownCloud, Nextcloud, CERNBox, Pydio, PowerFolder, with SeaFile to join soon.
* Nextcloud presented its full implementation and protocol amendments proposal at [CS3 2019](https://indico.cern.ch/event/726040/contributions/3248796), suggesting to publish it as v1.0.0.
* A Campfire-style discussion about current developments and standardization plans was held at [CS3 2020](https://indico.cern.ch/event/854707/timetable/#20200128.detailed).
* Minutes of the early meetings and actions are available at the [GÉANT wiki](https://wiki.geant.org/display/OCM/Open+Cloud+Mesh).


### The EU-funded [CS3MESH4EOSC project](https://cs3mesh4eosc.eu)
* In August 2019, a consortium of NRENs and independent actors of the [CS3 community](https://www.cs3community.org), led by [CERN](https://home.cern), were awarded EU funding for the CS3MESH4EOSC project, which kick-started in January 2020.
* [Technical Workshop](https://indico.cern.ch/event/928998) held in June 2020: **the `1.0.0` version of the OCM API was officially [published](https://github.com/cs3org/OCM-API/blob/develop/CHANGELOG.md#100---2020-07-01---bjoern-schiessle-bjoernschiessleorg)**, including most of Nextcloud's proposal from 2019. On the occasion, the OCM-API repository was migrated to the [cs3org](https://github.com/cs3org) GitHub Organization. The standard was already implemented by ownCloud, Nextcloud and Seafile, and used in production to federate multiple instances.
* [Paper presented at CHEP 2021](https://www.epj-conferences.org/articles/epjconf/abs/2021/05/epjconf_chep2021_02041/epjconf_chep2021_02041.html) about the emerging ScienceMesh federation.
* [Automated tests](https://github.com/pondersource/dev-stock?tab=readme-ov-file#open-cloud-mesh-test-suite-) initiated and hosted by PonderSource.
* [OCM Workshop held at CS3 2021](https://indico.cern.ch/event/970232/sessions/372052/#20210127).
* OCM Interoperability Session held at the [CS3 2022](https://indico.cern.ch/event/1075584/timetable/#20220124.detailed).
* Several OCM-related talks are given at [CS3 2023](https://indico.cern.ch/event/1210538/timetable/#all.detailed).
* In May 2023, an extended **version 1.1 of the API was [published](https://github.com/cs3org/OCM-API/blob/develop/CHANGELOG.md#110---2023-05-15---giuseppe-lo-presti-lopresticernch)**, which included much of the development effort driven by the CS3MESH4EOSC project.
* In June 2023, members of the CS3MESH4EOSC project presented at the [EGI 2023 conference](https://whova.com/web/M8zkrnLo5DUwlnug54VINPkHTdssyl49PHa20jCW2Qg%3D/Agenda/), demonstrating the [ScienceMesh](https://sciencemesh.io) and its OCM-based federation capabilities with live demos.


### [NL-net](https://nlnet.nl) funded efforts
* In June 2023, a [grant was awarded](https://nlnet.nl/project/OpenCloudMesh) in order to continue the developments and specifically improve the specifications and the testing.
* In October 2023 a [W3C Community Group](https://www.w3.org/community/ocm) was launched.
* A Campfire and Panel session about OCM took place at [CS3 2024](https://indico.cern.ch/event/1332413/timetable/#20240312.detailed), held back at CERN on its 10th anniversary. Subsequently, the CS3 community initiated thematic SIGs, including an OCM SIG.
* The OCM Test Suite was revamped, and the specification underwent a major rewrite in order to improve clarity and adopt the IETF Internet-Draft format.
* [Technical Workshop](https://indico.cern.ch/event/1451374/) held in November 2024: **version 1.2 was [published](https://github.com/cs3org/OCM-API/blob/develop/CHANGELOG.md#120---2024-11-20---michiel-b-de-jong-michielpondersourcecom) and the Internet-Draft document was presented**.
* Presentation at [FOSDEM 25](https://ftp.fau.de/fosdem/2025/h1308/fosdem-2025-5094-open-cloud-mesh.av1.webm).
* In March 2025, the team was invited to present the Internet-Draft document at the IETF Meeting 122. The presentation was postponed to the next meeting, as it clashed with the CS3 2025 event.
* At [CS3 2025](https://indico.cern.ch/event/1467643/timetable/#20250319.detailed) the OCM CS3 SIG held a session to report on its activity.
* The Internet-Draft document was presented at [IETF 123](https://datatracker.ietf.org/meeting/123/agenda), as part of the [Dispatch session](https://datatracker.ietf.org/meeting/123/session/dispatch) ([recording](https://youtu.be/LJMnsFVR3rU?t=452)). **Version 1.2.1 was [published](https://github.com/cs3org/OCM-API/blob/develop/CHANGELOG.md#121---2025-07-17---giuseppe-lo-presti-lopresticernch)** in preparation for that event. Following a successful dispatch, a non-WG [IETF mailing list](https://mailman3.ietf.org/mailman3/lists/ocm.ietf.org) was provided to initiate the standardization process.


### The path towards IETF standardization
* The [wiki](https://github.com/cs3org/OCM-API/wiki) is launched to collect minutes of the ongoing meetings.
* The [W3C Community Group](https://www.w3.org/community/ocm), with 24 participants, was archived in August 2025 as work transitioned to the IETF mailing list.
* In preparation for the IETF WG, a [charter](https://github.com/ietf-artarea/charters/tree/main/ocm) was submitted to define its mandate.
* Presentation about the standardization efforts at [NORDUnet Community Workshop 2025](https://nordu.net/ncw2025/talks/#60203d81-3987-42e4-8232-6538410d3466).
* The [IESG](https://www.ietf.org/about/groups/iesg) amended and approved the WG charter, and [voted](https://datatracker.ietf.org/doc/charter-ietf-ocm/ballot) the formation of the Working Group, which [became official on October 23rd, 2025](https://datatracker.ietf.org/doc/charter-ietf-ocm). **Version 1.2.2 was [published](https://github.com/cs3org/OCM-API/blob/develop/CHANGELOG.md#122---2025-10-21---giuseppe-lo-presti-lopresticernch)** on the occasion, with all refinements accepted so far before the WG starts its mandate.
* To gather interest on the just-formed WG, a [HotRFC talk](https://datatracker.ietf.org/meeting/124/materials/slides-124-hotrfc-sessa-10-open-cloud-mesh-00) ([recording](https://www.youtube.com/watch?v=FAxyRU3uMc0&t=1832s)) was given at [IETF 124](https://datatracker.ietf.org/meeting/124/agenda).


### [Sovereign Tech Fund](https://www.sovereign.tech) commissioned efforts
* In October 2025, [funding was awarded](https://www.sovereign.tech/tech/open-cloud-mesh) to implement several missing pieces and introduce automated testing in each vendor's CI pipeline, as well as to support the IETF standardization efforts. This engagement was first made public at the [Open Source at CERN in 2025/2026 event](https://indico.cern.ch/event/1546072), featuring a number of funding agencies including Sovereign Tech, with a [lightning talk](https://indico.cern.ch/event/1546072/contributions/6754920) about CERNBox and OCM.
* Presentations and demonstrations about the OCM-based EOSC Federation of cloud storage systems at the [EOSC Symposium 2025](https://indico.cern.ch/event/1543880/timetable).
* First [IETF WG interim meeting](https://datatracker.ietf.org/meeting/interim-2025-ocm-01/session/ocm) held in November 2025: the draft is officially adopted by the WG.
* The 16th [SIG-CISS Meet-up on Federated Storage and Storage Infrastructure](https://events.geant.org/event/1939) (recording [part 1](https://drive.google.com/file/d/1KZGcD6Pb8C-ZAn2twm0XtyevzEu2Qp_V/view) and [part 2](https://drive.google.com/file/d/1THSRtgrznOaxWGL6tXLezQE67u2Xs77A/view)) featured a number of presentations about storage federations and OCM, including an OCM 10th anniversary presentation. 
* In March 2026, three simultaneous events featured the project:
  * A [HotRFC](https://datatracker.ietf.org/meeting/125/materials/slides-125-hotrfc-sessa-open-cloud-mesh-recent-developments-00) presentation ([recording](https://youtu.be/OtOo7Nogisw?t=2797)) followed by informal gatherings at [IETF 125](https://www.ietf.org/meeting/125) with the IETF experts.
  * Panel at the [CS3 2026](https://indico.cern.ch/event/1560960/timetable/#20260318.detailed) event, where the CS3 SIG reported on the activity and on the latest **version 1.3**, recently [published](https://github.com/cs3org/OCM-API/blob/develop/CHANGELOG.md#130---2026-01-20---micke-nordin-kanosunetse), as well as on the WG plans.
  * The [International Symposium on Grids & Clouds (ISGC) 2026](https://indico4.twgrid.org/event/64/timetable/#20260317) hosted a presentation about OCM and the IETF standardization effort.
* Second [IETF WG interim meeting](https://datatracker.ietf.org/meeting/interim-2026-ocm-01/session/ocm) held in April 2026 to address issues with some parts of the specification and prepare the ground for a WG meeting at [IETF 126](https://www.ietf.org/meeting/126).
* In preparation for the [WG meeting at IETF 126](https://datatracker.ietf.org/meeting/126/agenda#agenda-day-2026-07-21), **version 1.4** was [published](https://github.com/cs3org/OCM-API/blob/develop/CHANGELOG.md#140---2026-06-23---giuseppe-lo-presti-lopresticernch), which now includes two additional Internet-Drafts.
* In July 2026 the first in-person [WG meeting](https://datatracker.ietf.org/meeting/126/session/ocm) took place at IETF 126 ([recording](https://youtu.be/63W3Ugt1nMo)).
* In August 2026, **version 1.5** was [published](https://github.com/cs3org/OCM-API/blob/develop/CHANGELOG.md#150---2026-08-31---giuseppe-lo-presti-lopresticernch), marking the end of the funded Sovereign Tech project. Subsequently, the additional Internet-Drafts were also adopted by the IETF WG.
* The top-level domain [opencloudmesh.org](https://opencloudmesh.org) was resurrected to point to the CS3 community-hosted front page, refreshed on the occasion.
* Session about federated sharing at the [Nextcloud conference 2026](https://nextcloud.com/conference-2026/#saturday-19), featuring the work done to align most of Nextcloud server to the latest OCM standard.


### The [European Open Science Cloud](https://eosc.eu/eosc-about) era
* The EOSC initiative started as early as 2015, with the [EOSC Association](https://eosc.eu/eosc-association) founded in 2020. Earlier in 2026, the European Commission published the [technical specifications](https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/opportunities/tender-details/docs/467f5578-aaf1-4955-ad16-f8b17b02e060-CN/Tender%20Specifications_Part%202%20Technical%20Specifications_EC-CNECT-LUX-2026-OP-0090_V1.pdf) for an EOSC Node, which include the requirement to support OCM. With the launch of [multiple EU-funded projects](https://cordis.europa.eu/programme/id/HORIZON_HORIZON-INFRA-2025-01-EOSC-01) in September 2026, in the context of the EOSC Federation initial production phase, OCM is set to become the backbone of a pan-European infrastructure supporting multiple activities and projects.
* In October 2026, multiple events concerned OCM:
  * Third [IETF WG interim meeting](https://datatracker.ietf.org/meeting/interim-2026-ocm-02/session/ocm) to discuss the spec and the coming steps towards publication.
  * At the [EOSC Symposium 2026](https://eosc.eu/symposium-2026), EFSS systems belonging to several EOSC Nodes demonstrated OCM-based federation capabilities in production.
  * The [18th SIG-CISS meeting](https://wiki.geant.org/spaces/CISS/pages/1603469354/18th+SIG-CISS+Meeting+in+collaboration+with+SIG-NGN) featured updates on the EOSC Federation and on the OCM spec status.
* Fourth [IETF WG interim meeting](https://datatracker.ietf.org/meeting/interim-2026-ocm-03/session/ocm) in November 2026 to discuss the security review and plan for publication of the core spec. An extension of the Sovereign Tech funding was granted, to allow for quicker progress on the necessary work ahead of publication.
* In December 2026, **version 1.6** was [published](https://github.com/cs3org/OCM-API/blob/develop/CHANGELOG.md#160---2026-12-29---giuseppe-lo-presti-lopresticernch) as part of the effort funded by the extended project.

