<p align="center">
  <img src="logo/svg/OpenCloudMesh-text-vertical.svg" alt="Open Cloud Mesh Logo"/>
</p>
<br/>

# [Open Cloud Mesh](https://opencloudmesh.org) Protocol Specification

This repository contains the text of the [Open Cloud Mesh IETF Drafts](https://datatracker.ietf.org/doc/draft-ietf-ocm-open-cloud-mesh/), as well as the equivalent [OpenAPI](https://github.com/OAI/OpenAPI-Specification) (fka Swagger) specification for its API rendered as HTML (by [ReDoc](https://github.com/Redocly/redoc)).

The documents are available as follows:

* **Latest official version, 1.6.0**: [Main RFC Draft](https://github.com/cs3org/OCM-API/blob/v1.6.0/IETF-OCM.md) | [Integration Protocol RFC Draft](https://github.com/cs3org/OCM-API/blob/v1.6.0/IETF-OCM-IP.md) | [MLS RFC Draft](https://github.com/cs3org/OCM-API/blob/v1.6.0/IETF-OCM-MLS.md) | [API spec](https://cs3org.github.io/OCM-API/docs.html?branch=v1.6.0&repo=OCM-API&user=cs3org)
* Development branch: [Main RFC Draft](IETF-OCM.md) | [Integration Protocol RFC Draft](IETF-OCM-IP.md) | [MLS RFC Draft](IETF-OCM-MLS.md) | [API spec](https://cs3org.github.io/OCM-API/docs.html?branch=develop&repo=OCM-API&user=cs3org)

For a navigable, AI-generated overview of this repository, see
[DeepWiki](https://deepwiki.com/cs3org/OCM-API).

[SemVer](https://semver.org) versioning applies to OCM, and backwards compatibility is supported unless stated otherwise by an implementation.

## Extensions

The OCM Protocol Specification is designed to be extensible: multiple IANA Registries have been defined, in order to ease the process of adding new protocols and use-cases without requiring an amendment of the core spec.

Here follow the currently defined extensions:

* [Embedded payloads and RO-Crates](https://github.com/cs3org/OCM-API/tree/develop/extensions/Embedded.md)
* [OpenGeoMesh](https://github.com/cs3org/OCM-API/tree/develop/extensions/OpenGeoMesh.md)

## Testing

In this Org we maintain an [OCM-stub](https://github.com/cs3org/OCM-stub) reference implementation, and a [test suite](https://github.com/cs3org/ocm-test-suite?tab=readme-ov-file#open-cloud-mesh-test-suite-) to run UI-based tests between implementers and the stub.

## Contributing

The Open Cloud Mesh API specification is an open source, community-driven project. The project has been adopted by a dedicated [IETF Working Group](https://datatracker.ietf.org/wg/ocm/about), please join our [IETF Mailing List](https://mailman3.ietf.org/mailman3/lists/ocm.ietf.org/) if you are interested.

If you'd like to contribute, please follow the [Contributing Guidelines](CONTRIBUTING.md) and the [IETF Note Well](https://www.ietf.org/about/note-well/).

### Working Material

Current working material and proposals yet to be formalized and included in the specification lives under [`work/`](work/).

## History and Changelog

The history of the Open Cloud Mesh project is [available here](HISTORY.md), including links to external material.

Previously released versions ([changelog](CHANGELOG.md)):

* Version 1.5.0: [Main RFC Draft](https://github.com/cs3org/OCM-API/blob/v1.5.0/IETF-OCM.md) | [Integration Protocol RFC Draft](https://github.com/cs3org/OCM-API/blob/v1.5.0/IETF-OCM-IP.md) | [MLS RFC Draft](https://github.com/cs3org/OCM-API/blob/v1.5.0/IETF-OCM-MLS.md) | [API spec](https://cs3org.github.io/OCM-API/docs.html?branch=v1.5.0&repo=OCM-API&user=cs3org)
* Version 1.4.0: [Main RFC Draft](https://github.com/cs3org/OCM-API/blob/v1.4.0/IETF-OCM.md) | [Integration Protocol RFC Draft](https://github.com/cs3org/OCM-API/blob/v1.4.0/IETF-OCM-IP.md) | [MLS RFC Draft](https://github.com/cs3org/OCM-API/blob/v1.4.0/IETF-OCM-MLS.md) | [API spec](https://cs3org.github.io/OCM-API/docs.html?branch=v1.4.0&repo=OCM-API&user=cs3org)
* Version 1.3.0: [RFC Draft](https://github.com/cs3org/OCM-API/blob/v1.3.0/IETF-RFC.md) | [API spec](https://cs3org.github.io/OCM-API/docs.html?branch=v1.3.0&repo=OCM-API&user=cs3org)
* Version 1.2.0: [RFC Draft](https://github.com/cs3org/OCM-API/blob/v1.2.0/IETF-RFC.md) | [API spec](https://cs3org.github.io/OCM-API/docs.html?branch=v1.2.0&repo=OCM-API&user=cs3org)
* Version 1.1.0: [README](https://github.com/cs3org/OCM-API/blob/v1.1.0/README.md) | [API spec](https://cs3org.github.io/OCM-API/docs.html?branch=v1.1.0&repo=OCM-API&user=cs3org)
* Version 1.0.0: [API spec](https://cs3org.github.io/OCM-API/docs.html?branch=v1.0.0&repo=OCM-API&user=cs3org)
