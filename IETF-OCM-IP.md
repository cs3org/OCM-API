---
title: 'Open Cloud Mesh Integration Protocol'
docname: draft-ietf-ocm-integration-protocol-00
category: std

ipr: trust200902
area: Applications and Real-Time
keyword: Internet-Draft

stand_alone: yes
stream: IETF

author:
  - ins: M. Nordin
    name: Micke Nordin
    organization: SUNET
    email: kano@sunet.se
    uri: https://code.smolnet.org/micke

  - ins: G. Lo Presti
    name: Giuseppe Lo Presti
    organization: CERN
    email: giuseppe.lopresti@cern.ch
    uri: https://cern.ch/lopresti

  - ins: M. Baghbani
    name: Mahdi Baghbani
    organization: Ponder Source
    email: mahdi@pondersource.org
    uri: https://pondersource.com


--- abstract

The Open Cloud Mesh Integration Protocol (OCM-IP) defines how an Open
Cloud Mesh (OCM) Server can integrate supporting servers, such as
SSH/SFTP servers, web application platforms, or stand-alone WebDAV
servers, to perform protocol-specific work on its behalf.

OCM-IP makes it possible for existing OCM Servers to offload protocol
specific interactions to stand-alone servers, or even implement OCM as a
lightweight server that handles only the OCM parts of a deployment:
discovery, share creation, token issuance and signing.  Anything
protocol-specific, such as serving files over WebDAV, providing SSH
access, or running an interactive web application, can be handed off to
one or more Protocol Servers running elsewhere, possibly operated with
different software and on different infrastructure.

For Shares, OCM-IP defines three integration modes: a provisioned mode,
in which the OCM Server pushes Share information to the Protocol Server
over a signed back channel; a self-contained mode, in which the Share
information is embedded in the signed access token itself; and an
introspected mode, in which the Protocol Server validates presented
credentials through a token introspection endpoint.

OCM-IP also defines an independent flow for connecting external storage
to a user's account on an OCM Server.  After the user signs in, the OCM
Server can request storage for one or more protocols in a single call.
This document defines profiles for S3, SSH and WebDAV.

Both forms of integration are transparent to remote OCM Servers.

--- middle

# Introduction

Open Cloud Mesh [OCM] is a server federation protocol used to notify a
Receiving Party that they have been granted access to some Resource.
OCM deliberately handles interactions only up to the point where the
Receiving Party is informed of their access; actual Resource access is
subsequently managed by other protocols, such as WebDAV [RFC4918], SSH,
or application-specific web protocols.

In existing deployments, the Sending Server typically implements both
the OCM endpoints and all of the access protocols it offers.  This
couples the federation logic to the storage and application logic, and
makes it hard to:

* implement OCM as a small, auditable component in front of existing
infrastructure,
* reuse a protocol implementation (for example a WebDAV server, an SFTP
server, or a computational notebook platform) across multiple OCM
deployments and vendors,
* operate the access protocol on separate infrastructure from the OCM
Server, for example running a web application platform in a different
security domain than the file sync and share system.

This document defines the Open Cloud Mesh Integration Protocol (OCM-IP),
which decouples the two concerns.  An OCM Server delegates the serving
of one or more access protocols to one or more Protocol Servers.  The
OCM Server remains the single party that the rest of the federation
interacts with: it performs OCM API Discovery, receives and sends Share
Creations.  The Protocol Server serves the actual Resource access
protocol, authorizing requests by independently verifying the access
tokens issued by the OCM Server.

Two properties of [OCM] make this delegation possible without
provisioning the Share's `sharedSecret` to the Protocol Server:

1. The OCM Server publishes its public keys as a JWK Set [RFC7517] at
the URL advertised in the `jwksUri` field of its OCM API Discovery
response, and signs its server-to-server requests using HTTP Message
Signatures [RFC9421].
2. The Code Flow lets the Receiving Server exchange the `sharedSecret`
for an access token whose format [OCM] leaves entirely at the issuer's
discretion.

OCM-IP uses that freedom: it requires the OCM Server to issue these
access tokens as JWTs conforming to the JWT Profile for OAuth 2.0 Access
Tokens [RFC9068], signed with the OCM Server's published key.  Any
party, including a third-party service, can then verify such a token
without contacting the OCM Server on a per-request basis.

OCM-IP defines three integration modes that share a common authorization
core:

* Provisioned integration: a small back-channel API through which the
OCM Server provisions and revokes Share records on the Protocol Server,
ahead of any Resource access.
* Self-contained integration: the OCM Server embeds the Share
information in the access token itself, as an additional JWT claim.  The
Protocol Server keeps no per-share state and exposes no inbound API;
everything it needs arrives inside the signed token.
* Introspected integration: the Protocol Server validates each presented
credential through a token introspection endpoint [RFC7662] at the OCM
Server.  This is the compatibility mode: it is the only one that can
serve Receiving Servers that directly presents the legacy `sharedSecret`
instead of performing the token exchange.

In all modes, normative rules define how the Protocol Server authorizes
front-channel Resource access using the OCM credentials.

An OCM Server can also act as a client of an external storage service.
For example, a user can connect an S3 bucket to their account and later
share a folder from that bucket over WebDAV.  Storage Integration
provisions the local mount.  The choice of storage protocol is
independent of the access protocols offered in any subsequent Share.

This document is intended to be useful to anyone who wants to write a
reusable server component for use with OCM, such that one implementation
of, say, a notebook platform integration can be used unchanged behind
OCM Servers from different vendors.

# Terms

The key words "MUST", "MUST NOT", "REQUIRED", "SHALL", "SHALL NOT",
"SHOULD", "SHOULD NOT", "RECOMMENDED", "NOT RECOMMENDED", "MAY", and
"OPTIONAL" in this document are to be interpreted as described in BCP 14
[RFC2119] [RFC8174] when, and only when, they appear in all capitals, as
shown here.

This document reuses the following terms as defined in [OCM]:
_Resource_, _Share_, _Share Creation_, _Sending Server_, _Receiving
Server_, _Sending Party_, _Receiving Party_, _OCM Address_, _OCM
Server_, _OCM Server Address_, _OCM Server Administrator_, and
_Code Flow_.

In addition, we define:

* __Protocol Server__ - A server that serves one or more access
protocols (e.g., WebDAV, SSH, a web application) for Resources shared
through an OCM Server, on that OCM Server's behalf.
* __Integration API__ - The back-channel HTTP API exposed by a Protocol
Server, through which a paired OCM Server provisions and revokes Share
records.
* __Pairing__ - The out-of-band configuration step by which an OCM
Server and a Protocol Server are introduced to each other, establishing
mutual trust (see Pairing section).
* __Share Provisioning Request__ - A signed back-channel request from
the OCM Server to the Protocol Server, transferring the information the
Protocol Server needs in order to serve a Share.
* __Share Revocation Request__ - A signed back-channel request from the
OCM Server to the Protocol Server, instructing it to stop serving a
Share and release any associated resources.
* __Share Record__ - The Protocol Server's stored representation of a
provisioned Share, keyed by the pair (sender domain, providerId).
* __Provisioned Integration__ - The integration mode in which the OCM
Server transfers Share information to the Protocol Server over the back
channel, before any Resource access takes place.
* __Self-Contained Integration__ - The integration mode in which the
Share information travels inside the access token, in the `ocm_ip`
claim, and no back channel is used.
* __Introspected Integration__ - The integration mode in which the
Protocol Server validates a presented credential by querying a token
introspection endpoint [RFC7662] hosted by the OCM Server (or its
delegated Token Server).  Defined for backwards compatibility with
Receiving Servers that do not support the Code Flow.
* __ocm_ip Claim__ - A JWT claim, defined by this document, whose value
is an object carrying the Share information a Protocol Server needs in
order to serve a Share in Self-Contained Integration.
* __Front Channel__ - The path through which Resource access requests
reach the Protocol Server, originating from the Receiving Server or from
the Receiving Party's user agent, carrying a credential issued by the
OCM Server: an access token or, in Introspected Integration, possibly
the legacy `sharedSecret`.
* __Back Channel__ - The direct, signed, server-to-server path between
the OCM Server and the Protocol Server, carrying the Integration API
requests.

# Architecture

## Integration Modes

An OCM Server that delegates protocol work takes on the Sending Server
role of [OCM] towards the federation.  Towards its Protocol Servers it
uses one of three integration modes, chosen per pairing and per Share:

* In __Provisioned Integration__, the OCM Server acts as a client of the
Protocol Server's Integration API: it pushes a Share Record over the
signed back channel before the Share is created, and revokes it when the
Share ends.  This mode supports the full Share lifecycle, including
prompt revocation and the release of per-share resources, and is the
only mode that supports SSH.
* In __Self-Contained Integration__, there is no back channel at all:
the OCM Server embeds the Share information in the access token, in the
`ocm_ip` claim.  The Protocol Server is stateless with respect to
Shares, which makes this mode attractive for simple gateways (for
example a token-verifying WebDAV front end to an existing storage
system), at the cost of revocation latency bounded only by token
lifetime (see Lifecycle).
* In __Introspected Integration__, the Protocol Server validates each
presented credential by querying a token introspection endpoint
[RFC7662] at the OCM Server (or its delegated Token Server).  This is a
compatibility mode: it is the only mode that can serve Receiving Servers
that do not support the `exchange-token` capability and therefore
present the legacy `sharedSecret` directly on the front channel.  It
reintroduces a per-request dependency on the OCM Server, which the other
two modes avoid.

A Protocol Server MAY support any combination of the modes.  Protocols
that allocate per-share resources or sessions (for example a notebook
platform that starts a computational session per Share) SHOULD use
Provisioned Integration, since Self-Contained Integration provides no
signal to release such resources.  Introspected Integration SHOULD be
used only where it is needed, namely for Shares towards Receiving
Servers that cannot perform the token exchange; where the Code Flow is
available, the other two modes avoid the per-request coupling.

## Provisioned Integration Flow

~~~
 Sending    OCM Server      Protocol     Receiving    Receiving
  Party   (Sending Server)    Server        Server       Party
    |            |              |             |            |
    | 1. Sending |              |             |            |
    |    Gesture |              |             |            |
    |----------->|              |             |            |
    |            | 2. Share     |             |            |
    |            | Provisioning |             |            |
    |            | Request      |             |            |
    |            |------------->|             |            |
    |            | 3. 201       |             |            |
    |            |<-------------|             |            |
    |            | 4. Share Creation          |            |
    |            |    Notification            |            |
    |            |--------------------------->|            |
    |            |              |             | 5. notify  |
    |            |              |             |----------->|
    |            | 6. Token Request           |            |
    |            |    (Code Flow)             |            |
    |            |<---------------------------|            |
    |            | 7. access_token (JWT)      |            |
    |            |--------------------------->|            |
    |            |              | 8. Resource access       |
    |            |              |    with access_token     |
    |            |              |<------------+------------|
    |            |              | 9. verify token against  |
    |            |              |    OCM Server's JWKS,    |
    |            |              |    look up Share Record, |
    |            |              |    serve the protocol    |
~~~

The numbered steps are:

1. The Sending Party makes a Sending Gesture to the OCM Server, as
   described in [OCM].
2. The OCM Server sends a Share Provisioning Request over the back
   channel to the Protocol Server responsible for (one or more of) the
protocols offered in the Share.
3. The Protocol Server verifies the request signature, stores the Share
   Record and acknowledges.
4. The OCM Server sends the Share Creation to the Receiving
   Server, exactly as specified in [OCM].  The protocol endpoints
advertised in the notification point (directly or via a reverse proxy)
at the Protocol Server.
5. The Receiving Server notifies the Receiving Party as usual.
6. The Receiving Server exchanges the `sharedSecret` for an access token
   at the OCM Server's `tokenEndPoint`, using the Code Flow of [OCM].
7. The OCM Server issues a signed JWT access token whose `client_id`
   claim equals the `providerId` of the Share provisioned in step 2.
8. The Receiving Server (or the Receiving Party's user agent, depending
   on the access protocol) presents the access token to the Protocol
Server.
9. The Protocol Server verifies the token against the OCM Server's
   published keys, looks up the Share Record by (issuer server address,
`client_id`), cross-checks the identities bound into the token, and
serves the protocol-specific Resource access.

## Self-Contained Integration Flow

~~~
 Sending    OCM Server      Protocol     Receiving    Receiving
  Party   (Sending Server)    Server        Server       Party
    |            |              |             |            |
    | 1. Sending |              |             |            |
    |    Gesture |              |             |            |
    |----------->|              |             |            |
    |            | 2. Share Creation          |            |
    |            |    Notification            |            |
    |            |--------------------------->|            |
    |            |              |             | 3. notify  |
    |            |              |             |----------->|
    |            | 4. Token Request           |            |
    |            |    (Code Flow)             |            |
    |            |<---------------------------|            |
    |            | 5. access_token (JWT       |            |
    |            |    with ocm_ip claim)      |            |
    |            |--------------------------->|            |
    |            |              | 6. Resource access       |
    |            |              |    with access_token     |
    |            |              |<------------+------------|
    |            |              | 7. verify token against  |
    |            |              |    OCM Server's JWKS,    |
    |            |              |    check issuer pairing, |
    |            |              |    serve per the ocm_ip  |
    |            |              |    claim                 |
~~~

The flow is the OCM flow unchanged, except that the token issued in step
5 carries the `ocm_ip` claim, and that the protocol endpoints advertised
in step 2 point at the Protocol Server.  The Protocol Server is not
contacted before Resource access, holds no Share Records, and learns of
each Share only when the first request for it arrives.

## Introspected Integration Flow

~~~
 Sending    OCM Server      Protocol     Receiving    Receiving
  Party   (Sending Server)    Server        Server       Party
    |            |              |             |            |
    | 1. Sending |              |             |            |
    |    Gesture |              |             |            |
    |----------->|              |             |            |
    |            | 2. Share Creation          |            |
    |            |    Notification            |            |
    |            |    (legacy sharedSecret)   |            |
    |            |--------------------------->|            |
    |            |              |             | 3. notify  |
    |            |              |             |----------->|
    |            |              | 4. Resource access       |
    |            |              |    with sharedSecret     |
    |            |              |<------------+------------|
    |            | 5. Token Introspection     |            |
    |            |    Request (signed)        |            |
    |            |<-------------|             |            |
    |            | 6. active + Share          |            |
    |            |    information             |            |
    |            |------------->|             |            |
    |            |              | 7. serve per the         |
    |            |              |    introspection         |
    |            |              |    response              |
~~~

The Share Creation in step 2 is a legacy [OCM] share: it carries the
`sharedSecret` and does not include `must-exchange-token`, because the
Receiving Server cannot honor it.  The Protocol Server validates the
presented credential by introspecting it at the OCM Server (steps 5 and
6) and authorizes the request from the introspection response.

Introspected Integration composes with Provisioned Integration for the
same Share: in that case the introspection response identifies the
provisioned Share Record via `client_id`, and introspection replaces
only the credential validation, not the lifecycle handling.

## Relationship to Open Cloud Mesh

When delegating access to Shares, OCM-IP is layered behind the Sending
Server role of [OCM]:

* The OCM Server remains the Discoverable Server.  Protocol Servers MUST
NOT be required to expose `/.well-known/ocm`.
* The OCM Server remains the recipient of Invite Acceptance Requests,
Share Acceptance Notifications and all other OCM endpoints.
* The OCM Server remains the OAuth Authorization Server towards the
federation: access tokens are issued under its identity and verified
against the keys it publishes.  The hosting of the `tokenEndPoint`
itself MAY however be delegated as well; see the note below.
* The Protocol Server takes on (part of) the OAuth Resource Server
function: it is the party that ultimately accepts access tokens in
exchange for Resource access.

Shares whose protocols are served by a Protocol Server MUST use the Code
Flow of [OCM] unless the Share uses Introspected Integration: the OCM
Server MUST include `must-exchange-token` in the requirements of every
protocol entry that a Protocol Server serves in Provisioned or
Self-Contained Integration.  A Protocol Server cannot validate a legacy
`sharedSecret` on its own.  Introspected Integration allows the Protocol
Server to receive that credential on the front channel and validate it
through a per-request callback to the OCM Server.  After successful
introspection, the Protocol Server may also use the credential as
described in Security Considerations.

### Note: Delegating the Token Endpoint

This note is non-normative.

The `tokenEndPoint` is advertised as an absolute URL in the OCM Server's
discovery document, and nothing in [OCM] requires it to be served from
the OCM Server's own host.  Token issuance can therefore, in principle,
be delegated to a separate Token Server, in the same spirit as the rest
of this document:

* The Token Server holds its own signing keypair, and the OCM Server
publishes the public key in its own JWK Set, advertised via the
`jwksUri` field of its Discovery response, under an opaque `kid`.
The `iss` and `kid` rules of this document
(see Token Issuance by the OCM Server) are then satisfied without any
private key leaving the Token Server, and token
verification by Receiving Servers and Protocol Servers is unchanged.
* The Token Server learns about Shares through a special case of the
back channel: a share preparation request, by which the OCM Server sends
the information needed for issuance (the parties, the `providerId` or
the `ocm_ip` contents, the expiration) and receives in response a
`sharedSecret` minted by the Token Server.  The OCM Server forwards that
secret to the Receiving Server in the Share Creation, without needing to
retain it.  The code presented in the Code Flow is thereby validated by
the very server that minted it, and the secret is never stored outside
the Token Server.

In such a deployment the OCM Server is reduced to pure federation logic:
discovery, Share bookkeeping, notifications and invites, with both token
issuance and Resource access served elsewhere.  The share preparation
request is identical to a request sent over the normal back channel, the
only difference being that the response from the Token Server includes
the `sharedSecret`.

## The Transparency Requirement

A remote OCM Server MUST NOT be required to implement, or even be aware
of, OCM-IP.  An OCM Server MAY use other local integration mechanisms
without affecting compliance with [OCM].

Concretely, everything observable by the Receiving Server and the
Receiving Party MUST be indistinguishable from a deployment in which the
Sending Server serves the access protocols itself:

* The protocol endpoints advertised in OCM API Discovery and in Share
  Creations are ordinary URIs (or `host:port` addresses for
SSH); whether they are served by the OCM Server, by a reverse proxy in
front of a Protocol Server, or by a Protocol Server on a different
hostname is invisible at the OCM layer.
* Access tokens are obtained from the OCM Server's `tokenEndPoint` and
presented to the advertised protocol endpoint, exactly as specified in
[OCM].
* Errors returned by the Protocol Server on the front channel use the
semantics of the access protocol concerned.

A consequence of this requirement is that no OCM capability or criterium
is defined for OCM-IP: there is nothing for a remote peer to discover.

## Topologies

The mapping between OCM Servers and Protocol Servers is many-to-many:

* An OCM Server MAY pair with multiple Protocol Servers, for example one
serving WebDAV and another serving a web application platform, and MAY
provision the same Share to more than one of them when the Share offers
multiple protocols.
* A Protocol Server MAY be paired with multiple OCM Servers.  Share
Records are keyed by the pair (sender domain, providerId), so records
provisioned by different OCM Servers cannot collide and access tokens
issued by one OCM Server cannot address records provisioned by another.
In Self-Contained Integration the same isolation holds trivially: a
token is honored only if its issuer is paired, and grants only what its
own claims describe.

# Pairing

Before a Protocol Server serves any Share, the OCM Server and the
Protocol Server MUST be paired.  Pairing is performed out of band,
typically by the operators of the two systems, and consists of at least:

* On the OCM Server: which protocols and resource types the Protocol
Server is responsible for, which integration mode(s) to use, and, for
Provisioned Integration, the base URL of the Integration API of the
Protocol Server (referred to as `{integrationAPI}` below).  For
Introspected Integration, additionally the Protocol Server's JWKS URL
(referred to as `{protocolServerJwksUri}` below) and domain, used to
verify its introspection requests.
* On the Protocol Server: the domain(s) of the paired OCM Server(s) and
the integration mode(s) permitted for each.  The Protocol Server MUST
maintain an allowlist of paired OCM Server domains, MUST reject
Integration API requests whose sender is not on that allowlist, and MUST
NOT honor the `ocm_ip` claim of tokens whose issuer is not paired for
Self-Contained Integration.  For Introspected Integration, additionally
the URL of the introspection endpoint (referred to as
`{introspectionEndPoint}` below).

No shared secret is exchanged during pairing.  All trust on the back
channel derives from HTTP Message Signatures [RFC9421] made with the OCM
Server's signatory key, verified against the keys the OCM Server
publishes at the URL advertised in the `jwksUri` field of its OCM API
Discovery response [RFC7517], as specified in [OCM].  All trust on the
front channel derives from the JWT signatures on the access tokens,
verified against the same published keys.  Trust in introspection
requests derives, symmetrically, from HTTP Message Signatures made with
the Protocol Server's key, published at the JWKS URL exchanged during
pairing (see above).

The Protocol Server consequently does not need a signing keypair of its
own to implement this protocol, unless it uses Introspected Integration,
which requires it to sign its introspection requests (see Token
Introspection).

# Integration API

The Integration API is the back channel of Provisioned Integration.  A
Protocol Server that supports only Self-Contained Integration does not
expose it, and an OCM Server never calls it for self-contained Shares.

## General Requirements

All Integration API requests:

* MUST be made over TLS (implementations MAY fall back to plain HTTP in
testing setups only),
* MUST use the HTTP POST method with `application/json` as the
`Content-Type` request header,
* MUST use HTTP Message Signatures [RFC9421] with `tag="ocm"`, following
the signing requirements of [OCM].  The signing key MUST be advertised
in the OCM Server's JWK Set, located through the `jwksUri` in its
Discovery response.

On receipt of an Integration API request, the Protocol Server:

1. MUST parse the `sender` field from the request body and derive the
sender domain from the part after the last `@` sign.
2. MUST verify that the sender domain is on its allowlist of paired OCM
Servers, and reject the request with HTTP status 401 otherwise.
3. MUST locate the unique signature with `tag="ocm"` and verify it
against the sender's JWK Set, discovered through its `jwksUri`, using
the key whose `kid` equals `keyid`.  The rules of [OCM] apply, including
covered components, content-digest matching and `created` freshness.
Server identity MUST NOT be inferred from a label or key identifier.
Reject the request with HTTP status 401 on any verification failure.

Note that, unlike the Share Creation of [OCM], where the verification
key is discovered from the `sender` field of an arbitrary remote server,
the allowlist check in step 2 happens before any key fetching: a
Protocol Server never fetches keys from, or processes payloads of,
servers it is not paired with.

If the Protocol Server is deployed behind a TLS-terminating reverse
proxy, it MUST reconstruct the `@target-uri` that the OCM Server signed
(i.e., the public URL) when verifying signatures, for example from
forwarding headers set by the proxy.

## Share Provisioning Request

To provision a Share, the OCM Server MUST send a Share Provisioning
Request:

* to `{integrationAPI}/shares`,
* before sending the corresponding Share Creation to the
Receiving Server (see Lifecycle below),
* with a request body containing a JSON document as described below.

### Fields

The request body contains the fields listed below from the Share
Creation object of [OCM] that the OCM Server intends to
send to the Receiving Server.  Every `sharedSecret` field, in every
protocol entry, MUST be removed.  The Integration API never transfers a
`sharedSecret` to the Protocol Server.  Introspected Integration is
different: a `sharedSecret` may reach the Protocol Server as a
front-channel credential, independently of provisioning.

The fields used by the Protocol Server are thus:

* REQUIRED `sender` (string) - OCM Address of the user that creates the
Share.  The server part identifies the paired OCM Server and selects the
verification keys, as described above.
* REQUIRED `owner` (string) - OCM Address of the user that owns the
Resource.  Used for identity binding on the front channel.
* REQUIRED `shareWith` (string) - OCM Address of the Receiving Party.
Used for identity binding on the front channel.
* REQUIRED `providerId` (string) - as in [OCM]; opaque identifier of the
Share at the OCM Server, unique per Share.  It keys the Share Record and
links the back channel to the front channel (see below).
* REQUIRED `shareType` (string) - as in [OCM].
* REQUIRED `resourceType` (string) - as in [OCM].
* REQUIRED `protocol` (object) - as in [OCM], transformed as described
above.  The protocol entries carry the protocol-specific information the
Protocol Server needs to serve the Share (for example the `webdav`
entry's `uri` and `permissions`, or the `webapp` entry's `permissions`
and `targets`).
* OPTIONAL `name`, `description`, `ownerDisplayName`,
`senderDisplayName`, `expiration` - as in [OCM]; informational, except
`expiration`, which the Protocol Server SHOULD honor (see Lifecycle).

Additional fields from the Share Creation MAY be present and MUST be
ignored if not understood.

### The providerId

The `providerId` is the link between the back channel and the front
channel, and the following rules apply:

* [OCM] guarantees that the `providerId` is unique per Share, so the
pair (sender domain, providerId) identifies exactly one Share Record.
* The OCM Server MUST set the `client_id` claim of every access token it
issues for this Share (via its `tokenEndPoint`) to exactly the
`providerId`.  This constrains a value that the token profile of this
document (see Token Issuance by the OCM Server) otherwise leaves at the
OCM Server's discretion.
* The `providerId` is an identifier, not a credential: the Receiving
Server learns it from the Share Creation anyway.  Possession of a
`providerId` MUST NOT grant any access by itself; all front channel
authorization derives from the verified access token.  Consequently, the
`providerId` does not need to be unguessable, and it MAY appear in URLs
and logs.

### Response

On success the Protocol Server MUST respond with HTTP status 201 and a
JSON object with the following fields:

* OPTIONAL `status` (string) - e.g. `"stored"`.
* OPTIONAL `protocol` (object) - protocol details allocated by the
Protocol Server for this Share, in the same format as the `protocol`
object of [OCM].

When the response contains a `protocol` object, the OCM Server SHOULD
use its field values (for example, a per-share `uri` allocated by the
Protocol Server) when constructing the corresponding protocol entries of
the outbound Share Creation, in place of statically configured values
from the pairing.  This allows a Protocol Server to allocate endpoints
dynamically, per Share.

Two restrictions apply to the response `protocol` object:

* It MUST NOT contain `sharedSecret` fields, and an OCM Server MUST
ignore any `sharedSecret` found in a Share Provisioning Response.
(Delegated token issuance is the exception: the share preparation
request is this same request sent to a Token Server, whose response
legitimately carries the `sharedSecret` it minted; see the note on
delegating the token endpoint.)
* The OCM Server MUST NOT take permissions from the response: the
Share's permissions are decided by the Sending Party and the OCM Server,
never by the Protocol Server.

Fields in the response `protocol` object that the OCM Server does not
understand MUST be ignored.

A Share Provisioning Request for a (sender domain, providerId) pair that
already has a Share Record MUST replace the existing record and respond
with HTTP status 201.  This makes provisioning idempotent and gives the
OCM Server a way to update a Share (for example after a permissions
change) by re-provisioning it.

Error responses:

* 400 - the request body is not valid JSON, or a required field is
missing or malformed.
* 401 - the signature is missing, malformed, stale or invalid, or the
sender domain is not on the allowlist of paired OCM Servers.
* 503 - the Protocol Server is temporarily unable to provision the
Share.

## Share Revocation Request

When a Share is deleted, expires, or access is otherwise withdrawn, the
OCM Server SHOULD send a Share Revocation Request:

* to `{integrationAPI}/revoke`,
* with a request body containing a JSON document with the following
fields:

* REQUIRED `sender` (string) - an OCM Address whose server part
identifies the paired OCM Server, subject to the same allowlist and
signature checks as all Integration API requests.
* REQUIRED `providerId` (string) - the `providerId` of the Share to
revoke.

On receipt of a valid Share Revocation Request, the Protocol Server MUST
stop serving the identified Share, MUST delete the Share Record, and
SHOULD release any resources associated with it (for example, stopping a
computational session that was started for the Share, or invalidating
local sessions derived from its access tokens).

### Response

Revocation MUST be idempotent: if no Share Record exists for the given
(sender domain, providerId), the Protocol Server MUST respond with HTTP
status 200, so that the OCM Server can treat revocation as
fire-and-forget.  This document defines one OPTIONAL response field:

* OPTIONAL `status` (string) - e.g. `"revoked"` when a record was found
and revoked, `"gone"` when there was nothing to revoke.

Error responses are as for Share Provisioning.

## Liveness

A Protocol Server SHOULD respond to a GET request to `{integrationAPI}`
(or `{integrationAPI}/`) with HTTP status 200 and a JSON object, so that
operators and OCM Servers can verify reachability of the Integration
API.  The contents of the object are not specified.

# Token Introspection

Token introspection is the credential validation path of Introspected
Integration.  The introspection endpoint is hosted by the OCM Server or,
when token issuance is delegated, by its Token Server; its URL,
`{introspectionEndPoint}`, is exchanged during pairing.  It is not
advertised in the OCM discovery document: like the Integration API, it
is invisible to the federation.

Note that a legacy credential is opaque and carries no issuer
information, so the Protocol Server has no way to determine which paired
OCM Server to introspect against; Introspected Integration therefore
cannot work in multi-tenant deployments, where one Protocol Server
serves more than one OCM Server through the same protocol endpoint.

## Request

To validate a presented credential, the Protocol Server sends an HTTP
POST request to `{introspectionEndPoint}` as specified by [RFC7662]: the
request body is `application/x-www-form-urlencoded` with a `token`
parameter carrying the credential exactly as presented on the front
channel.  The credential MAY be a legacy `sharedSecret` or a JWT access
token; the endpoint MUST accept any credential that is valid for a Share
at this OCM Server.

The request MUST be made over TLS and MUST be signed with an HTTP
Message Signature [RFC9421] carrying `tag="ocm"`, with the same
covered components and `created` rules as Integration API requests.  The
`keyid` MUST identify a key in the Protocol Server's own JWKS,
published at the JWKS URL exchanged during pairing
(`{protocolServerJwksUri}`) [RFC7517].
The introspection endpoint MUST select verification keys from trusted
pairing records and verify the signature against a paired Protocol
Server's JWK Set, unambiguously establishing the caller before
evaluating the credential.  It MUST use that authenticated identity to
select `client_id` or `ocm_ip` as specified below.  The opaque `keyid`
selects a key in that set; it does not name a server or a JWKS URL.
Unauthenticated, unpaired or ambiguously identified requests MUST be
rejected without revealing whether the presented credential is valid.
This authentication requirement is what keeps the endpoint from acting
as a credential-validity oracle (Section 4 of [RFC7662]).

## Response

The response is an [RFC7662] introspection response.  For an unknown,
expired or revoked credential the endpoint MUST respond with `{"active":
false}` and no other members.  For a valid credential the response
object MUST contain:

* `active` (boolean) - `true`.
* `iss`, `sub`, `aud` (strings) - with the claim semantics this document
defines for access tokens (see Token Issuance by the OCM Server).
* `exp` (integer) - for a JWT, the token's own `exp`; for a legacy
`sharedSecret`, the time until which the Protocol Server may rely on
this response.  The endpoint MUST set a short horizon (on the order of
minutes), since `exp` also bounds revocation latency.
* `client_id` (string) - the Share's `providerId`, when the Share is
provisioned to the calling Protocol Server.
* `ocm_ip` (object) - the Share information as defined for the `ocm_ip`
claim, when the Share is not provisioned to the calling Protocol Server.

The Protocol Server uses exactly one of these: a `client_id` naming a
Share Record, or the `ocm_ip` member, as described in Token
Verification.

The Protocol Server MAY cache a positive response until its `exp` and
MUST NOT rely on it beyond that.  Negative responses SHOULD NOT be
cached for more than a brief interval.

# Front Channel: Resource Access

## Token Issuance by the OCM Server

Token issuance follows the Code Flow of [OCM]: the Receiving Server
exchanges the `sharedSecret` from the Share Creation for an access token
at the OCM Server's `tokenEndPoint`.  [OCM] treats the issued
`access_token` as an opaque bearer credential and leaves its format at
the issuer's discretion.  This document profiles that format.

For every Share in Provisioned or Self-Contained Integration, the
`access_token` MUST be a JWT conforming to the JWT Profile for OAuth 2.0
Access Tokens [RFC9068].  The JOSE header MUST include `typ` with the
value set to `at+jwt` and MUST include a `kid` parameter identifying
the OCM Server's signatory key, advertised in the JWK Set located via
the `jwksUri` field of its Discovery response, and
MUST NOT use `none` as the `alg`.  The JWT MUST be signed with the
private key corresponding to that signatory key, allowing anyone with
access to the corresponding public key, including a Protocol Server, to
verify the token independently.  The `expires_in` value of the token
response MUST agree with the `exp` claim.  Receiving Servers are
unaffected: they continue to treat the token as opaque, per [OCM].

The JWT Claims Set MUST include the claims required by [RFC9068], with
the following OCM-specific semantics, on which the Protocol Server
relies:

* `iss` - an HTTPS issuer URL identifying the Sending Server.  Its
authority is the Sending Server's OCM Server Address, independently
of the signing key identifier.
* `sub` - the Share owner on the Sending Server.
* `aud` - the OCM principal authorized by the token, i.e. the
`shareWith` value of the Share.  Per Section 4.1.3 of [RFC7519] the
interpretation of audience values is application-specific, and this
document defines that interpretation.
* `client_id` - as defined in Section 4.3 of [RFC8693], which forwards
to Section 2.2 of [RFC6749].  Verifiers MUST NOT assume a particular
size or format beyond what this document specifies per integration
mode.
* `iat`, `exp`, `jti` - as in [RFC9068].

Further requirements apply per integration mode.

For a Share in Provisioned Integration:

* The `client_id` claim MUST equal the `providerId` of the Share.
* The token MUST NOT carry the `ocm_ip` claim.  Mixing the modes for a
single Share would allow a self-contained token to outlive the
revocation of the Share Record (see Security Considerations).

For a Share in Self-Contained Integration:

* The token MUST carry the `ocm_ip` claim described in the next section.
* The `exp` claim MUST NOT be later than the Share's `expiration`, when
the Share has one.
* The token SHOULD be short-lived: the RECOMMENDED lifetime is on the
order of minutes or for special use-cases, hours, relying on the
Receiving Server to re-exchange the `sharedSecret` for a fresh token per
[OCM].  Because no revocation signal exists in this mode, the remaining
lifetime of the longest-lived valid token is exactly how long access
survives the end of the Share.
* Once the Share ends, the OCM Server MUST NOT issue further tokens for
it.  This holds in all modes, but in Self-Contained Integration it is
the only revocation mechanism.

For a Share in Introspected Integration, no additional issuance
requirements apply.  Typically no token is issued at all, since this
mode serves Receiving Servers that present the legacy `sharedSecret`
directly.  Should such a Share nevertheless be exchanged for tokens, the
Protocol Server can validate those tokens through the same introspection
endpoint.

## The ocm_ip Claim

The value of the `ocm_ip` claim is a JSON object carrying the Share
information that the Share Provisioning Request carries in Provisioned
Integration.  The Share's parties are deliberately not part of the
claim: the owner and the Receiving Party are already bound by the `sub`,
`iss` and `aud` claims of the enclosing token.

Fields:

* REQUIRED `protocol` (object) - as the `protocol` object of [OCM],
restricted to the protocol entries this token grants access to.  It MUST
NOT contain `sharedSecret` fields.
* REQUIRED `providerId` (string) - as in [OCM]; opaque identifier of the
Share at the OCM Server, useful for logging and correlation.
* REQUIRED `resourceType` (string) - as in [OCM].
* OPTIONAL `name` (string) - as in [OCM].
* OPTIONAL `shareType` (string) - as in [OCM].
* OPTIONAL `expiration` (integer) - as in [OCM].

Fields in the `ocm_ip` claim that the Protocol Server does not
understand MUST be ignored.

## Token Verification by the Protocol Server

Here, `<iss-server>` is the authority of the `iss` URL: its host and
optional port, used as an OCM Server Address as defined in [OCM].

When a front-channel request presents a credential, the Protocol Server
MUST authorize it as follows:

1. If the credential parses as a JWT, extract the `iss` claim without
trusting it; reject the credential if `iss` is missing or is not an
`https` URL, and continue with step 2.  If it does not parse as a JWT,
or when the Protocol Server prefers introspection over local
verification, validate the credential through Token Introspection
instead: an `active` response supplies the fields (`iss`, `sub`, `aud`,
`exp`, `client_id`, `ocm_ip`) used in steps 4 to 6, and steps 2 and 3
are skipped; an inactive response means the request is rejected.
2. Resolve the signing key: fetch (or use a cached copy of) the OCM
Server's Discovery document at `https://<iss-server>/.well-known/ocm`,
read its `jwksUri` field, fetch the JWK Set from that URL, and select
the key matching the token's `kid` header parameter.
3. Verify the token signature and validity per [RFC9068]: the algorithm
MUST be an asymmetric algorithm matching the key, MUST NOT be `none`,
and the `exp` claim MUST be in the future.  The claims `iss`, `sub`,
`aud`, `exp` and `client_id` MUST all be present.
4. Determine the integration mode:
   * If a Share Record exists for the pair (server address from `iss`,
   `client_id` claim), the token is authorized against that record
   (Provisioned Integration).  Any `ocm_ip` claim in the token MUST be
   ignored.
   * Otherwise, if the verified token carries an `ocm_ip` claim and the
   server address from `iss` is paired for Self-Contained Integration,
   or the introspection response carries an `ocm_ip` member, the
   credential is authorized against those claims.
   * Otherwise, reject the request.  Because Share Records only come
   into existence through signed back-channel requests from paired OCM
   Servers, the `ocm_ip` claim is only honored for paired issuers, and
   introspection only ever consults paired endpoints, credentials from
   unrelated issuers, however validly signed, grant nothing.
5. Perform identity binding (next section).
6. Serve the request according to the protocol entry of the Share Record
or of the `ocm_ip` claim or member, honoring its permissions (e.g.
`protocol.webdav.permissions`), its `expiration` if present, and any
protocol-specific restrictions.

The token's `exp` claim is authoritative for token lifetime.  Any expiry
hint delivered alongside the token on the front channel (such as the
`access_token_ttl` form field used by WOPI-style web applications) MUST
agree with the `exp` claim, otherwise the access MUST be rejected.

The Protocol Server MAY cache JWKS documents.  It SHOULD bound the cache
lifetime so that key rotation and key revocation at the OCM Server take
effect within a reasonable time.

## Identity Binding

In Provisioned Integration, a valid signature and a matching Share
Record are not sufficient: the token MUST also be bound to the
identities stored in the record.  The Protocol Server MUST verify that:

* the OCM Address formed as `<sub>@<iss-server>` equals the Share
Record's `owner`, and
* the `aud` claim equals the Share Record's `shareWith`.

OCM Addresses MUST be compared as defined in the Terms section of [OCM]:
compare opaque identifiers byte for byte and complete server addresses
after lowercasing.  Invalid server addresses MUST be rejected.

These checks ensure that an access token can only be used for the exact
Share it was issued for: a token legitimately issued to one Receiving
Party for one Resource cannot be replayed against a Share Record
involving any other party or Resource, even at the same Protocol Server
and from the same OCM Server.  The same checks apply when the fields
come from an introspection response that names a Share Record via
`client_id`.

In Self-Contained Integration, and when serving from the `ocm_ip` member
of an introspection response, there is no stored record to compare
against: the credential itself is the authority, and the owner and the
Receiving Party are read directly from `<sub>@<iss-server>` and `aud`.
The cross-checks above therefore do not apply; what remains is to
enforce the scope of the `ocm_ip` claim (protocol entries, permissions,
expiration) and, where the protocol concerned authenticates the
Receiving Party, to derive that identity from `aud` using the same
address comparison rules.

## Token Presentation per Protocol

How the access token reaches the Protocol Server depends on the access
protocol, and follows [OCM] and its protocol-specific companion
specifications.  Non-normative summary:

* `webdav` - the Receiving Server acts as the API client and presents
the token in the `Authorization: Bearer` header of its WebDAV requests
to the advertised `webdav` endpoint.
* `webapp` - the Receiving Server delivers the token to the Receiving
Party's user agent, which presents it to the advertised `webapp`
endpoint via a form POST (`access_token` field), keeping the token out
of URLs.  The Protocol Server typically responds by establishing a
session (e.g. a cookie scoped to the application) and serving the
application.
* `ssh` - SSH access is authenticated with the recipient's public key
per [OCM] rather than with a bearer token.  An SSH/SFTP Protocol Server
uses the Share Provisioning Request to learn which key material and
paths to authorize, and the Share Revocation Request to withdraw that
authorization.  The token verification rules of this section do not
apply to the SSH data channel itself, and Self-Contained Integration is
consequently not applicable to `ssh`: there is no token presentation
through which an `ocm_ip` claim could travel.

# Lifecycle

## Ordering

In Provisioned Integration, the OCM Server MUST send the Share
Provisioning Request, and receive a success response, before sending the
Share Creation to the Receiving Server.  If provisioning fails, the OCM
Server MUST NOT create the Share: otherwise the Receiving Party would be
notified of a Share whose Resource access cannot work.

## Revocation and Expiration

The OCM Server SHOULD send a Share Revocation Request whenever a Share
ends, whatever the cause: unshared by the Sending Party, expired, or
administratively removed.

Recipient decline and later acceptance follow Share Identity in [OCM],
including local policy.  If provider policy ends the grant, normal
revocation applies.

Revocation is deliberately fire-and-forget: because it is idempotent on
the Protocol Server side, the OCM Server MAY retry it at any time, and a
failure to deliver it MUST NOT block the unshare operation on the OCM
Server.

The Protocol Server SHOULD apply its own bounds on Share Record lifetime
as a backstop against missed revocations:

* If the provisioned Share carries an `expiration`, the Protocol Server
SHOULD stop serving the Share at that time.
* The Protocol Server MAY additionally expire Share Records after an
implementation-defined maximum lifetime; an OCM Server can always
re-provision (idempotently) to extend it.

Note that token expiry alone already limits the damage of a missed
revocation on bearer-token protocols: once the OCM Server stops issuing
fresh tokens for a Share, access ends when the last issued token
expires.

## Lifecycle in Self-Contained Integration

Self-Contained Integration has no provisioning step and no revocation
push.  The Share's lifecycle is enforced entirely at token issuance:

* The OCM Server MUST stop issuing tokens for a Share when it ends,
whatever the cause: unshared by the Sending Party, expired, or
administratively removed.
* Until the last issued token expires, the Protocol Server will continue
to honor it.  Revocation latency is therefore bounded by the maximum
token lifetime, which is why the issuance rules require short-lived
tokens in this mode.

Because the Protocol Server keeps no per-share state, there is nothing
for it to expire or reap.  Protocols that do allocate per-share state
are steered to Provisioned Integration (see Integration Modes); a
Protocol Server that nevertheless creates transient state in this mode
(such as login sessions) SHOULD bound its lifetime independently of the
tokens that created it.

## Lifecycle in Introspected Integration

Introspected Integration needs neither provisioning nor a revocation
push for credential validity: every authorization consults the OCM
Server, modulo response caching, so a revoked or expired Share stops
being served as soon as cached introspection responses expire.
Revocation latency is bounded by the `exp` horizon of the responses,
which the introspection endpoint MUST keep short (see Token
Introspection).

Note that introspection only validates credentials.  If the Protocol
Server allocates per-share resources, it still needs the Share
Revocation Request of Provisioned Integration to release them, which is
one reason the two modes compose.

# Storage Integration

Storage Integration lets an OCM Server mount external storage for a
local user.  The storage service exposes a __Storage API__ that returns
connection details for the storage the user is authorized to access.
The OCM Server then accesses each mount directly using its storage
protocol.  The Storage API is independent of the Integration API for
Shares.  No Share, Pairing or OCM API Discovery is required.

## Connecting Storage

For each storage service, the OCM Server Administrator configures the
HTTPS URL of the Storage API, its audience identifier, the OpenID
Provider and the protocols available to local users.

1. The user selects a storage service on the OCM Server, for example
   by pressing a "Connect storage" button.  The OCM Server selects
   one or more protocols to request for that service.
2. The user signs in with OpenID Connect [OIDC].  The OCM Server MUST
   bind the login to the initiating user's session, service and set of
   protocols, and validate the ID Token before using the access token.
3. The OCM Server uses the access token to authenticate a Storage
   Request.  The Storage API authorizes each protocol independently
   and returns the available mount configurations.
4. The user selects which storage to mount.  The OCM Server MUST bind
   the selection and the resulting mounts to the initiating local user.

The OCM Server and the OpenID Provider agree on the flow and client
authentication method at registration.  The Authorization Code Flow
with PKCE [RFC7636] using `S256` is RECOMMENDED.  An OCM Server
registered as a confidential client can authenticate at the token
endpoint with its `client_id` and `client_secret`, with or without
PKCE.  If it uses the OIDC Authorization Code Flow without PKCE, it
MUST send a fresh, session-bound `nonce` and verify it in the ID Token
[RFC9700].

The provisioning `access_token` MUST be a short-lived bearer JWT
[RFC9068] whose `aud` includes the Storage API's audience identifier.
The OCM Server can request this audience using the `resource`
parameter [RFC8707] where supported.  It MUST NOT send an ID Token,
refresh token, client secret or Share credential to the Storage API.

## Storage Request

The OCM Server MUST send an HTTPS POST to the configured Storage API
URL using the `Bearer` scheme in the `Authorization` header [RFC6750].
The `Content-Type` MUST be `application/json`.  The body MUST be a JSON
object with a non-empty `protocols` array.  Each entry is an object
with a REQUIRED `name` string identifying a profile in the "OCM Storage
Integration Protocols" registry.  The profile defines any additional
fields in that entry.  Names are case-sensitive and MUST be unique
within the request.  Array order does not indicate preference.

A request for S3 alone has the following body:

~~~ json
{"protocols": [{"name": "s3"}]}
~~~
{: #ip-storage-s3-request-example}

The following request asks for both S3 and SSH access.  The path is
illustrative and the access token and public key are abbreviated.

~~~ http
POST /storage HTTP/1.1
Host: api.example.org
Authorization: Bearer eyJ0eXAiOiJhdCtqd3QiLCJhbGciOiJSUzI1NiJ9...
Content-Type: application/json
Content-Length: 85

{
  "protocols": [
    {"name": "s3"},
    {"name": "ssh", "public_key": "..."}
  ]
}
~~~
{: #ip-storage-request-example}

Before provisioning access, the Storage API MUST validate the token
according to Section 4 of [RFC9068], including its type, signature,
trusted issuer, audience and expiration.  It MUST identify the user
by the verified `iss` and `sub` claims, never by a user identifier in
the request body.  For each protocol, it MUST check that the grant
permits the client identified by `client_id` to provision that protocol
for the user and return only storage covered by that authorization.

## Storage Response

On success the Storage API MUST return HTTP 200 with an
`application/json` object and `Cache-Control: no-store`.  The
`protocols` array MUST contain one entry for each requested protocol
with at least one mount available to the user.  Each entry MUST
contain the requested `name` and the profile's non-empty array of
mount configurations.  The Storage API MUST omit unsupported protocols
and those for which the user has no authorized mounts.

If none of the requested protocols can be served, the Storage API MUST
return HTTP 200 with the following body:

~~~ json
{"protocols": []}
~~~
{: #ip-storage-empty-response-example}

For the S3 and SSH request above, a service that can offer only an S3
bucket responds as follows:

~~~ http
HTTP/1.1 200 OK
Content-Type: application/json
Cache-Control: no-store
Content-Length: 459

{
  "protocols": [
    {
      "name": "s3",
      "buckets": [
        {
          "id": "b-42",
          "mount_name": "Research",
          "description": "Project observations",
          "bucket": "observations-2026",
          "endpoint": "https://s3.example.org",
          "region": "eu-west-1",
          "access_key": "example-access-key",
          "secret_key": "example-secret-key",
          "use_path_style": true
        }
      ]
    }
  ]
}
~~~
{: #ip-storage-response-example}

Each mount configuration is an object with the following fields in
addition to those defined by the profile.  Unless otherwise specified,
all fields are REQUIRED non-empty strings.

* `id` - opaque, stable identifier of the storage within the service
  and protocol.  It MUST be unique in the mount array and MUST NOT
  change when credentials are rotated.
* `mount_name` - suggested local folder name, a single path component.
* `description` - human-readable description, which MAY be empty.

The OCM Server MUST match entries by `name`, not by position, and
reject entries with absent, duplicate or unrequested names.  It MUST
validate each entry against its profile before use and ignore unknown
response fields.
It MUST NOT overwrite an existing folder on the basis of `mount_name`.
For each local user, the service, protocol and `id` together identify
an existing mount when the user reconnects.

## Errors

The Storage API MUST reject a missing or invalid access token with
HTTP 401 and a `WWW-Authenticate: Bearer` challenge per [RFC6750].
It MUST return HTTP 403 if the grant does not permit use of the Storage
API itself.

The Storage API MUST reject a malformed request with HTTP 400 before
provisioning any storage.  This includes a missing or empty `protocols`
array, missing or duplicate protocol names and invalid parameters for
a supported profile.  An unsupported protocol name is not an error.

If a server failure prevents the Storage API from processing the
request, it MUST return a 5xx status rather than an empty result.

## Storage Profiles

### S3

The `s3` request entry has no additional fields.  Each entry in the
`buckets` array provides access to one S3 bucket:

* `bucket` - bucket name.
* `endpoint` - HTTPS service origin, including the port if non-default,
  without the bucket name.
* `region` - region used for AWS Signature Version 4 [SigV4].
* `access_key` and `secret_key` - persistent access key ID and secret
  access key used to sign requests.
* `use_path_style` (boolean) - if true, address the bucket as the first
  path component; if false, prepend the bucket name and a dot to the
  endpoint's host name.

### SSH

The `ssh` request entry MUST include `public_key`, the OCM Server's
public key for this user and service.  The Storage API MUST authorize
that key for SFTP access to the returned directories.  Each entry in
the `directories` array contains:

* `host` - SSH host name.
* `port` (integer, 1 to 65535) - TCP port.
* `username` - login name for public-key authentication.
* `path` - absolute path of the directory in the SFTP session.
* `host_key` - server public key the OCM Server MUST verify when
  establishing the SSH connection.

Both `public_key` and `host_key` consist of the SSH key algorithm name,
a single space and the base64 encoding [RFC4648] of the public key blob
defined in Section 6.6 of [RFC4253].  The algorithm names inside and
outside the blob MUST match.  The private key MUST remain on the OCM
Server.

### WebDAV

The `webdav` [RFC4918] request entry MAY include `auth_methods`,
a non-empty array of distinct, case-sensitive method names in order
of preference, most preferred first.  Omitting `auth_methods` is
equivalent to offering only `bearer`.

~~~ json
{
  "protocols": [
    {"name": "webdav", "auth_methods": ["ocm", "bearer", "basic"]}
  ]
}
~~~
{: #ip-storage-webdav-request-example}

For each authorized collection, the Storage API MUST select the first
offered method it supports and permits for that collection.  It MUST
skip unknown methods and omit collections for which no method matches.

Each entry in the `collections` array MUST contain the collection's
absolute HTTPS `url` and an `auth` object.  This object MUST contain
the selected `method` and credentials for that method only:

* `basic`: `username` and `password` for HTTP Basic authentication
  [RFC7617] over HTTPS.
* `bearer`: `access_token` for the collection [RFC6750], optionally
  with `expires_in` (positive integer, lifetime in seconds).  The
  service MAY also supply `refresh_token` and `tokenEndPoint` together
  for OAuth renewal.
* `ocm`: `sharedSecret` and `tokenEndPoint` for the Code Flow of [OCM].

Additional specifications can define new method names and their
`auth` fields.  The OCM Server MUST reject an unoffered method and
MUST NOT switch methods on authentication or renewal failure.

For example, the following response selects `ocm`:

~~~ json
{
  "protocols": [
    {
      "name": "webdav",
      "collections": [
        {
          "id": "c-42",
          "mount_name": "Research",
          "description": "Project observations",
          "url": "https://dav.example.org/observations/",
          "auth": {
            "method": "ocm",
            "sharedSecret": "example-mount-secret",
            "tokenEndPoint": "https://api.example.org/ocm/token"
          }
        }
      ]
    }
  ]
}
~~~
{: #ip-storage-webdav-code-flow-example}

#### WebDAV Token Renewal

For `ocm` and `bearer`, the OCM Server MUST present only the WebDAV
access token to the collection.  It MUST send a `sharedSecret` or
`refresh_token` only to the corresponding `tokenEndPoint`, which MUST
be an absolute HTTPS URL.

For `ocm`, the storage service associates the registered OIDC client
with the OCM Server Address and verification keys of the local server.
It MUST bind the `sharedSecret` to that server, user and collection.
The OCM Server MUST send a signed Token Request as in the Code Flow
of [OCM], with `grant_type=authorization_code`, its OCM Server Address
as `client_id` and the `sharedSecret` as `code`.  The token endpoint
MUST verify the signature against the bound server's keys and check
that the grant is still valid on every exchange.

The OCM Server retains the same `sharedSecret` and repeats the signed
exchange to obtain a new `access_token` before the current one expires.
The secret serves the purpose of a refresh token, but the OCM Code
Flow issues no separate `refresh_token`.

For `bearer` with OAuth renewal, the `refresh_token` MUST be issued to
the OCM Server as the registered client for that endpoint.  The OCM
Server uses `grant_type=refresh_token` as specified in Section 6 of
[RFC6749].  If the response includes a new refresh token, the OCM
Server MUST replace the previous one.

# Security Considerations

## Threat Model

The threat model follows the Internet threat model described in
[RFC3552] and inherits the trust assumptions of [OCM].  It assumes that
the Sending and Receiving OCM Servers, paired Protocol Servers, and any
delegated Token Server have not been compromised and correctly enforce
the protocol and their local authorization policies.  Their
administrative interfaces, host operating systems, private keys,
credentials, and underlying storage are part of the trusted endpoints.
Compromise of an endpoint or its trusted infrastructure is outside the
scope of this specification.

An attacker is assumed to have extensive control of the communication
channel and may observe, block, replay, insert, modify, delay, or
reorder traffic.  TLS, HTTP Message Signatures, JWT signatures, and
authenticated introspection provide the protections described in this
specification against such an attacker.

An attacker may operate an OCM Server or Protocol Server of their own,
control a remote user, steal a bearer credential, or submit malformed
back-channel or front-channel requests.  An unpaired server can make
assertions under its own identity, but must not thereby gain access to a
pairing, a Share Record, or a Resource.  Implementations are expected to
verify pairing, authentication, identity binding, permissions, and
Resource scope independently.

Pairing creates an explicit administrative trust relationship.  A
paired OCM Server is trusted to provision authorized Shares, issue
tokens for valid grants, and provide truthful Share information.  A
Protocol Server is part of the Sending Server's trusted computing base
for every protocol it serves and is trusted to enforce identity
bindings, permissions, and protocol restrictions.  A delegated Token
Server is trusted with token-signing authority and with the Share and
identity information needed to issue credentials.

Provisioned and Introspected Integration disclose the full Share
Creation payload to the Protocol Server with every `sharedSecret`
removed.  Depending on the Share, this can include the sender, owner,
Receiving Party, display names, Resource name and description, Resource
and Share types, protocol endpoints, permissions, expiration, and
extension metadata.  Provisioned Integration transfers this information
over the signed back channel before Resource access and normally stores
it as a Share Record.  Introspected Integration transfers it through the
additional introspection exchange and permits the resulting response to
be cached until its stated expiration.  In addition to the Share
information returned by introspection, the Protocol Server receives the
presented `sharedSecret` itself and may use or retain it as permitted
under Secret Handling.

Self-Contained Integration discloses slightly less information.  The
JWT presented to the Protocol Server contains the `ocm_ip` claim with
the protocol details, `providerId`, Resource type, and selected optional
Share metadata, while the enclosing JWT claims identify the issuer,
owner, and Receiving Party.  The same JWT form is used by Introspected
Integration, but Self-Contained Integration performs no additional
introspection request.  The `ocm_ip` contents are visible to the
Protocol Server and to every other holder of the JWT, including a
Receiving Party's user agent for applicable protocols.

Bearer tokens grant access to their holder until they expire or cease
to be accepted and therefore need to remain confidential.  The
cryptographic mechanisms authenticate assertions and protect exchanges
in transit; they do not establish that Resource content is safe.

The three modes make different availability and revocation trade-offs.
Provisioned Integration depends on delivery of lifecycle requests.
Self-Contained Integration cannot revoke an issued token before expiry.
Introspected Integration depends on availability of the introspection
endpoint and permits revocation only after cached positive responses
expire.  No mode prevents a required OCM Server or Protocol Server from
selectively or completely denying service.

## Storage Credentials

The OCM Server trusts the Storage API to supply storage endpoints and
credentials.  It MUST validate endpoints against local policy before
connecting, authenticate each endpoint and send credentials only to
their intended destination.  It MUST NOT follow redirects when sending
a Storage Request or use the provisioning token to access storage.

The OCM Server MUST keep the provisioning token and storage credentials
out of the user agent, logs and exchanges with remote OCM Servers.
For selection it can present the protocol name, `id`, `mount_name` and
`description` while holding the configurations server-side.  It MUST
protect stored credentials from other users and delete them when no
longer needed.

The provisioning token can expire while a mount remains usable.
Storage services MUST provide a way to revoke storage credentials and
SSH key authorizations independently of that token.  Removing a local
mount does not itself revoke access at the storage service.

## Secret Handling

Provisioned and Self-Contained Integration avoid transferring the
Share's `sharedSecret` to the Protocol Server.  Introspected Integration
necessarily exposes the presented credential to the Protocol Server and
therefore has different secret-handling requirements:

* The Integration API strips every `sharedSecret` from the provisioning
payload, and the `ocm_ip` claim does not contain one.  A Protocol Server
therefore receives no `sharedSecret` through either of those mechanisms.
* In Introspected Integration, the Receiving Server may present a legacy
`sharedSecret` on the front channel.  The Protocol Server MUST
successfully introspect the credential before relying on it.
* After successful introspection, the Protocol Server MAY use the
presented `sharedSecret` to access another protocol entry of the same
Share when this is necessary to serve the requested protocol.  For
example, a web application Protocol Server may use it to access a WebDAV
entry in the same multi-protocol Share, whether that entry is served by
another Protocol Server or by the OCM Server.
* Such use MUST remain within the Resource, protocols, permissions, and
parties identified by the successful introspection response.  The
credential MUST NOT be used for another Share or retained beyond the
period during which the introspection response may be relied upon.
Continued use after that period requires a new successful introspection.
* A Protocol Server that retains a `sharedSecret` for this purpose MUST
protect it as a bearer credential.  It MUST NOT place it in URLs or logs
and MUST delete it when it is no longer needed.
* No pairing secret exists; the back channel is authenticated by HTTP
Message Signatures against published keys, the front channel by JWT
signatures against the same keys, and introspection requests by HTTP
Message Signatures against the Protocol Server's published keys.
* The Protocol Server holds no signing keys for this protocol, with two
exceptions: a Protocol Server using Introspected Integration holds a
request-signing key, published at the JWKS URL exchanged during
pairing, and
a delegated Token Server (sketched in the note on delegating the token
endpoint) holds its own token-signing key, whose public part is
published through the OCM Server's JWKS.

The Protocol Server does handle bearer access tokens on the front
channel.  These MUST be treated as confidential, MUST NOT be placed in
URLs, and SHOULD NOT be logged or persisted beyond their lifetime,
consistent with the Code Flow considerations of [OCM].

## Legacy Shared-Secret Access Requires Introspection

Without the Code Flow, the only credential is the long-lived
`sharedSecret` itself, which the Receiving Server presents directly on
the front channel.  The Protocol Server cannot validate it on its own.
A Protocol Server MUST NOT accept a front-channel credential other than
a verifiable access token or a credential validated through Token
Introspection, except for the SSH public-key mechanism of [OCM].

Successful introspection authorizes the Protocol Server to rely on the
credential until the `exp` horizon of the introspection response.  This
includes using the credential for another protocol entry of the same
Share as described under Secret Handling.

Introspected Integration therefore reintroduces, deliberately and only
for compatibility, the per-request coupling to the OCM Server that the
other modes remove.  Deployments that do not need to serve legacy
Receiving Servers SHOULD NOT enable it.

The introspection endpoint is a sensitive interface: left
unauthenticated, it would let anyone test guessed or stolen credentials
for validity (Section 4 of [RFC7662]).  The signature and pairing
requirements of the Token Introspection section are therefore mandatory,
and the endpoint SHOULD additionally rate-limit failed introspections
per caller.

## Trust Granted to the Paired OCM Server

Pairing grants the OCM Server significant power over the Protocol
Server: every accepted Share Provisioning Request may consume resources
(storage, compute sessions) and instructs the Protocol Server to serve
content to third parties.  The allowlist is therefore REQUIRED, and an
empty allowlist means the Integration API rejects all requests.

The Protocol Server SHOULD apply resource limits per paired OCM Server
(number of Share Records, concurrent sessions, storage) so that requests
from one pairing, including excessive requests caused by malfunction or
an unexpectedly large workload, cannot exhaust it.

Conversely, the OCM Server places trust in the Protocol Server to
enforce the permissions and identity bindings of this document.
Operators SHOULD treat the Protocol Server as part of the Sending
Server's trusted computing base for the protocols it serves.

## Self-Contained Tokens

Self-Contained Integration shifts all authority into the token, with
three major consequences:

* Revocation latency.  An issued token cannot be withdrawn; it can only
expire.  The normative cap on token lifetime in the issuance rules is
what keeps "unshare" meaningful in this mode, and implementations MUST
NOT relax it by issuing long-lived self-contained tokens for
convenience.
* Metadata exposure.  The `ocm_ip` claim is readable by anyone who holds
the token.  For `webapp` Shares in particular, the token transits the
Receiving Party's user agent, so the embedded Share metadata is visible
to the Receiving Party.  The OCM Server MUST NOT place information in
the `ocm_ip` claim that the Receiving Party is not entitled to see, and
SHOULD keep the claim minimal.
* Allowlist is mandatory.  In Provisioned Integration, pairing is
implicitly enforced by the existence of the Share Record.  In
Self-Contained Integration the issuer allowlist is the only thing
standing between any internet-hosted JWKS and Resource access; the
requirement to check the token's issuer against the pairing allowlist
before honoring an `ocm_ip` MUST be enforced.

Provisioned and Self-Contained Integration MUST NOT be mixed for a
single Share.  If a provisioned Share's tokens also carried `ocm_ip`
claims, a token issued before a Share Revocation Request would continue
to grant access through the self-contained path until it expired,
silently surviving the revocation.  This is why the issuance rules
forbid the `ocm_ip` claim on tokens for provisioned Shares, and why
verification gives an existing Share Record precedence over the claim.
Introspected Integration, by contrast, composes safely with Provisioned
Integration: the introspection response names the Share Record via
`client_id`, and revocation of the record takes effect immediately.

## Signature and Token Verification Considerations

The HTTP Message Signature rules of [OCM] apply to the back channel:
exactly one signature with `tag="ocm"`, required covered components,
`created` freshness, and an asymmetric key from the expected peer's
JWK Set whose `kid` matches `keyid`.  Dictionary labels are arbitrary.
An advertised JWKS or token endpoint may use another host; its URL does
not change the peer's identity.  Two considerations deserve emphasis:

* Reverse proxies: when TLS terminates in front of the Protocol Server,
the internally observed URI differs from the signed `@target-uri`.  The
Protocol Server MUST reconstruct the public URL for verification, and
MUST only trust forwarding headers set by its own proxy.
* Issuer/key binding: on the front channel, the key used to verify a
token MUST be fetched from the JWKS advertised by its issuer's OCM
Server.  The Share Record lookup MUST use that same OCM Server Address.
Using one server's keys with another's Share Records would allow
cross-tenant confusion on a multi-tenant Protocol Server.

## Denial of Service

The Integration API performs the allowlist check before fetching any
keys, so unsolicited requests from arbitrary servers are rejected
without outbound traffic.  Front-channel token verification does fetch
JWKS documents from token-asserted issuers; implementations SHOULD
rate-limit verification failures and SHOULD restrict JWKS fetching to
trusted destinations advertised by paired OCM Servers, since no unpaired
issuer's credential can ever be honored in any integration mode.  In
Introspected Integration the Protocol Server additionally generates one
introspection request per uncached front-channel credential;
implementations SHOULD apply negative caching with a short lifetime so
that a flood of invalid credentials does not translate into a flood of
introspection traffic towards the OCM Server.

## Underlying Security Specifications

This specification relies on the base Open Cloud Mesh protocol [OCM],
HTTP Message Signatures [RFC9421], JSON Web Keys and JWK Sets [RFC7517],
Digest Fields [RFC9530], JSON Web Tokens [RFC7519], OAuth 2.0 Token
Introspection [RFC7662], and the JWT Profile for OAuth 2.0 Access Tokens
[RFC9068].  All security considerations in those specifications apply
to implementations of OCM-IP.

These specifications need to be considered together.  A signature or
token is only as trustworthy as the provenance and protection of its
key, a signed `Content-Digest` provides content integrity only when both
the signature and digest are validated, and an active introspection
response grants authority only within the authenticated pairing and
until its stated expiration.

# IANA Considerations

## JSON Web Token Claims Registry

The following claim is to be registered in the "JSON Web Token Claims"
registry (using the template from [RFC7519]): Claim Name: ocm_ip Claim
Description: Open Cloud Mesh Share information for self-contained
Protocol Server integration Change Controller: IETF Specification
Document(s): the present Draft, once in RFC form

## OAuth Token Introspection Response Registry

The following member is to be registered in the "OAuth Token
Introspection Response" registry established by [RFC7662]: Name: ocm_ip
Description: Open Cloud Mesh Share information for Protocol Server
integration Change Controller: IETF Specification Document(s): the
present Draft, once in RFC form

## OCM Storage Integration Protocols Registry

IANA is requested to create the "OCM Storage Integration Protocols"
registry in the "Open Cloud Mesh (OCM) Parameters" group defined by
[OCM].  It records the `name` values used in the `protocols` arrays
of Storage Requests and Responses.
Registration does not advertise support for a protocol in OCM API
Discovery or define its use in a Share Creation.

   Registration Policy: Specification Required [RFC8126]

   Initial Contents:

~~~
   +==========+=====================+================+
   | Protocol | Description         | Reference      |
   +==========+=====================+================+
   | s3       | S3 buckets          | This document  |
   | ssh      | SFTP directories    | This document  |
   | webdav   | WebDAV collections  | This document  |
   +==========+=====================+================+
~~~

Protocol names MUST begin with a lowercase ASCII letter and contain
only lowercase ASCII letters, digits and hyphens.  The Designated
Expert MUST verify that the name is unique and the referenced
specification defines the protocol's request fields, the name and
contents of its mount array, and how the OCM Server authenticates
and accesses the storage.

Neither the Integration API nor the introspection endpoint is exposed
at a Well-Known URI; their locations are exchanged during pairing.
The Storage API URL is configured locally.

# Copying conditions

The author(s) agree to grant third parties the irrevocable right to
copy, use and distribute the work, with or without modification, in any
medium, without royalty, provided that, unless separate permission is
granted, redistributed modified works do not contain misleading author,
version, name of work, or endorsement information.

# References

## Normative References

[OCM] Lo Presti, G., de Jong, M.B., Baghbani, M. and Nordin, M.  "[Open
Cloud Mesh](
https://datatracker.ietf.org/doc/draft-ietf-ocm-open-cloud-mesh/)", Work
in Progress.

[OIDC] Sakimura, N., Bradley, J., Jones, M., de Medeiros, B. and
Mortimore, C., "[OpenID Connect Core 1.0 incorporating errata set 2](
https://openid.net/specs/openid-connect-core-1_0.html)", December 2023.

[RFC2119] Bradner, S. "[Key words for use in RFCs to Indicate
Requirement Levels](https://datatracker.ietf.org/doc/html/rfc2119)",
March 1997.

[RFC4253] Ylonen, T. and Lonvick, C. (ed), "[The Secure Shell (SSH)
Transport Layer Protocol](
https://datatracker.ietf.org/doc/html/rfc4253)", January 2006.

[RFC4648] Josefsson, S., "[The Base16, Base32, and Base64 Data
Encodings](https://datatracker.ietf.org/doc/html/rfc4648)", October
2006.

[RFC4918] Dusseault, L. M. "[HTTP Extensions for Web Distributed
Authoring and Versioning](
https://datatracker.ietf.org/doc/html/rfc4918)", June 2007.

[RFC6749] Hardt, D. (ed), "[The OAuth 2.0 Authorization Framework](
https://datatracker.ietf.org/html/rfc6749)", October 2012.

[RFC6750] Jones, M. and Hardt, D., "[The OAuth 2.0 Authorization
Framework: Bearer Token Usage](
https://datatracker.ietf.org/doc/html/rfc6750)", October 2012.

[RFC7517] Jones, M., "[JSON Web Key (JWK)](
https://datatracker.ietf.org/doc/html/rfc7517)", May 2015.

[RFC7519] Jones, M., Bradley, J., Sakimura, N., "[JSON Web Token
(JWT)](https://datatracker.ietf.org/doc/html/rfc7519)", May 2015.

[RFC7617] Reschke, J., "[The 'Basic' HTTP Authentication Scheme](
https://datatracker.ietf.org/doc/html/rfc7617)", September 2015.

[RFC7636] Sakimura, N., Bradley, J. and Agarwal, N., "[Proof Key for
Code Exchange by OAuth Public Clients](
https://datatracker.ietf.org/doc/html/rfc7636)", September 2015.

[RFC7662] Richer, J. (ed), "[OAuth 2.0 Token Introspection](
https://datatracker.ietf.org/doc/html/rfc7662)", October 2015.

[RFC8126] Cotton, M., Leiba, B. and Narten, T., "[Guidelines for Writing
an IANA Considerations Section in RFCs](
https://datatracker.ietf.org/doc/html/rfc8126)", June 2017.

[RFC8174] Leiba, B. "[Ambiguity of Uppercase vs Lowercase in RFC 2119
Key Words](https://datatracker.ietf.org/html/rfc8174)", May 2017.

[RFC8615] Nottingham, M. "[Well-Known Uniform Resource Identifiers
(URIs)](https://datatracker.ietf.org/doc/html/rfc8615)", May 2019.

[RFC9068] Bertocci, V., "[JSON Web Token (JWT) Profile for OAuth 2.0
Access Tokens](https://datatracker.ietf.org/doc/html/rfc9068)", October
2021.

[RFC9421] Backman, A., Richer, J. and Sporny, M. "[HTTP Message
Signatures](https://tools.ietf.org/html/rfc9421)", February 2024.

[RFC9530] Polli, R., Marwood, D., "[Digest Fields](
https://datatracker.ietf.org/doc/html/rfc9530)", February 2024.

[RFC9700] Lodderstedt, T., Bradley, J., Labunets, A. and Fett, D.,
"[Best Current Practice for OAuth 2.0 Security](
https://datatracker.ietf.org/doc/html/rfc9700)", January 2025.

[SigV4] Amazon Web Services, "[AWS Signature Version 4 for API
requests](
https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_sigv.html)".

## Informative References

[RFC3552] Rescorla, E. and Korver, B.  "[Guidelines for Writing RFC Text
on Security
Considerations](https://datatracker.ietf.org/doc/html/rfc3552)", BCP 72,
July 2003.

[RFC8693] Jones, M., Nadalin, A., Campbell, B., Bradley, J. and
Mortimore, C., "[OAuth 2.0 Token Exchange](
https://datatracker.ietf.org/doc/html/rfc8693)", January 2020.

[RFC8707] Campbell, B., Bradley, J. and Tschofenig, H., "[Resource
Indicators for OAuth 2.0](
https://datatracker.ietf.org/doc/html/rfc8707)", February 2020.

# Appendix A: Examples

The first set of examples shows Provisioned Integration:
`cloud.example.org` is the OCM Server and `hub.example.org` is a
Protocol Server running a computational notebook platform, paired with
`cloud.example.org` and serving the `webapp` protocol.  Alice
(`alice@cloud.example.org`) shares a notebook with Bob
(`bob@receiver.example.org`).  Self-Contained and Introspected
Integration examples follow at the end.

## Share Provisioning Request

The OCM Server pushes the Share to the Protocol Server before notifying
the Receiving Server.  The body is the Share Creation with every
`sharedSecret` removed (line breaks in the signature headers for display
purposes only):

<sourcecode type="http" anchor="ip-provisioning-request-example">
POST /services/ocm/shares HTTP/1.1
Host: hub.example.org
Date: Wed, 10 Jun 2026 14:00:00 GMT
Content-Type: application/json
Content-Digest: sha-256=:ENfuyyRU0yFW73E4NOx3EXuJJxPOa+crVo6dOfGH77o=:
Content-Length: 669
Signature-Input: ocm=("@method" "@target-uri" "content-digest" \
  "content-length");created=1781186400;\
  keyid="cloud.example.org#key1";alg="ed25519";tag="ocm"
Signature: ocm=:[signature-value]:

{
  "shareWith": "bob@receiver.example.org",
  "name": "analysis.ipynb",
  "providerId": "7c084226-d9a1-11e6-bf26-cec0c932ce01",
  "owner": "alice@cloud.example.org",
  "sender": "alice@cloud.example.org",
  "shareType": "user",
  "resourceType": "file",
  "protocol": {
    "name": "multi",
    "webdav": {
      "uri": "7c084226-d9a1-11e6-bf26-cec0c932ce01",
      "permissions": [
        "read",
        "write"
      ],
      "requirements": ["must-exchange-token"]
    },
    "webapp": {
      "uri": "https://hub.example.org/services/ocm/open",
      "targets": ["blank"],
      "permissions": ["write"],
      "requirements": ["must-exchange-token"]
    }
  }
}
</sourcecode>

The Protocol Server stores the Share Record under (`cloud.example.org`,
`7c084226-d9a1-11e6-bf26-cec0c932ce01`) and responds:

<sourcecode type="http" anchor="ip-provisioning-response-example">
HTTP/1.1 201 Created
Content-Type: application/json

{ "status": "stored" }
</sourcecode>

The OCM Server then sends the Share Creation to `receiver.example.org`
per [OCM], with `must-exchange-token` in the protocol requirements and
with the `webapp` entry pointing at the Protocol Server (and a fresh
`sharedSecret`, which only the Receiving Server learns).

## Access Token

When the Receiving Server performs the Code Flow at
`https://cloud.example.org/ocm/token`, the issued JWT carries the JOSE
header:

~~~ json
{
  "typ": "at+jwt",
  "alg": "EdDSA",
  "kid": "cloud.example.org#key1"
}
~~~
{: #ip-access-token-header-example}

and the Claims Set:

~~~ json
{
  "iss": "https://cloud.example.org",
  "sub": "alice",
  "aud": "bob@receiver.example.org",
  "client_id": "7c084226-d9a1-11e6-bf26-cec0c932ce01",
  "iat": 1781186460,
  "exp": 1781190060,
  "jti": "f3b9c0aa-2f6e-4d57-9d24-6f0a1f6d9b11"
}
~~~
{: #ip-provisioned-token-claims-example}

## Front-Channel Access

Bob's user agent form-POSTs the token to the advertised `webapp`
endpoint:

~~~
POST /services/ocm/open HTTP/1.1
Host: hub.example.org
Content-Type: application/x-www-form-urlencoded

access_token=eyJ0eXAiOiJhdCtqd3QiLCJhbGciOiJFZERTQSIs...
~~~
{: type="http"}

The Protocol Server verifies the JWT against the JWK Set advertised
at the `jwksUri` of `https://cloud.example.org/.well-known/ocm`, looks
up the Share Record by (`cloud.example.org`,
`7c084226-d9a1-11e6-bf26-cec0c932ce01`), checks that
`alice@cloud.example.org` equals the stored `owner` and that
`bob@receiver.example.org` equals the stored `shareWith`, and then
starts (or resumes) the notebook session for the Share.

## Share Revocation Request

When Alice unshares the notebook (body shown without the signature
headers, which are as in the provisioning example):

<sourcecode type="http" anchor="ip-revocation-request-example">
POST /services/ocm/revoke HTTP/1.1
Host: hub.example.org
Content-Type: application/json

{
  "sender": "alice@cloud.example.org",
  "providerId": "7c084226-d9a1-11e6-bf26-cec0c932ce01"
}
</sourcecode>

<sourcecode type="http" anchor="ip-revocation-response-example">
HTTP/1.1 200 OK
Content-Type: application/json

{ "status": "revoked" }
</sourcecode>

A repeated revocation for the same `providerId` returns `{ "status":
"gone" }` with HTTP status 200.

## Self-Contained Integration

`dav.example.org` is a stateless WebDAV gateway in front of an existing
storage system, paired with `cloud.example.org` for Self-Contained
Integration.  No provisioning takes place; the gateway exposes no
Integration API and keeps no Share Records.  Alice shares a folder with
Bob, and the OCM Server advertises a `webdav` endpoint at the gateway in
the Share Creation.

When the Receiving Server performs the Code Flow at
`https://cloud.example.org/ocm/token`, the issued JWT carries:

~~~ json
{
  "iss": "https://cloud.example.org",
  "sub": "alice",
  "aud": "bob@receiver.example.org",
  "client_id": "receiver.example.org",
  "iat": 1781186460,
  "exp": 1781186760,
  "jti": "0d9e3c4b-5a6f-4e21-8c37-2b1a9f8e7d65",
  "ocm_ip": {
    "providerId": "9b2e41d7-aa31-4a02-9f0d-3c5e8b7a6f10",
    "resourceType": "folder",
    "name": "dataset-2026",
    "protocol": {
      "name": "multi",
      "webdav": {
        "uri": "9b2e41d7-aa31-4a02-9f0d-3c5e8b7a6f10",
        "permissions": ["read"]
      }
    }
  }
}
~~~
{: #ip-self-contained-token-claims-example}

Note the short lifetime (300 seconds): the Receiving Server re-exchanges
the `sharedSecret` at the `tokenEndPoint` for a fresh token before each
expiry, per [OCM], and unsharing takes effect within at most that
lifetime.

The Receiving Server accesses the Resource directly:

~~~
PROPFIND /dav/9b2e41d7-aa31-4a02-9f0d-3c5e8b7a6f10 HTTP/1.1
Host: dav.example.org
Authorization: Bearer eyJ0eXAiOiJhdCtqd3QiLCJhbGciOiJFZERTQSIs...
Depth: 1
~~~
{: type="http"}

The gateway verifies the JWT against the JWK Set advertised at the
`jwksUri` of `https://cloud.example.org/.well-known/ocm`, finds no
Share Record for (`cloud.example.org`, `receiver.example.org`),
confirms that
`cloud.example.org` is paired for Self-Contained Integration, and serves
the PROPFIND read-only, scoped to the `uri` in the `ocm_ip` claim.

## Introspected Integration

`legacy.example.com` is a Receiving Server that does not support the
`exchange-token` capability.  Alice shares the same kind of folder with
Carol (`carol@legacy.example.com`).  The Share Creation is
a legacy [OCM] share: the `webdav` entry points at `dav.example.org` and
carries a `sharedSecret`, with no `must-exchange-token` requirement.
`dav.example.org` is paired with `cloud.example.org` for Introspected
Integration and holds a request-signing key published at the JWKS URL
exchanged during pairing (`https://dav.example.org/jwks`).

The Receiving Server presents the secret directly, per the legacy
resource access flow of [OCM]:

~~~
PROPFIND /dav/4f6a2c81-77b0-4c0e-9e64-1d2f3a5b6c7d HTTP/1.1
Host: dav.example.org
Authorization: Bearer shr-9wq4xkz7vmd2
Depth: 1
~~~
{: type="http"}

The credential does not parse as a JWT, so the gateway introspects it
(signature headers as in the provisioning example, but signed by the
gateway with keyid="dav.example.org#key1"):

<sourcecode type="http" anchor="ip-introspection-request-example">
POST /ocm/introspect HTTP/1.1
Host: cloud.example.org
Content-Type: application/x-www-form-urlencoded

token=shr-9wq4xkz7vmd2
</sourcecode>

<sourcecode type="http"
anchor="ip-active-introspection-response-example">
HTTP/1.1 200 OK
Content-Type: application/json

{
  "active": true,
  "iss": "https://cloud.example.org",
  "sub": "alice",
  "aud": "carol@legacy.example.com",
  "exp": 1781186760,
  "ocm_ip": {
    "providerId": "4f6a2c81-77b0-4c0e-9e64-1d2f3a5b6c7d",
    "resourceType": "folder",
    "name": "dataset-2026",
    "protocol": {
      "name": "multi",
      "webdav": {
        "uri": "4f6a2c81-77b0-4c0e-9e64-1d2f3a5b6c7d",
        "permissions": [
          "read"
        ]
      }
    }
  }
}
</sourcecode>

The gateway serves the PROPFIND read-only and MAY cache this response
until `exp`.  When Alice unshares the folder, introspection starts
returning `{"active": false}`, and Carol's access ends as soon as the
cached response expires.

# Changes

This section collects the changes with respect to the previous version
in the IETF datatracker.  It is meant to ease the review process and it
shall be removed when going to RFC last call.

## Working Group Version 00

* First Working Group version, adopted by the OCM Working Group.

## Individual Submission Version 01

* Added the threat model.

## Individual Submission Version 00

* Initial version.

# Acknowledgements

This protocol generalizes a working integration between Nextcloud and
JupyterHub developed at SUNET, and builds directly on the Code Flow, JWT
access token, and HTTP Message Signature work in the Open Cloud Mesh
specification.  Thanks to the OCM community for the discussions that
shaped the webapp sharing design this document extends, and in
particular to Enrique Pérez Arnaud and Matthias Kraus who helped shape
the format of this protocol. 

Work on this document has been funded by [Sovereign Tech Agency][sta]
through the [Tech Fund][sta-fund], with a specific [project][sta-ocm].

[sta-ocm]: https://www.sovereign.tech/tech/open-cloud-mesh

[sta-fund]: https://www.sovereign.tech/programs/fund

--- back
