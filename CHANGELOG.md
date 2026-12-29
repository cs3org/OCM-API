# Changelog

## [1.6.0] - 2026-12-29 - Giuseppe Lo Presti <lopresti@cern.ch>

* Promoted the Directory Service to a normative section following the
  Invite Flow, and made it distributed by adopting two models: a peer-
  announced, eventually consistent one, where trust is delegated
  to the OCM Server Administrators, and a cryptographically guaranteed
  one based on [OCM-MLS]. Correspondingly, introduced two additional
  notification types, `OCM_SERVER_ADDED` and `OCM_SERVER_LEFT`.
* Registered the `federation` resource type for a group of OCM
  Servers, and renamed to `community` the share type for federated
  groups of users, formerly `federation`, which is registered and
  specified by [OCM-MLS] together with the related share payloads.
* Split the `write` permission of the `webdav` and `webapp` protocols
  into the finer-grained `create`, `update`, and `delete` permissions,
  keeping `write` as their union for backwards compatibility.
* Improved and clarified the processing of Notifications.
* Defined the `OCM-Signature` authentication scheme as the challenge
  for 401 responses, and described 401 for Invite Acceptance,
  Notifications and Token Requests.
* Renamed the "Share Creation Notification" action to "Share Creation",
  to differentiate it from all other Notifications.
* Replaced the Code Flow with the OAuth 2.0 refresh token grant
  (Section 6 of [RFC6749]).
* Introduced MLS invites and a corresponding `MLS_INVITE` notification.
* Improved OpenAPI spec and examples across the whole protocol, added
  test and verification code, and fixed signatures.

## [1.5.1] - 2026-11-16 - Giuseppe Lo Presti <lopresti@cern.ch>

* Introduced the notion of a collection.
* Improved notifications for user vs contact removal.
* Extended share payloads with a `webapp` to support multiple
  web applications served from the same URI.
* Improved and revised phrasing across the Drafts.

## [1.5.0] - 2026-08-31 - Giuseppe Lo Presti <lopresti@cern.ch>

* Improved usage of HTTP Message Signature, discovery of JWKS keys,
  and related examples.
* Refactored the `/notifications` endpoint and the corresponding
  IANA Registry entries. The `/request-share` endpoint has been
  absorbed as a new notification, and all accepted notification
  types have been fully specified.
* Introduced an optional `encryption` object in the `/shares`
  payload, and defined related encryption schemes.
* Introduced a section about the threat model in all three
  Internet-Draft documents.

## [1.4.0] - 2026-06-23 - Giuseppe Lo Presti <lopresti@cern.ch>

* Introduced a `/request-share` endpoint to request a user of an
  OCM server to share a resource.
* Refactored the `webapp` protocol to align it to the new security
  standard, by means of POST requests and the Code Flow.
* Introduced new `<protocol>-receive` protocols in the Discovery
  endpoint, to signal the ability to receive an OCM share carrying
  that protocol.
* Introduced new Internet-Draft specifications to cover optional
  parts of the protocol related to webapp integrations and federated
  groups.
* Renamed some requirements and criteria to improve consistency.
* On a Share Creation Notification, made the `sharedSecret`
  a required parameter for all protocol payloads that specify it.
* Fixed all example URIs to use `example.org` across the spec.
* Improved the JWKS-related text and fixed obsoleted references.
* Removed the already deprecated `/ocm-provider` endpoint and the
  draft-cavage public key advertisement in the OCM Discovery endpoint
  as all known implementations have migrated to the recommended
  alternatives.

## [1.3.0] - 2026-01-20 - Micke Nordin <kano@sunet.se>

* First edition of the draft after IETF Working Group adoption.
* Introduced functions, roles, and object models to the specification.
* Added support for SSH as a share access method.
* Introduced `accessType` property in shares and removed the datatx
  "protocol" in favor of a cleaner access model.
* Improved resource access description with token exchange, and
  specified request payload format for the `/token` endpoint.
* Added RFC 9421 HTTP Message Signatures support via `http-sig`
  capability and RFC 7515 (JWS) compliant JWKS and prescribed use of
  JWS for the Directory Service.
* Updated and homogenized capabilities across the specification.
* Added JSContact extension to IANA Considerations.
* Changed example domain to use cloud.example.org per RFC 2606.

## [1.2.2] - 2025-10-21 - Giuseppe Lo Presti <lopresti@cern.ch>

* Further improvements and clarifications in the spec, prior to
  handing over to the IETF.
* Introduced concept of Invite string for the Invite flow.

## [1.2.1] - 2025-07-17 - Giuseppe Lo Presti <lopresti@cern.ch>

* Overall review of the spec in the ongoing quest to improve clarity
  and consistency, without altering the semantic of the API.
* Introduced concept of a Directory Service with a Where-Are-You-From
  page capability and an Invite Accept Dialog property to complement
  the Invite flow. Correspondingly, the Discovery endpoint has been
  extended and its description improved.

## [1.2.0] - 2024-11-20 - Michiel B. de Jong <michiel@pondersource.com>

* Rephrased and improved the whole protocol description text
  in order to conform to the IETF Internet Draft style.
* Updated the API specification to OpenAPI 3.0.
* Added a `/.well-known` endpoint for discovery, to replace
  the legacy `/ocm-provider` endpoint in a future release, and
  extended the properties and capabilities each implementation
  can expose.
* Introduced a concept of `requirements` in new shares, which indicate
  that a recipient of a share MUST fulfill some capabilities in order
  to access the share.
* Introduced several mechanisms to improve security:
  * Support for Multi-Factor Authentication.
  * Support for signing requests.
  * Support for OAuth-style exchanges, via a new `/token` endpoint.
  * Clarified access methods to remote shares, and deprecated
    less secure ones.
* Extended the `/notifications` endpoint.

## [1.1.0] - 2023-05-15 - Giuseppe Lo Presti <lopresti@cern.ch>

* Added a new `/invite-accepted` endpoint to support an invitation
  workflow in the context of the ScienceMesh.
* Officially added the `/ocm-provider` discovery endpoint, already
  in use by several implementations. Within this endpoint, clarified
  which are the minimal capabilities required to be "OCM compliant".
* Added support for multi-protocol shares, and fully specified
  the properties required for each supported protocol.
* Added a `federation` recipient share type.
* Deprecated `protocol.options` in `/shares`.

## [1.0.0] - 2020-07-01 - Bjoern Schiessle <bjoern@schiessle.org>

* First official release of the Open Cloud Mesh (OCM) protocol
  specification, to enable federated sharing and notifications.
  The supported endpoints are `/shares` and `/notifications`.

