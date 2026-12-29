---
title: >-
  Federated Groups in Open Cloud Mesh using Messaging Layer Security
abbrev: "OCM MLS Federated Groups"
docname: draft-ietf-ocm-mls-federated-groups-02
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

This document defines an extension to the Open Cloud Mesh (OCM) protocol
to support federated groups as Receiving Parties of shares.  This is
achieved using the Messaging Layer Security (MLS) protocol (RFC 9420) as
a group management layer.  MLS is used for establishing and rotating a
shared group key across federated group members, as well as for
maintaining group state.  This gives not only a way of federating group
membership, but also a standardized way of distributing encryption keys
in a cryptographically secure way, so that files shared with a group can
optionally be encrypted and decrypted.  MLS usage in OCM acts as a
vehicle for group management that gives users optional encryption
capabilities for resources shared with federated groups.

--- middle

# Introduction

Open Cloud Mesh [OCM] currently supports sharing resources with
individual users across federated servers and with groups on a single
server.  This document specifies the mechanics of the `"community"`
share type, registered in the "OCM Share Types" registry by this
document, for the case where the Receiving Party is a federated group
of users (a community): a `"community"` share is then addressed to a
group identified by an OCM Address such as
`research-group@receiver.example.org` whose membership spans multiple
OCM servers, with group state managed through the MLS [RFC9420] epoch
mechanism.

This document further specifies how an MLS group can maintain the
membership of a Federation of OCM Servers itself, which is the
cryptographically guaranteed Directory Service model of [OCM]
({{servers-federation-groups}}).  The two uses of MLS share all of
their machinery and differ only in what a leaf of the group represents:
a user, or an OCM Server.

In many Enterprise File Sync and Share (EFSS) systems, which constitute
the vast majority of all OCM Servers, there is a tight coupling between
a client and a server, because the server offers a built-in web
interface as its primary client.  In addition to this, a sync client is
often offered as a way of syncing files between the EFSS system and the
user's devices.

In MLS, a client is defined as an agent that establishes shared
cryptographic state with other clients, defined by the cryptographic
keys it holds.  An EFSS server meets this definition directly.  For
deployments where the primary user interface is a web client, the OCM
Server fulfils the MLS client role server-side, holding key material on
behalf of its users, and the word "client" as used in this document
should not necessarily be taken to mean the user's file sync client.
Implementations that do provide a native client application SHOULD
perform cryptographic operations in the native client on the user's
devices, rather than on the server, because this provides stronger
isolation of key material from the server.  A user participating from
multiple native devices MUST do so using an MLS Virtual Client as
specified in [ietf-mls-virtual-clients], with the devices acting as
Emulator Clients.  In either case the same MLS client model applies.

Each user who is a member of a federated group has exactly one MLS leaf
node, enabling individual users to be added and removed independently.
The OCM Server can act as the MLS client on behalf of its users.  For
implementations where the primary interface is a web client, the OCM
Server holds and uses key material server-side.  Implementations with a
native client application SHOULD perform cryptographic operations in the
native client, with the server acting as a relay for MLS messages.

Throughout this document, actions described as being performed by an OCM
server are understood to be performed by that server in its capacity as
an MLS client, on behalf of one of its users.  The server holds no group
membership or cryptographic state independent of its users.

The group and its membership exist and evolve independently of any
sharing activity.  A user that wants to share a resource with a group
can do so without the need to know the current membership details of
that group.  The MLS Delivery Service role is distributed: proposals are
delivered to the home servers of all admins, the Group Owner Server
arbitrates Commits, and File Key (FK) distribution messages are sent
directly from sending servers to member servers, just like OCM share
notifications.  Group membership changes are managed entirely through
MLS group lifecycle operations.

Every group has one or more admins: users who administer the group.  The
user who creates a group is its first admin.  Adding a member, or
removing a member other than oneself, requires the approval of an admin,
placing a human in the loop for changes that grant or revoke access.
Any member can remove themselves from a group without admin approval,
though the Commit is still performed by an admin client.  All Commits
that advance the MLS epoch are constructed by the MLS clients of admins
and arbitrated by the Group Owner Server.

The group's OCM Address is a stable label.  It is minted under the
domain of the server where the group was created, which guarantees its
uniqueness, but it carries no routing semantics: all protocol messages
are routed using the OCM Addresses of individual members and admins,
never the group's.

Files shared with a group can optionally be encrypted with a per-file
key (FK), wrapped with the current group key.  The group key is derived
from the MLS epoch secret and rotates with every epoch transition.  On
every epoch transition the sending server re-wraps the FK under the new
group key and redistributes it, so that the current group key is always
sufficient to unwrap the current FK.  When a member is added to a group,
their MLS client receives the new group key and the re-wrapped FKs, and
can immediately decrypt all resources shared with the group.

When a member is removed from the group, sending servers MAY
additionally generate a new FK for subsequent transfers,
depending on their policy and the nature of the shared data.

# Terminology

The key words "MUST", "MUST NOT", "REQUIRED", "SHALL", "SHALL NOT",
"SHOULD", "SHOULD NOT", "RECOMMENDED", "NOT RECOMMENDED", "MAY", and
"OPTIONAL" in this document are to be interpreted as described in BCP 14
[RFC2119] [RFC8174] when, and only when, they appear in all capitals, as
shown here.

Unless stated otherwise, every base64 encoded value this document,
including MLS wire-format messages, KeyPackages, `group_id` values, and
wrapped keys, is encoded using base64url (the URL- and filename-safe
alphabet defined in [RFC4648], Section 5) with padding omitted.  A
decoder MUST accept such a value whether or not padding is present.

This document uses terminology from [OCM], [RFC9420],
[ietf-mls-extensions] and [ietf-mls-virtual-clients].  Additional
definitions:

- **Group** - A Receiving Party identified by an OCM Address whose
identifier resolves to a set of members spanning multiple OCM servers,
with group state managed through MLS.  The Group's OCM Address is a
stable label assigned at creation and MUST NOT change for the lifetime
of the Group; it carries no routing semantics.  In [RFC9420] a group is
defined as: "a logical collection of clients that share a common secret
value at any given time.  Its state is represented as a linear sequence
of epochs in which each epoch depends on its predecessor."
- **MLS Client** - As defined in [RFC9420]: an agent that establishes
shared cryptographic state with other clients, defined by the
cryptographic keys it holds.  In this protocol an OCM Server can fulfill
this role.
- **Virtual Client** and **Emulator Client** - As defined in
[ietf-mls-virtual-clients].  When a user participates from multiple
devices, the user's single leaf in the federated group represents a
Virtual Client and the devices are its Emulator Clients.  The federated
group is the Higher-level Group in that document.
- **Member Server** - An OCM server with one or more users who are
members of a given Group, acting as MLS client on their behalf.
- **Group Owner Server** - The server currently arbitrating Commits for
the Group: the home server of the first Admin in the admin set.
Initially this is the server at which the Group was created.
- **Admin** - A user who administers the Group membership.  The user who
creates a Group is its first Admin.  Only the MLS clients of Admins
(admin clients) construct Commits.  The admin set is part of the group
state ({{admin-set}}).
- **Admin Server** - The home server of an Admin.  Admin Servers
collectively queue proposals for the Group.
- **OCM Community Component** - The MLS application component
identified by the `ocm_community` Component ID
({{iana-considerations}}).  Its data in the GroupContext carries the
group's OCM Address and admin set ({{admin-set}}), and its component
secret is used to derive the Group Key.
- **Group Key** - A symmetric key derived from the current MLS epoch
through the component-separated safe exporter defined in
[ietf-mls-extensions], with the key length of the AEAD algorithm of the
group's cipher suite.  Rotates with every epoch transition.
- **File Key (FK)** - A random 32-byte symmetric key used to encrypt
a single shared resource.  Wrapped with the current Group Key and
distributed to Member Servers via MLS Application Messages.  Re-wrapped
under the new Group Key on every epoch transition ({{fk-rewrap}}).
Member Servers always store the most current wrapped FK for each
resource.
- **FK-rotation mode** - On member removal, the sending server
generates a new FK, uses it for subsequent transfers, and distributes
the new wrapped key.  Previously downloaded content cannot be revoked.
- **Key-reuse mode** - On member removal, the existing FK is kept and
only the standard re-wrap on epoch change ({{fk-rewrap}}) is performed,
without changing the content encryption key.  Appropriate only within
formally trusted federations.  Mode is not a binary choice; sending
servers can choose one mode for one epoch and another mode for another
epoch, depending on policy and other circumstances.
- **KeyPackage** - As defined in [RFC9420].  A signed object that
enables adding an MLS client to a group asynchronously.  KeyPackages
MUST be used only once, except for a designated last resort KeyPackage
([RFC9420] Section 16.8).
- **Federation** - As defined in [OCM]: a group of OCM Servers whose
administrators have established mutual trust, identified by a
`federationId` and published at the Directory Endpoint of its members.
- **Servers Federation group** - An MLS group whose members are the OCM
Servers of a Federation, with exactly one leaf per member server, used
to maintain that Federation's membership with cryptographic guarantees
({{servers-federation-groups}}).  Wherever this document says "Group"
without qualification it means a federated group of users, as defined
above, and never a Servers Federation group.
- **Federation Admin Server** - A member of a Servers Federation group
whose MLS client is entitled to construct Commits for that group: the
counterpart, for a Servers Federation group, of an Admin.
- **Federation Owner Server** - The member of a Servers Federation
group currently arbitrating its Commits: the first Federation Admin
Server in that group's admin set.

# MLS Roles in OCM

MLS is designed to operate with two supporting services: an
Authentication Service (AS) and a Delivery Service (DS) ([RFC9420]
Section 3; see also the MLS architecture [RFC9750]).  This section
describes how those roles are fulfilled by OCM.

## Authentication Service

The AS role is fulfilled by each user's home OCM server.  Credentials in
this protocol are MLS basic credentials ([RFC9420] Section 5.3) whose
identity field is the UTF-8 encoded OCM Address of the user.  Each user
has their own distinct signing key material so that individual users can
be identified and addressed independently within the MLS group, for
example to add or remove a specific user.  In web-client deployments the
signing key material is generated and held by the OCM Server on the
user's behalf.  In native client deployments with one device it is held
on that device.  With multiple devices, signing key material is managed
as specified for the Virtual Client in
[ietf-mls-virtual-clients], and the server's role is limited to
publishing the user's KeyPackages.

A basic credential carries no verifiable binding of its own; the binding
between a user's OCM Address and their signature key is attested by
authenticated delivery from the user's home server.  A KeyPackage
fetched over TLS from the `<endPoint>/mls/key-packages` endpoint of the
server named in the credential's OCM Address, with the response signed
using HTTP Signatures [RFC9421] verifying against the JWK Set [RFC7517]
advertised in the `jwksUri` field of that server's OCM Discovery
response, is considered validated with the AS.  The full validation
procedure, including how credentials introduced later in the life of a
group are validated, is specified in {{trust-and-authentication}}.

## Delivery Service

The DS role is distributed across the servers of the group rather than
centralised on a single server.  MLS places no constraints on how the DS
is arranged, as long as messages are delivered ([RFC9420] Section 3).

- Proposal delivery: `MLS_PROPOSAL` notifications are sent to the home
server of every admin ({{admins}}), derived from the admin set and the
OCM Addresses in the ratchet tree's leaf credentials.  Admin Servers
queue proposals, deduplicated by ProposalRef ([RFC9420] Section 5.2),
and make them available to their admin clients.
- Commit arbitration: the Group Owner Server, the home server of the
first admin in the admin set, accepts exactly one Commit per epoch from
an admin client and broadcasts it to all Member Servers.
- FK distribution: `MLS_APPLICATION` messages carrying wrapped file keys
are sent directly from the sending server to all current Member Servers,
exactly like OCM share notifications; credential updates are sent to a
single Member Server ({{credential-update}}).
- Group state retrieval: Admin Servers retain the public group state of
recent epochs and serve the ratchet tree to newly added Member Servers
and missed Commits to Member Servers that have fallen behind
({{group-state}}).

All MLS messages are delivered to the `<endPoint>/notifications`
endpoint of each recipient server, authenticated with HTTP Signatures
[RFC9421].

For a Virtual Client, the user's home server MUST deliver messages sent
to or by the Virtual Client to all of its Emulator Clients, as required
by [ietf-mls-virtual-clients] Section 5.1.

In a Servers Federation group ({{servers-federation-groups}}) the same
arrangement applies with the member servers themselves in the place of
the users' home servers: proposals go to every Federation Admin Server,
the Federation Owner Server arbitrates Commits, and there is no FK
distribution.

Commits are constructed and signed by admin clients, but only the Commit
accepted by the Group Owner Server takes effect; competing Commits for
the same epoch are discarded by their senders.  Designating a single
arbiter of Commits eliminates conflicting Commits for the same epoch
during normal operation, satisfying the sequencing requirement of
[RFC9420] Section 14; conflicting Commits can arise only during failover
and are then resolved deterministically ({{failover}}).  Per [RFC9420]
Section 14, generating a Commit does not modify the sender's state, so
an admin client whose Commit is rejected simply discards it and
constructs a new Commit on the new epoch.

OCM share notifications are sent directly from the sending server to
each Member Server.  Since sending servers must be group members, they
hold the current MLS ratchet tree after processing each `MLS_COMMIT`,
and can derive the current membership - specifically the OCM Address in
each leaf node's credential - to determine which Member Servers to
contact.  No proxying through the Group Owner Server is required for
OCM-level communication.

MLS is designed to protect confidentiality and integrity even against a
misbehaving DS.  No single server in this design carries the full DS
role, and no server holds key material by virtue of its DS duties; the
MLS security properties with respect to message confidentiality hold
regardless.

# How MLS is implemented over OCM

- **MLS for group key management only.** MLS establishes and rotates a
shared group key.  The only MLS application messages used in this
protocol carry wrapped file keys ({{key-distribution}}) and per-server
transport credential updates ({{credential-update}}).

- **Exactly one MLS leaf per user.** Each user who is a member of a
federated group has exactly one MLS leaf node, enabling individual users
to be added and removed independently.  In web-client deployments the
OCM Server manages that leaf on the user's behalf.  A user participating
from multiple native devices MUST represent those devices by a single
Virtual Client leaf, with the devices acting as Emulator Clients in
accordance with [ietf-mls-virtual-clients].  A leaf per device, the
Simple Multi-client model defined by that document, MUST NOT be used.
Adding or removing a device MUST use the emulation-group management
procedures in [ietf-mls-virtual-clients] Section 6, not an Add or
Remove in the federated group.

Transitioning from a single device to multiple devices is an
implementation detail that does not affect the protocol.  A native
client implementation is however RECOMMENDED to establish an emulation
group when enrolling the user's first device and represent the user as a
Virtual Client, even while that device is the only Emulator Client.

- **The OCM Server is a MLS client.** An OCM Server meets the MLS
definition of a client.  For web-client deployments this means key
material is held server-side.  For native client deployments
cryptographic operations SHOULD be performed in the native client.

- **Admins approve membership changes.** Every group has one or more
admins ({{admins}}).  Commits are constructed by admin clients and
arbitrated by the Group Owner Server.  Add proposals and Remove
proposals targeting another user require admin approval; any member may
remove themselves, and Update proposals are committed automatically.

- **Encryption is optional.** MLS group management is useful
independently of whether encryption is used.  A community share MAY be
unencrypted, in which case the `encryption` field is omitted from the
Share Creation and the MLS layer provides only group membership
management.

- **FK re-wrap on every epoch change.** After processing an `MLS_COMMIT`
for a group, a sending server MUST re-wrap the current FK of every
resource it shares with that group under the new Group Key and
distribute it via `MLS_APPLICATION` ({{fk-rewrap}}).  This maintains the
invariant that the current Group Key is always sufficient to unwrap the
current wrapped FK.

- **FK rotation on member removal.** On member removal, a sending server
SHOULD additionally rotate the FK for affected resources: generate a new
FK, use it for subsequent encrypted transfers, and distribute the new
wrapped FK to all groups that share those resources.  FK rotation may
also be triggered by other factors such as periodic key rotation policy
or suspected key compromise.  Member addition does not require FK
rotation; the standard re-wrap is sufficient.

- **Key-reuse mode as an alternative.** Where FK rotation on removal is
undesirable and where participating servers are mutually trusted
within a formal federation, a sending server MAY instead keep the
existing FK, relying on the standard per-epoch re-wrap alone.

- **Sending servers must have group members.** To share a resource with
a group, the sending server must have at least one user who is a member
of that group, allowing it to work out the members to share with, and to
be able to wrap the FK for encrypted shares.  This is by design, to
mitigate spam shares and other abusive behaviour.

- **OCM messages are still just OCM messages.** Proposals flow to the
servers of all admins, Commits are arbitrated by the Group Owner Server,
and FK distribution and OCM share notifications flow directly from the
sending server to each Member Server, derived from the sending server's
local view of group membership from the MLS ratchet tree.  No message is
proxied through a single central server.

- **Sending servers derive membership from the ratchet tree.** Since
sending servers must have group members, they process all `MLS_COMMIT`
messages and hold the current ratchet tree.  The OCM Address in each
leaf node's credential identifies the corresponding Member Server.  The
sending server uses this to determine which Member Servers to contact
directly for share notifications and FK distribution.

- **Push-based FK distribution.** Wrapped file keys are distributed via
`MLS_APPLICATION` directly from the sending server to all current Member
Servers, at share creation and after every epoch transition
({{fk-rewrap}}).  Member Servers always hold the current wrapped FK for
each resource and use their current Group Key to unwrap it at access
time.

- **Minimal protocol surface.** The `shareType: "community"` value
registered by this document is used,
with `shareWith` carrying the group's OCM Address.  A community share
is otherwise a standard OCM share, carrying every field REQUIRED by
[OCM] including the `protocol` object.  All new server-to-server
messages use the existing `/notifications` endpoint with new
`notificationType` values; KeyPackages and public group state are
retrieved through signed GET endpoints derived from `endPoint`.

# Discovery

A server signals support for community shares by including
`"community"` in the `shareTypes` array for a given resource type in
its OCM discovery document at `/.well-known/ocm`:

~~~ json
{
  "enabled": true,
  "apiVersion": "1.6.0",
  "endPoint": "https://cloud.example.org/ocm",
  "provider": "Example Cloud",
  "capabilities": ["notifications", "http-sig"],
  "jwksUri": "https://cloud.example.org/ocm/jwks",
  "resourceTypes": [
    {
      "name": "file",
      "shareTypes": ["user", "group", "community"],
      "protocols": {
        "webdav": "/webdav/",
        "webdav-receive": { "uri": "relative" }
      }
    }
  ]
}
~~~
{:#mls-discovery-example}

No additional discovery fields are introduced.  The notifications
endpoint is derived as `<endPoint>/notifications` per the base OCM
specification.  The KeyPackage endpoint is derived as
`<endPoint>/mls/key-packages`, and the group state endpoints as
`<endPoint>/mls/ratchet-tree` and `<endPoint>/mls/commits`
({{group-state}}).  For example, an `endPoint` of
`https://cloud.example.org/ocm` results in the KeyPackage endpoint
`https://cloud.example.org/ocm/mls/key-packages`.

A server that participates in a Servers Federation group
({{servers-federation-groups}}) additionally advertises the
`directoryEndPoint` field defined in [OCM], and publishes the
Federation's `mlsGroupId` in the directory document exposed there.
That field, and not a capability of its own, is what signals that the
server exposes a Federation membership.

A server that advertises `"community"` MUST be able to receive OCM
Notifications, since all MLS lifecycle messages are delivered as
notifications, and SHOULD include `"notifications"` in its
`capabilities` array.  It MUST also advertise the `"http-sig"`
capability and a `jwksUri`, since KeyPackage distribution and group
state retrieval require HTTP Message Signatures in both directions.

# KeyPackage Distribution

Each OCM Server acting as an MLS client generates and maintains
KeyPackages for its users and exposes them at:

~~~
GET <endPoint>/mls/key-packages
~~~

The request MUST carry `senderDomain`, the requesting server's OCM
Server Address (host and optional port), and exactly one selector:

- `userId`, the full OCM Address of the user whose KeyPackage is
requested; or
- `serverId`, the absolute URL of the OCM Server whose KeyPackage is
requested ({{server-key-packages}}).

The request MAY include `cipherSuite`, the name of an MLS cipher suite
from {{pq-cipher-suites}} or [RFC9420].  When present, the server MUST
return only KeyPackages for that suite.  If the suite is unsupported
or no KeyPackage for it is available, the server MUST respond with
HTTP 406 without consuming a KeyPackage.  The requester MUST verify
the suite in every returned KeyPackage before using it.

Response:

~~~ json
{
  "userId": "alice@cloud.example.org",
  "keyPackages": [
    {
      "mediaType": "message/mls",
      "encoding": "base64url",
      "content": "<base64url-encoded MLS KeyPackage>"
    }
  ]
}
~~~
{:#mls-key-package-response-example}

## Request authentication

Requests to this endpoint MUST be signed using HTTP Message Signatures
[RFC9421] according to the signing requirements in [OCM].  The
`senderDomain` value is an untrusted key-selection hint until the
signature has been verified.  The receiving server MUST perform OCM
Discovery for `senderDomain`, retrieve the JWK Set from the discovered
`jwksUri`, and select the JWK whose `kid` exactly equals the `keyid`
signature parameter.  It MUST then verify the request signature with
that JWK.  The `keyid` value is opaque and MUST NOT be parsed to derive
`senderDomain` or a JWK Set location.

The signature MUST cover `@method` and `@target-uri`, which binds all
query parameters to the signature.  In addition to the signature
parameters required by [OCM], it MUST contain a `nonce` parameter that
is unique for the requesting server.  A receiving server MUST reject a
request if it has previously accepted the same `(senderDomain, keyid,
nonce)` tuple within its signature freshness window.  It MUST perform
signature verification, replay detection, and rate limiting before
delivering or consuming a KeyPackage.  It responds with HTTP 401 and
the authentication challenge defined in [OCM] if the signature is
missing, invalid or replayed.

To request a post-quantum-signed response, the requester MUST send
`Accept-Signature` [RFC9421] with `alg` set to a registered
post-quantum HTTP signature algorithm (see [OCM]) and MUST cover
`"accept-signature"` in its request signature.  The requested
signature MUST cover the response components listed below and
include `created` and `tag="ocm"`.  For example:

~~~
Accept-Signature: pq=("@status" "content-type" "content-digest" \
  "@method";req "@target-uri";req "signature-input";req \
  "accept-signature";req);alg="ml-dsa-65";created;tag="ocm"
~~~

The responder MUST respond with HTTP 406 if it cannot fulfill the
requested signature.  The requester MUST verify that the response
fulfills the requested signature and algorithm before using a
KeyPackage.

A receiving server MAY apply local policies and access controls to the
verified `senderDomain` and MAY refuse to serve KeyPackages to a
requester that those policies do not permit.

## Response authentication

A successful KeyPackage response MUST be signed by the selected user's
home OCM Server, or the selected server, using HTTP Message Signatures
[RFC9421].  The response signature MUST cover at least:

- `"@status"`
- `"content-type"`
- `"content-digest"`
- `"@method";req`
- `"@target-uri";req`
- `"signature-input";req`

When the request includes `Accept-Signature`, the response signature
MUST also cover `"accept-signature";req`.

The response signature parameters MUST include `created`, `keyid`, and
`tag="ocm"`.  Covering the request's `Signature-Input` field binds the
response to the request nonce and prevents a response for one request
from being replayed as the response to another.  The requester MUST
resolve the response key through the `jwksUri` advertised by that
server, select the JWK whose `kid` exactly equals `keyid`,
and verify the response signature before using a KeyPackage.  The
response `keyid` is opaque and MUST NOT be used to identify the
responding server.
When requesting KeyPackages for a group requiring `pq-mls`
({{pq-cipher-suites}}), the requester MUST request a post-quantum
response signature and MUST reject a classical-signed response, even
if the signer also publishes a post-quantum key.

When a KeyPackage response uses a post-quantum HTTP Message Signature,
its signed `Content-Digest` MUST include `sha-512`.  The requester
MUST verify that digest against the response body.  KeyPackage
signatures and cipher suites MUST be checked separately from the
response signature.

In native client deployments, the user's device generates KeyPackages
and publishes them to the home server, which exposes them at the same
endpoint without interpreting them.  For a user with multiple devices,
the Emulator Clients MUST create and coordinate the Virtual Client's
KeyPackages as specified in [ietf-mls-virtual-clients] Section 5.5.1
before publishing them to the home server.

Each KeyPackage contains an MLS Credential identifying the user by their
OCM Address, signed by the user's own signing key pair.  Users who
require stronger isolation of key material from their server should use
a native client implementation.

KeyPackages MUST be one-time use, with the exception of a designated
"last resort" KeyPackage ([RFC9420] Section 16.8).  The server MUST
remove a KeyPackage after it has been delivered.  Servers SHOULD
pre-generate multiple KeyPackages per user to support concurrent group
additions, MAY designate a last resort KeyPackage per user to be
returned when all single-use KeyPackages are exhausted, and SHOULD
rate-limit KeyPackage requests, so that an attacker cannot block a
user's addition to groups by exhausting their KeyPackages.  KeyPackages
carry a leaf node lifetime, and applications MUST define a maximum total
lifetime they accept ([RFC9420] Section 7.2).

Servers participating in a `pq-mls` group MUST publish user and
server KeyPackages for the mandatory post-quantum suite in
{{pq-cipher-suites}} and for the group's chosen suite.  An admin MUST
request the chosen suite, select a fresh KeyPackage for it, and verify
its signature, credential identity, and suite before adding the leaf.
A last resort KeyPackage for a classical suite MUST NOT be substituted
when PQ KeyPackages are exhausted.

The `userId` fields defined in this document carry the user's full OCM
Address, not the bare identifier that [OCM] calls `userID`; the full
address is required because these messages routinely cross server
boundaries.

## KeyPackages for OCM Servers {#server-key-packages}

In a Servers Federation group ({{servers-federation-groups}}) the MLS
client is the OCM Server itself, and its credential identifies the
server rather than one of its users.  A server that participates in
such groups MUST expose KeyPackages for its own client at the same
endpoint, selected by `serverId` instead of `userId`:

~~~
GET <endPoint>/mls/key-packages?serverId={serverUrl}
~~~

Response:

~~~ json
{
  "serverId": "https://cloud.example.org",
  "keyPackages": [
    {
      "mediaType": "message/mls",
      "encoding": "base64url",
      "content": "<base64url-encoded MLS KeyPackage>"
    }
  ]
}
~~~
{: #mls-server-key-package-response-example}

The `serverId` value is the absolute URL of the OCM Server in the
format [OCM] specifies for the `url` field of a directory document, and
MUST equal the identity carried in the credential of every KeyPackage
returned.  A server MUST reject a request whose `serverId` does not
identify itself.  All other rules of this section apply unchanged: the
request MUST be signed, KeyPackages MUST be one-time use except for a
designated last resort KeyPackage, and the server MUST remove a
KeyPackage once delivered.  A request MUST carry exactly one of
`userId` and `serverId`.

# Group State Retrieval {#group-state}

Admin Servers track the public state of every group their admins
administer, as every server that routes or arbitrates handshake
messages does ({{mls-notification-types}}).  They serve two things a
Member Server may lack: the ratchet tree that a newly added Member
Server needs to process its Welcome, and Commits that a Member Server
has missed.

An Admin Server MUST retain the ratchet tree of each epoch, and the
Commit sent in that epoch together with the proposals it covers by
reference, for at least the group's update deadline
({{leaf-key-updates}}) after the end of the epoch.

Requests to both endpoints carry the REQUIRED query parameters
`mlsGroupId`, the base64url-encoded MLS `group_id`, and `senderDomain`,
the requesting server's OCM Server Address, and are authenticated like
requests to the KeyPackage endpoint ({{request-authentication}}).
Responses are signed exactly like KeyPackage responses
({{response-authentication}}), with the response key resolved through
the `jwksUri` of the server the request was addressed to.  A server
MUST serve a request only if the verified `senderDomain` matches a leaf
credential's complete server address in that epoch: the server part of
an OCM Address, or the host and optional port of a server URL, compared
as defined in [OCM].  Otherwise, and when it does not retain
that epoch, it MUST respond with 404 Not Found, so that neither the
existence of a group nor its membership is disclosed to other servers.

## Ratchet Tree

~~~
GET <endPoint>/mls/ratchet-tree
~~~

The additional REQUIRED query parameter `epoch` is the decimal number
of the epoch whose ratchet tree is requested.

Response:

~~~ json
{
  "mlsGroupId": "<base64url MLS group ID>",
  "epoch": 42,
  "ratchetTree": {
    "encoding": "base64url",
    "content": "<base64url ratchet_tree>"
  }
}
~~~
{: #mls-ratchet-tree-response-example}

`content` is the TLS serialisation of the `ratchet_tree` value defined
in [RFC9420] Section 12.4.3.3, that is, the `extension_data` that a
`ratchet_tree` extension would carry.

A Member Server that receives an `MLS_WELCOME`
({{mls-notification-types}}) decrypts the GroupInfo, which does not
require the tree, reads `group_id` and `epoch` from its GroupContext,
requests the tree of that epoch from the server named in the
notification's `senderDomain`, and then processes the Welcome as
specified in [RFC9420] Section 12.4.3.1, which verifies the tree
against the `tree_hash` in the GroupInfo.  If that server does not
respond, the Member Server MAY request the tree from any other Admin
Server, derived from the admin set ({{admin-set}}) in the same
GroupContext.  In native client deployments the home server performs
the request and relays the tree to the client; the client's
verification against `tree_hash` does not depend on the channel.  A
Member Server that cannot obtain the tree recovers through the rejoin
procedure ({{rejoin}}), since its users already hold leaves in the
group.

## Commits

~~~
GET <endPoint>/mls/commits
~~~

The additional REQUIRED query parameter `from` is the decimal number of
the epoch in which the first requested Commit was sent, that is, the
requester's current epoch.

Response:

~~~ json
{
  "mlsGroupId": "<base64url MLS group ID>",
  "commits": [
    {
      "epoch": 42,
      "proposals": [
        "<base64url MLS PublicMessage carrying a Proposal>"
      ],
      "content": "<base64url MLS PublicMessage carrying the Commit>"
    }
  ]
}
~~~
{: #mls-commits-response-example}

Each entry carries one Commit exactly as it was broadcast in
`MLS_COMMIT` ({{mls-notification-types}}): `epoch` is the epoch in
which the Commit was sent, `content` is the Commit, and `proposals`
carries the proposals it covers by reference, under the same rules as
in the notification.  Entries are in increasing epoch order, starting
at `from`, without gaps.  The sequence ends at the latest Commit the
server holds or at the Commit that removes the requester's last leaf,
whichever comes first.  A server MAY stop after any entry, for example
to bound the response size; the requester repeats the request from the
epoch following the last entry.  An empty `commits` array means that
no Commit has been sent in epoch `from`, that is, the requester is
current.

A Member Server that receives an `MLS_COMMIT` for an epoch later than
the next expected one obtains the missing Commits from any Admin
Server through this endpoint and processes them in epoch order before
the Commit that revealed the gap.  Retrieved Commits are verified
exactly like broadcast ones ({{admins}}).  If no Admin Server retains
the missing epochs, the Member Server has drifted and recovers through
the rejoin procedure ({{rejoin}}).

# Group Lifecycle

The group lifecycle is independent of the Invite flow, token exchange
and sharing procedures defined in [OCM].  Members are added and removed
through MLS group operations conveyed via the `/notifications` endpoint.

## Group Creation

The creating server creates an MLS group on behalf of one of its users
and initialises leaf nodes for each of its users who are initial
members.  The creating user becomes the group's first admin
({{admins}}), making the creating server the initial Group Owner Server.
No notifications are required for this step.  The group becomes
addressable at its OCM Address immediately upon creation.

The group's OCM Address is minted under the creating server's domain,
which guarantees its uniqueness, and MUST NOT change for the lifetime of
the group.  It is a label only: no protocol message is routed based on
it, and it remains valid even after the Group Owner Server role has
moved to another server.  The MLS `group_id` SHOULD be a fresh random
value, as recommended by [RFC9420] Section 11.

The creator selects the group's MLS cipher suite based on the
capabilities advertised in the prospective members' KeyPackages
([RFC9420] Section 11) and the requirements it sets in the OCM
Community Component ({{admin-set}}).  These requirements are independent
of the creating server's Discovery criteria.  Before creating a
`pq-mls` group, the creator MUST verify its own and every initial
Member Server's support as specified in {{pq-cipher-suites}}.
Implementations of this document MUST support
the mandatory-to-implement MLS cipher suite
MLS_128_DHKEMX25519_AES128GCM_SHA256_Ed25519 ([RFC9420] Section 17.1).

## Post-Quantum MLS Cipher Suites {#pq-cipher-suites}

The following MLS cipher suites from [ietf-mls-pq-ciphersuites] use
Key Encapsulation Mechanisms (KEMs) defined in [ietf-hpke-pq]:

[RFC Editor: The cipher suite identifiers below are provisional until
registered in the MLS Cipher Suites registry.  Verify the assignments
before publication.]

- PQ confidentiality with a classical signature:
  `MLS_128_MLKEM768X25519_AES256GCM_SHA384_Ed25519`.
- Hybrid PQ confidentiality and PQ authentication:
  `MLS_128_MLKEM768X25519_CHACHA20POLY1305_SHA384_MLDSA44`.
- Pure PQ KEM and signature:
  `MLS_192_MLKEM768_AES256GCM_SHA384_MLDSA65`.
- Larger pure PQ KEM and signature:
  `MLS_192_MLKEM1024_AES256GCM_SHA384_MLDSA87`.

`pq-mls` is an OCM Community Component `requirements` identifier
({{admin-set}}).  A group is PQ-required when its authenticated
requirements contain `pq-mls`.  It requires a post-quantum KEM and
signature in the group's MLS cipher suite and the Member Server
capabilities specified below.  It is independent of Discovery's
`must-use-pqc` criterion for OCM HTTP Message Signatures [OCM].

Implementations supporting `pq-mls` MUST implement
`MLS_128_MLKEM768X25519_CHACHA20POLY1305_SHA384_MLDSA44` and MUST
support `ML-DSA-65` for signing and verifying OCM HTTP Message
Signatures with `ml-dsa-65` [OCM].  The other suites listed above are
OPTIONAL.  The suite with Ed25519 protects confidentiality against
harvest-now-decrypt-later attacks but not authentication against an
active quantum-capable attacker; it does not satisfy `pq-mls`.  Hybrid
KEMs qualify.  An OCM Server joining such a group MUST publish an
`ML-DSA-65` signing key in its JWKS ([OCM] Keys and Algorithms),
support the group's MLS cipher suite, and provide a KeyPackage for
that suite in a post-quantum-signed response
({{keypackage-distribution}}).  An admin client MUST verify these
capabilities before adding the server's first member; it MUST verify
the selected suite and KeyPackages for every member it adds.
The Group Owner Server and Member Servers processing the Add MUST
verify that the new server publishes an `ML-DSA-65` signing key in
its JWKS and that the KeyPackage uses the group's suite.
Implementations retain the [RFC9420] mandatory-to-implement suite
for use with communities that do not require PQC.

## Member Invitations (RECOMMENDED) {#member-invitations}

Before requesting a KeyPackage to add a new user to a federated group,
the Admin Server SHOULD obtain the user's consent by sending an
`MLS_INVITE` notification to the user's home server
({{mls-notification-types}}).

Once it sends an invitation, the Admin Server MUST NOT request a
KeyPackage for that addition or initiate an Add proposal until it
receives a matching `MLS_INVITE_RESPONSE` with `accepted` set to
`true` ({{security-considerations}}).  HTTP 201 confirms delivery
only.  Silence does not constitute consent.

Acceptance applies only to the proposed group and role.  It does not
imply acceptance of any Share addressed to the group.  The usual
requirements for KeyPackage retrieval ({{keypackage-distribution}}),
admin approval ({{admins}}) and the MLS Add procedure apply.  Rejoining
({{rejoin}}) and reinitialisation ({{reinit}}) preserve membership
and do not require invitations.

## Group Admins {#admins}

Every group has a set of admins: users who administer the group
membership.  The user who creates the group is its first admin, and an
admin MAY appoint further admins.  Admins are ordinary group members and
MAY be homed on any Member Server.  An admin's MLS clients are referred
to as admin clients.

Commits MUST be constructed and signed by admin clients.  This is an
application-level policy on top of MLS, as anticipated by [RFC9420]
Section 16.11, and it is enforced at two points.  First, the Group Owner
Server MUST reject Commits submitted by any other client.  Second, every
Member Server processing an `MLS_COMMIT` MUST verify that the Commit is
signed by an admin client: a Commit is signed by the leaf indicated in
its sender field ([RFC9420] Section 6.1), and the credential at that
leaf, in the ratchet tree of the epoch in which the Commit was created,
must identify a user listed in `admins` ({{admin-set}}) as of that same
epoch.  A Commit that fails this check MUST be rejected, regardless of
which server broadcast it.  Because the admin set is part of the
GroupContext, every member performs this check locally; acceptance of a
Commit does not rely on trusting the Group Owner Server.

Proposals are handled according to the following policy:

- An Add proposal, or a Remove proposal targeting a leaf that does not
belong to the proposing user, MUST be explicitly approved by an admin
before an admin client commits it, unless both are part of a rejoin pair
as described below.  This places a human in the loop for changes that
grant or revoke another party's access.
- A Remove proposal targeting a leaf that belongs to the proposing user
(self-removal) does not require admin approval.  Any member MAY leave a
group at any time, and admin clients SHOULD commit self-removal
proposals automatically.
- A rejoin pair - a Remove of a leaf together with an Add of a fresh
KeyPackage whose credential carries the same OCM Address as the removed
leaf's credential ({{rejoin}}) - is identity-preserving and grants no
new party access.  It does not require explicit admin approval, and
admin clients SHOULD commit rejoin pairs automatically.
- Update proposals do not require admin approval, and admin clients
SHOULD commit pending Update proposals automatically whenever they are
online.

The group MUST have at least one admin at all times.  A proposal that
would remove the last admin, including a self-removal, MUST be rejected
by the Group Owner Server until another admin has been appointed.

Removing an admin from the group and removing an admin from the admin
set are distinct operations; when an admin's membership ends, a single
Commit combines them ({{admin-set}}).  An admin MAY instead resign from
the admin set while remaining a member: this is an `AppDataUpdate`
proposal only, and the resigning admin's own client MAY commit it.
Removing an admin's membership is constrained by MLS: a Commit that
removes its own committer is invalid ([RFC9420] Section 12.2).  A Commit
that removes an admin's single leaf is therefore necessarily committed
by an admin client of a different admin.

### Group OCM Address and Admin Set {#admin-set}

The group's OCM Address and the admin set are application state carried
by the OCM Community Component.  The component data is stored in
the `app_data_dictionary` GroupContext extension defined by
[ietf-mls-extensions]:

~~~
struct {
  opaque ocm_address<V>;
} Admin;

struct {
  opaque identifier<V>;
} GroupRequirement;

struct {
  opaque group_ocm_address<V>;
  Admin admins<V>;
  GroupRequirement requirements<V>;
} OCMCommunity;
~~~

All addresses are UTF-8 encoded OCM Addresses.  The `group_ocm_address`
field carries the group's OCM Address and MUST NOT change for the
lifetime of the group.

The `requirements` vector contains unique UTF-8 identifiers for the
group's algorithm requirements.  An empty vector imposes no additional
algorithm requirements.  `pq-mls` is defined in {{pq-cipher-suites}};
an implementation MUST reject a group with an unsupported requirement.
The requirements are authenticated as part of the GroupContext and
remain in force when the Group Owner Server changes.  An
`AppDataUpdate` MUST NOT change them; changes use ReInit ({{reinit}}).
The Group Owner Server and Member Servers MUST reject a Commit that
changes `requirements` outside ReInit.

The `admins` list is ordered by appointment: a newly appointed admin is
appended at the end, a departing admin is deleted by the same Commit
that ends their membership or admin role (see below), and the list MUST
NOT otherwise be reordered.  The home server of the first admin in the
list is the current Group Owner Server.  Succession is therefore
automatic: when the first admin leaves the group or resigns as admin,
the home server of the next admin in the list becomes the Group Owner
Server.  For example, if alice on server1 creates the group and appoints
bob on server2 and then charlie on server3, the list is (alice, bob,
charlie) and server1 is the Group Owner Server; after bob leaves it is
(alice, charlie); after alice then leaves it is (charlie,) and server3
is the Group Owner Server.

An admin client is any MLS client whose leaf credential identifies a
user listed in `admins`.  Because the component data is part of the
GroupContext, it is agreed upon by all members through the MLS key
schedule, every member can verify which clients are entitled to
construct Commits and which server arbitrates them, and new members
learn the group's OCM Address and admin set from the GroupInfo in their
Welcome.

Changes to the admin set are made with an `AppDataUpdate` proposal
([ietf-mls-extensions]) for the OCM Community Component.  The
proposal's `update` field carries the complete new encoded
`OCMCommunity` value.  A Commit MUST NOT contain more than one such
proposal.  The proposal MUST be explicitly approved by an admin, MUST
be committed by an admin client, and MUST NOT change
`group_ocm_address` or `requirements`.

The admin set and the group membership are coupled: an entry in `admins`
is only meaningful while that admin's leaf is in the ratchet tree.  A
Commit that removes an admin's leaf MUST therefore also include a
corresponding `AppDataUpdate` proposal deleting that admin from
`admins`, and the Group Owner Server and all Member Servers MUST reject
a Commit that would leave an entry in `admins` with no corresponding
leaf in the tree.  (A rejoin pair ({{rejoin}}) that replaces an admin's
leaf does not trigger this rule, since the admin retains a leaf after
the Commit.)  An `AppDataUpdate` proposal whose only change to the
admin set is deleting admins whose leaves are removed in the same
Commit requires no separate admin approval; it follows the approval
status of the Remove proposals it accompanies, so that the self-removal
of an admin can still be committed automatically.

Every LeafNode in a KeyPackage used with this protocol MUST advertise
support for the `app_data_dictionary` extension in
`capabilities.extensions`, support for the `app_data_update` proposal in
`capabilities.proposals`, and support for the OCM Community
Component in the `app_components` component defined by
[ietf-mls-extensions].  The GroupContext MUST require
`app_data_dictionary` and `app_data_update` through the
`required_capabilities` extension, require the OCM Community
Component through its `app_components` component, and contain the
encoded `OCMCommunity` value as that component's data.

## Group Owner Server Failover {#failover}

The Group Owner Server can become unavailable, leaving the group without
an arbiter and therefore unable to advance its epoch.  Leaf staleness
({{leaf-key-updates}}) anchors the failover trigger: the absence of
committed Updates from a leaf is part of the group state that all
members observe identically.  The other trigger condition, the absence
of broadcast Commits, is necessarily observer-dependent - a server that
missed a broadcast cannot distinguish silence from loss - which is why
divergent failover decisions are tolerated and resolved
deterministically in step 3 below.

In addition to the update deadline, groups MUST define a takeover time
T.  T MUST be longer than the update deadline, so that the staleness of
the first admin's leaf is observable before takeover is permitted.
Failover proceeds as follows:

1.  Trigger: no `MLS_COMMIT` has been broadcast for time T, and the
    first admin's leaf is stale.
2.  Takeover: the home server of the next admin in the admin set MAY
    begin arbitrating Commits.  The first Commit it arbitrates SHOULD
    cover a Remove proposal evicting the stale first admin's leaf,
    together with the `AppDataUpdate` proposal deleting that
    admin from the admin set as required by {{admin-set}}, constructed
    by one of its own admin clients.  This makes the takeover permanent
    through the normal succession rule.
3.  Conflict resolution: if a Member Server receives two different
    Commits for the same epoch from two arbiters, it MUST process the
    one arbitrated by the server of the admin listed earlier in the
    admin set and discard the other.
4.  Hold-back: a Member Server that has observed the trigger conditions
    of step 1 SHOULD retain the previous epoch's group state when
    processing a Commit, so that it can revert and reprocess the
    winning Commit if conflict resolution later discards the one it
    processed first. Retained state MUST be deleted after a bounded
    time, per [RFC9420] Section 14; the security trade-off is discussed
    in Security Considerations.
5.  Rejoin: a Member Server that processed a discarded Commit and no
    longer holds the state needed to reprocess the winning Commit has
    drifted from the group.  It recovers through the rejoin procedure
    ({{rejoin}}).  Wrapped FKs are re-wrapped and redistributed by
    their sending servers in the new epoch as usual ({{fk-rewrap}}).

Since an unavailable arbiter only pauses membership changes, while
sharing, resource access, and FK distribution continue to operate, the
takeover time T MAY be generous, for example several hours.  Loose time
synchronisation between servers is sufficient and is already assumed by
MLS for leaf node lifetimes ([RFC9420] Section 7.2).

## MLS Notification Types {#mls-notification-types}

All MLS group lifecycle messages are sent as OCM Notifications to
`<endPoint>/notifications` using HTTP POST with `Content-Type:
application/json` and HTTP Signatures [RFC9421].

Proposals and Commits MUST be encoded as PublicMessage objects
([RFC9420] Section 6.2), and Application Messages as PrivateMessage
objects ([RFC9420] Section 6.3).  Handshake messages are sent in the
clear at the MLS layer because the servers that route and arbitrate them
are required to track the public group state, i.e the ratchet tree and
GroupContext, in order to derive membership for share routing, resolve
shares to local users, and verify that Commits are signed by admin
clients; in native client deployments those servers do not hold the
group's secrets.  A recipient that holds the group's secrets MUST verify
the membership_tag on a PublicMessage ([RFC9420] Section 6.2); a server
relaying or arbitrating without group secrets verifies what it can,
namely the signature against the sender's leaf in its copy of the
ratchet tree and the policy checks of {{admins}}.  The confidentiality
trade-off relative to encrypted handshake messages is discussed in
Security Considerations.

The notification types defined in this document are group-scoped rather
than share-scoped.  In accordance with [OCM], their payloads omit the
`providerId` field, and set exactly one of `shareType` or
`resourceType`, depending on the kind of group, as detailed below.  The
`notification` object is REQUIRED and carries all MLS-specific
parameters.  The `mlsGroupId` field carries the base64url-encoded MLS
`group_id`.  When a notification carries an MLS message, `mlsGroupId`
is an advisory routing hint.  The `group_id` inside the MLS message is
authoritative, and a mismatch MUST be treated as an error.
At the OCM layer, Communities are identified by their OCM
Address: in particular, the `groupId` field of the application data
carried inside `MLS_APPLICATION` messages ({{key-distribution}},
{{credential-update}}) is the group's OCM Address, never the MLS
`group_id`.

`MLS_INVITE` and `MLS_INVITE_RESPONSE` apply only to federated groups
of users.  Both kinds of group use the other notification types.
A recipient distinguishes the two kinds of group by the `shareType` or
`resourceType` field and by the object of the same name in the
`notification` object: for a federated group of users, `shareType` is
`"community"`, `resourceType` is omitted, and the
`notification.community` object is used; for a Servers Federation group
({{servers-federation-groups}}), `resourceType` is `"federation"`,
`shareType` is omitted, and the `notification.federation` object
carries a `federationId` field, and a `serverUrl` field wherever the
federated-group form carries `userId`, consistently with the Federation
Membership notifications of [OCM].  A recipient MUST reject a
notification that carries both a `community` and a `federation` object,
both a `shareType` and a `resourceType`, or an object that does not
match its `shareType` or `resourceType`, and MUST similarly reject one
that carries both `userId` and `serverUrl`.

The `notification.community` object MUST contain `mlsGroupId` and
the fields below, with the server-Federation substitutions above for
`notification.federation`.

| Notification type | Required fields besides `mlsGroupId` |
| --- | --- |
| `MLS_INVITE` | `inviteId, userId, inviter, groupOcmAddress, role` |
| `MLS_INVITE_RESPONSE` | `inviteId`, `userId`, `accepted` |
| `MLS_WELCOME` | `userId`, `content` |
| `MLS_PROPOSAL` | `content` |
| `MLS_COMMIT` | `content` |
| `MLS_APPLICATION` | `content` |
| `MLS_REJOIN` | `keyPackages` |

Each `keyPackages` entry MUST contain the matching `userId` or
`serverUrl` and the fields required by the KeyPackage endpoint.  The
`MLS_COMMIT` field `proposals` remains conditional as specified below.

Since `MLS_PROPOSAL` is delivered only to Admin Servers and never
broadcast to other Member Servers, Member Servers never observe pending
proposals.  Proposals covered by a Commit are instead redistributed
together with that Commit, as described under `MLS_COMMIT` below.  Admin
clients, as the only committers ({{admins}}), MUST satisfy all
considerations of [RFC9420] Section 12.4.

### MLS_INVITE

The Admin Server sends this notification on behalf of the inviting
admin.  The fields `inviter`, `userId` and `groupOcmAddress` carry the
OCM Addresses of the admin, the invited user and the group,
respectively.  The proposed `role` is either `"member"` or `"admin"`.
The `inviteId` is a non-empty, opaque string identifying this
invitation ({{security-considerations}}).  Both `MLS_INVITE` and
`MLS_INVITE_RESPONSE` MUST omit `content` and `keyPackages`.

~~~ json
{
  "notificationType": "MLS_INVITE",
  "senderDomain": "cloud.example.org",
  "shareType": "community",
  "notification": {
    "community": {
      "mlsGroupId": "vZRgndk_lcmjF7f33fIk3w",
      "inviteId": "tW_zTGQXmD6fxWhB7N0HPg",
      "userId": "bob@othercloud.example.org",
      "inviter": "alice@cloud.example.org",
      "groupOcmAddress": "research@cloud.example.org",
      "role": "member"
    }
  }
}
~~~
{:#mls-invite-example}

The receiving server MUST verify that `inviter` belongs to the
authenticated `senderDomain` and that `userId` identifies a local user.
It MUST present the inviter, group and proposed role to that user and
ask whether to join.  Retransmissions with the same authenticated
`senderDomain` and `inviteId` identify a single invitation.

### MLS_INVITE_RESPONSE

When the invited user responds, their home server MUST send this
notification to the authenticated `senderDomain` of the invitation.
It MUST copy `inviteId`, `mlsGroupId` and `userId` unchanged from the
invitation.  It MUST set the boolean `accepted` to `true` only if the
user explicitly accepts the invitation and to `false` if they decline.

~~~ json
{
  "notificationType": "MLS_INVITE_RESPONSE",
  "senderDomain": "othercloud.example.org",
  "shareType": "community",
  "notification": {
    "community": {
      "mlsGroupId": "vZRgndk_lcmjF7f33fIk3w",
      "inviteId": "tW_zTGQXmD6fxWhB7N0HPg",
      "userId": "bob@othercloud.example.org",
      "accepted": true
    }
  }
}
~~~
{:#mls-invite-response-example}

### MLS_WELCOME

Sent to a Member Server when one of its users is added to the group.
The Welcome is constructed by the admin client that created the
corresponding Commit ([RFC9420] Section 12.4.3.1) and delivered by that
admin's home server directly to the added user's server, after the Group
Owner Server has accepted the Commit.  Delivers the MLS Welcome message
for the added user, enabling the receiving MLS client to initialise its
state and derive the current Group Key.  A single `MLS_COMMIT` covering
multiple Add proposals will result in one `MLS_WELCOME` notification per
added user.

~~~ json
{
  "notificationType": "MLS_WELCOME",
  "senderDomain": "othercloud.example.org",
  "shareType": "community",
  "notification": {
    "community": {
      "mlsGroupId": "<base64url MLS group ID>",
      "userId": "bob@othercloud.example.org",
      "content": "<base64url MLS Welcome wire format>"
    }
  }
}
~~~
{:#mls-welcome-example}

The Welcome message MUST NOT include a `ratchet_tree` extension.  The
receiving Member Server obtains the ratchet tree of the Welcome's epoch
from the sending server ({{group-state}}) and MUST do so before
processing the Welcome ([RFC9420] Section 12.4.3.1); the `tree_hash` in
the GroupInfo guarantees the integrity of the tree so obtained
([RFC9420] Section 12.4.3.3).  Member Servers depend on holding the
current ratchet tree, both to derive the group membership and to
process subsequent Commits.  Keeping the tree out of the Welcome keeps
the size of the notification independent of the size of the group.

A Member Server processing a Welcome learns the group's OCM Address from
the OCM Community Component data in the GroupContext ({{admin-set}}).
It MUST reject a Welcome whose `group_ocm_address` is already bound to
a different MLS `group_id`, unless the Welcome reinitialises the group
as described in {{reinit}}.  This keeps the local wrapped FK store,
keyed by `(resourceId, groupId)`, unambiguous.

### MLS_PROPOSAL

Sent by a Member Server to the home server of every admin to propose a
group change (for example Add, Remove, Update, AppDataUpdate,
GroupContextExtensions, or ReInit) on behalf of one of its users.  This
notification is NOT broadcast to other Member Servers.  Each Admin
Server queues received proposals, deduplicated by ProposalRef
([RFC9420] Section 5.2), for handling by its admin clients according to
the policy in {{admins}}.  Sending the proposal to all Admin Servers
removes the dependency on any single server being available and lets
whichever admin is online next act on it.

~~~ json
{
  "notificationType": "MLS_PROPOSAL",
  "senderDomain": "cloud.example.org",
  "shareType": "community",
  "notification": {
    "community": {
      "mlsGroupId": "<base64url MLS group ID>",
      "content": "<base64url MLS PublicMessage carrying the Proposal>"
    }
  }
}
~~~
{:#mls-proposal-example}

### MLS_COMMIT

Constructed and signed by an admin client ({{admins}}) and submitted to
the Group Owner Server, which accepts at most one Commit per epoch, MUST
reject Commits submitted by non-admin clients, and broadcasts the
accepted Commit to all Member Servers to advance the group epoch.  An
admin client whose Commit is rejected discards it and MAY construct a
new Commit on the resulting epoch ([RFC9420] Section 14).  A Member
Server receiving a broadcast `MLS_COMMIT` MUST verify that the Commit is
signed by an admin client before processing it, as specified in
{{admins}}, and MUST reject it otherwise, regardless of which server
broadcast it.  Commits are ordered by the MLS epoch itself: each Commit
advances the epoch by exactly one, so Member Servers MUST process
Commits in epoch order, and a Commit arriving for an epoch later than
the next expected one indicates one or more missed Commits, which the
Member Server retrieves from an Admin Server ({{group-state}}).  Member
Servers MUST apply the new epoch secret before sending any application
data, per [RFC9420] Section 15.2.

~~~ json
{
  "notificationType": "MLS_COMMIT",
  "senderDomain": "cloud.example.org",
  "shareType": "community",
  "notification": {
    "community": {
      "mlsGroupId": "<base64url MLS group ID>",
      "proposals": [
        "<base64url MLS PublicMessage carrying a Proposal>"
      ],
      "content": "<base64url MLS PublicMessage carrying the Commit>"
    }
  }
}
~~~
{:#mls-commit-example}

A Commit covers each proposal either by value or by reference ([RFC9420]
Section 12.4).  Proposals included by value are carried inside the
Commit itself and are necessarily proposals originated by the committing
admin client, since a by-value proposal carries no sender of its own.
Proposals received from Member Servers via `MLS_PROPOSAL` - in
particular Update proposals, which can only be applied relative to their
original sender's leaf - are covered by reference, and receiving Member
Servers need the original proposal messages in order to validate and
apply the Commit ([RFC9420] Sections 12.1 and 12.4.2).  The `proposals`
array therefore carries every proposal covered by reference, verbatim as
originally sent by their proposers, in the order in which the
corresponding references appear in the Commit.  It MUST be present
whenever the Commit covers at least one proposal by reference and MAY be
omitted otherwise.  A Member Server processing an `MLS_COMMIT` MUST
process the carried proposals before processing the Commit itself.

The `MLS_COMMIT` serves as the signal to all sending servers that the
epoch has advanced: each sending server then re-wraps and redistributes
the FKs of the resources it shares with the group ({{fk-rewrap}}), and
on member removal MAY additionally rotate them according to its policy
({{fk-rotation}}).  Any Commit covering a Remove, Update, or
GroupContextExtensions proposal MUST include an UpdatePath ([RFC9420]
Section 12.4).  An `AppDataUpdate` proposal does not by itself require
an UpdatePath ([ietf-mls-extensions]).

### MLS_APPLICATION

Sent by a sending server directly to Member Servers, derived from the
ratchet tree, to deliver updated wrapped file keys and, optionally,
updated per-server transport credentials ({{credential-update}}).  No
central relay is involved.  Messages carrying wrapped FKs are sent to
all current Member Servers; messages carrying a transport credential are
sent only to the affected Member Server.  The `content` is a
`PrivateMessage` carrying application data encrypted in the current
epoch ([RFC9420] Section 15).

~~~ json
{
  "notificationType": "MLS_APPLICATION",
  "senderDomain": "cloud.example.org",
  "shareType": "community",
  "notification": {
    "community": {
      "mlsGroupId": "<base64url MLS group ID>",
      "content": "<base64url MLS PrivateMessage wire format>"
    }
  }
}
~~~
{:#mls-application-example}

Ordering is provided by authenticated MLS metadata rather than a
transport counter: the `PrivateMessage` carries the epoch in the clear,
and the sender's leaf and generation counter are learned upon decryption
([RFC9420] Section 6.3).  Since all FK updates for a given `(resourceId,
groupId)` originate from the resource's sending server, the `(epoch,
generation)` pair totally orders them; see {{key-distribution}}.  A
Member Server that receives an `MLS_APPLICATION` encrypted in an epoch
it has not yet entered SHOULD queue it until the corresponding
`MLS_COMMIT` has been processed.

Because credential-bearing messages are delivered to a single Member
Server, other Member Servers will observe a gap in the sending leaf's
generation counter on the next message they do receive.  Such gaps are
expected and MUST NOT be treated as an error; receivers ratchet forward
past skipped generations as described in [RFC9420] Section 15.3.
Deployments MUST limit the number of generations a receiver will advance
a sender ratchet in response to a single message and reject messages
beyond that limit, bounding the key derivation work a malicious sender
can trigger ([RFC9420] Section 15.3).

### MLS_REJOIN

Sent by a drifted Member Server to the home server of every admin to
request re-admission of its users after local MLS state loss
({{rejoin}}).  Unlike the other notification types, the content is not
an MLS message: a drifted server holds no usable MLS state, so the
request is authenticated only at the OCM layer, by the HTTP Signature of
the sending server.  Each entry in `keyPackages` carries a fresh MLS
KeyPackage for one affected user, in the same format as entries served
by the KeyPackage endpoint.

~~~ json
{
  "notificationType": "MLS_REJOIN",
  "senderDomain": "othercloud.example.org",
  "shareType": "community",
  "notification": {
    "community": {
      "mlsGroupId": "<base64url MLS group ID>",
      "keyPackages": [
        {
          "userId": "bob@othercloud.example.org",
          "mediaType": "message/mls",
          "encoding": "base64url",
          "content": "<base64url-encoded MLS KeyPackage>"
        }
      ]
    }
  }
}
~~~
{:#mls-rejoin-example}

Admin Servers queue rejoin requests alongside proposals and make them
available to their admin clients, which handle them as described in
{{rejoin}}.  A later rejoin request for the same group and user
supersedes an earlier one; admin clients act on the most recent request.

## Leaf Key Updates {#leaf-key-updates}

To maintain post-compromise security ([RFC9420] Section 16.6), Member
Servers SHOULD periodically send `MLS_PROPOSAL` (Update) to the Admin
Servers to rotate their users' leaf keys.  Admin clients SHOULD commit
pending Update proposals automatically whenever they are online, without
user interaction; an Update only achieves post-compromise security once
it has been committed ([RFC9420] Section 16.6).

Groups MUST define an update deadline: the maximum time allowed between
committed Updates of a leaf.  A leaf that has not been updated within
the deadline is stale.  Members with stale leaves SHOULD be removed from
the group per [RFC9420] Section 3.2, and stale admins in particular
SHOULD be removed promptly: an admin whose clients no longer update
cannot commit, and a stale first admin additionally blocks Commit
arbitration until failover ({{failover}}).

## Rejoin After State Loss {#rejoin}

A Member Server can lose its MLS state for a group: it may have
processed a Commit that was later discarded during failover conflict
resolution ({{failover}}) and already deleted the superseded epoch's
secrets per the deletion schedule ([RFC9420] Section 9.2), or its stored
state may be lost or corrupted for any other reason.  Such a server has
drifted from the group: it can no longer process Commits or decrypt
Application Messages, and because MLS messages are bound to the current
GroupContext, it cannot sign a valid Proposal with which to recover.  A
drifted server detects its condition when an `MLS_COMMIT` fails to
process against its local state, for example through a confirmation tag
mismatch, or arrives for an epoch it cannot reach because no Admin
Server retains the missed Commits ({{group-state}}).

Recovery is mediated by an admin client through the normal Commit path:

1.  The drifted server discards its MLS state for the group and
    generates a fresh KeyPackage for each of its users who are members
    of the group.  A KeyPackage for a Virtual Client MUST be generated
    and coordinated as specified in [ietf-mls-virtual-clients]
    Section 5.5.1.
2.  It sends an `MLS_REJOIN` notification carrying those KeyPackages to
    the home server of every admin.  The notification is authenticated
    at the OCM layer with HTTP Signatures [RFC9421], the same trust
    anchor that authenticates KeyPackage distribution itself, so a
    rejoin request is exactly as trustworthy as a freshly fetched
    KeyPackage.
3.  An admin client verifies that each KeyPackage's credential carries
    the OCM Address of a leaf currently in the ratchet tree, and that
    the notification was signed by the server named in those OCM
    Addresses.  A rejoin MUST NOT admit a user without a leaf in the
    tree; it can only replace existing members.
4.  The admin client constructs a single Commit containing, by value, a
    Remove proposal for each stale leaf and an Add proposal for the
    corresponding fresh KeyPackage.  This rejoin pair preserves the OCM
    Address of every affected leaf and grants no new party access, so
    admin clients SHOULD commit it automatically, per the policy in
    {{admins}}.
5.  The Commit is arbitrated and broadcast as usual, and the drifted
    server receives one `MLS_WELCOME` per re-added user, restoring clean
    state from the Welcome and the ratchet tree retrieved from its
    sender ({{group-state}}).

A single Commit recovers all of the drifted server's users at once.
Until the rejoin completes, the drifted server can continue to serve
resources whose wrapped FKs it received before the fork, using the Group
Key of the last epoch it processed; wrapped FKs distributed after the
fork become accessible when the re-wrap following the rejoin Commit
({{fk-rewrap}}) arrives.

## Group Reinitialisation {#reinit}

Reinitialisation ([RFC9420] Section 11.2) replaces a group with a new
MLS group with the same membership and the same OCM Address but
different parameters: a new MLS version, cipher suite, or extension set,
and necessarily a fresh MLS `group_id`.  It is the migration path for
cryptographic agility, for example moving a long-lived group to a
stronger cipher suite.

A ReInit proposal is a group parameter change and is handled like other
group-changing proposals: it MUST be explicitly approved by an admin and
MUST be committed by an admin client.  Per [RFC9420] Section 12.2, a
ReInit proposal is committed alone.  The `extensions` field of the
ReInit proposal MUST include an `app_data_dictionary` extension whose
`app_components` component requires the OCM Community Component
and whose OCM Community Component data carries
`group_ocm_address` and existing `requirements` unchanged; new
requirements MAY be added after verifying every participating server
can meet them.  The admin set is normally carried over unchanged.
Its `required_capabilities` extension MUST continue to require
`app_data_dictionary` and `app_data_update`.  Before committing the
ReInit proposal, the admin client MUST verify that every member can
provide a KeyPackage for the successor suite.  When adding `pq-mls`,
it MUST also verify that every Member Server publishes an `ML-DSA-65`
signing key in its JWKS and provides a KeyPackage for that suite in a
post-quantum-signed response ({{keypackage-distribution}}).

After the ReInit Commit is processed, the old group MUST NOT be used to
send messages ([RFC9420] Section 12.4.2).  In particular, sending
servers MUST NOT send `MLS_APPLICATION` messages in the old group; the
per-epoch re-wrap obligation ({{fk-rewrap}}) arising from the ReInit
Commit is deferred to the new group.

The admin client that committed the ReInit SHOULD create the new group:
it fetches fresh KeyPackages, valid for the new version and cipher
suite, for every member of the old group, creates the new group with an
initial Commit re-admitting them, and sends each member a Welcome
carrying a PreSharedKeyID of type resumption with usage reinit, as
specified by [RFC9420] Section 11.2.  The Add proposals of this initial
Commit re-admit the old group's members and require no separate admin
approval.  If the committing admin client fails to complete this step in
reasonable time, any other admin client MAY do so instead.  If a Member
Server receives competing reinitialisation Welcomes for the same
`group_ocm_address`, it MUST accept the one whose new group was created
by the admin listed earliest in the old group's admin set and reject the
others.

A Member Server processing a reinitialisation Welcome MUST perform the
verifications of [RFC9420] Section 12.4.3.1 for usage reinit: the last
Commit of the old group contains the ReInit proposal, the new group's
parameters match it, and every member of the old group is a member of
the new group, where members are equivalent if their leaf credentials
carry the same OCM Address.  It MUST additionally verify that the
`group_ocm_address` of the new group equals that of the old group.  On
success it rebinds the OCM Address from the old `group_id` to the new
one; this is the only case in which that binding may change.  Because
the local wrapped FK store is keyed by the group's OCM Address, stored
entries carry over unchanged.
The Member Server MUST verify that the new GroupContext carries the
requirements from the ReInit proposal and preserves all previous
requirements, and that the new suite meets them.  When adding
`pq-mls`, it MUST verify that every participating server publishes
an `ML-DSA-65` signing key in its JWKS before accepting the Welcome.

After joining the new group, a sending server MUST re-wrap the FK of
every resource it shares with the group under the new group's Group Key
and redistribute the wrapped FKs to all Member Servers, exactly as for
an epoch change ({{fk-rewrap}}).  The new group's Group Key differs from
any key of the old group both through the fresh component export secret
and through the new `group_id` in the Group Key derivation context, so
no wrapped FK from the old group can be unwrapped in the new one.  Until
the re-wrapped FKs arrive, Member Servers retain the old group's last
Group Key under the same retention rule as for an epoch change.
Members SHOULD retain the resumption PSK of the old group's final epoch
until the reinitialisation has completed ([RFC9420] Section 8.6).

When adding `pq-mls` to a classical group, the ReInit proposal MUST
select a suite with both a post-quantum KEM and a post-quantum
signature ({{pq-cipher-suites}}).  Each member MUST check the new
suite and its own fresh KeyPackage before accepting the reinitialisation
Welcome.  The old group's final epoch and the new group's initial
epoch belong to different MLS groups and MUST NOT be treated as a
continuous epoch sequence.  Shares requiring the new group policy
MUST be refused or suspended until the ReInit is complete.

Re-wrapping the existing FK does not protect it if the old
classical key distribution can be decrypted by an observer.  A
resource newly protected under `pq-mls` MUST follow the same
resource-level FK requirements as any other PQ-required share
({{sharing-multiple-groups}}).
Previously intercepted ciphertext and key distribution messages
cannot be protected retroactively.

# Encryption Model

## Group Key Derivation

After processing any MLS Welcome or Commit, the MLS client MUST apply
the new epoch secret before encrypting any application data, then
derives the current Group Key:

~~~
component_secret = SafeExportSecret(ocm_community)
group_key = ExpandWithLabel(
  component_secret,
  "group key",
  group_id_bytes,
  AEAD.Nk
)
~~~

`SafeExportSecret` is the component-separated, forward-secure exporter
defined by [ietf-mls-extensions].  It is invoked once per epoch for the
OCM Community Component.  `ExpandWithLabel` is defined in
[RFC9420] Section 8.  The `group_id_bytes` context is the raw MLS
`group_id` of the group.

`AEAD.Nk` is the length in bytes of a key for the AEAD algorithm of the
group's negotiated MLS cipher suite ([RFC9420] Section 9.1).  Expanding
the component secret to exactly this length makes the Group Key valid
for the wrap AEAD ({{file-key-wrapping}}), including cipher suites whose
AEAD takes a 16-byte key such as AES-128-GCM.  Component separation and
the `group_id_bytes` context bind the output to this application and
group.  The Group Key changes with every epoch transition and cannot be
derived by a party that did not participate in that epoch.

The Group Key MUST be derived after each Welcome or processed Commit.
The component export secret and any intermediate values MUST be deleted
as required by [ietf-mls-extensions] and [RFC9420] Section 9.2 after the
Group Key has been derived.

All MLS clients in the group independently derive the same Group Key for
a given epoch.

## Resource Id {#resource-id}

The `resourceId` used in the AEAD associated data MUST be a stable
identifier for the underlying file, consistent across all groups it is
shared with.  It identifies the resource, not a particular version of
it or a specific share.  This ensures that the FK unwrapped by members
of any group decrypts ciphertext served for that resource.  The
`providerId`
values in separate share notifications, for the same resource, MUST
differ, per the `providerId` definition in [OCM], but the `resourceId`
in the AEAD associated data MUST be the same.  This means that the
`providerId` MUST NOT be reused as `resourceId`.  The sending server is
responsible for maintaining this stable `resourceId` and MUST send it
in the `encryption` object of the share payload ({{share-creation}}).

The optional top-level `collectionId` in the share payload identifies a
Collection of one or more resources grouped by the sending server.
When the server shares two encrypted files in response to one
`REQUEST_SHARE`, both shares carry the requested `collectionId`, but
each file has its own `encryption.resourceId`.  FK wrapping and lookup
use the file's `resourceId` and the group's OCM Address, not
`collectionId`, even for a Collection containing only one resource
({{file-key-wrapping}}, {{key-distribution}}).

## File Key Wrapping {#file-key-wrapping}

Content encryption and FK wrapping are decoupled.  The sending server
chooses the content `format` and `algorithm` from the combinations in
{{content-encryption-formats}}; they are identical across all groups
the resource is shared with.  The wrap AEAD protects the FK in transit:
it is always the AEAD algorithm of the respective group's MLS cipher
suite, keyed with that group's Group Key, and may therefore differ
between groups that share the same resource.

When sharing an encrypted resource with a group, the sending MLS client
acts on behalf of a user who is a member of that group:

1.  Chooses a content encryption format and algorithm and generates a
    random per-file key (FK).
2.  Ensures the resource is served encrypted with FK in the chosen
    format ({{content-encryption-formats}}).  Implementations supporting
    native client decryption of large files SHOULD use secretstream to
    enable streaming decryption.
3.  Derives the current Group Key from the user's local MLS state.
4.  Wraps FK using the wrap AEAD:

    ~~~
    wrapped_file_key = AEAD-Encrypt(
      key       = group_key,
      nonce     = random_nonce,
      plaintext = FK,
      aad       = FKWrapAAD
    )
    ~~~

    where the associated data is the serialisation of the following
    structure, in the presentation language of [RFC9420]:

    ~~~
    struct {
      opaque group_ocm_address<V>;
      opaque resource_id<V>;
    } FKWrapAAD;
    ~~~

    The `group_ocm_address` field is the UTF-8 encoding of the group's
    OCM Address (the same value carried in the `shareWith` field of the
    share notification) and `resource_id` is the UTF-8 encoding of the
    `resourceId` field of the `encryption` object.  The length-prefixed
    encoding makes the pair unambiguous; raw concatenation of the two
    strings would allow distinct (address, identifier) pairs to produce
    identical associated data.  The MLS `group_id` is NOT used in the
    associated data.

5.  Sends an `MLS_APPLICATION` notification directly to all current
    Member Servers, carrying the wrapped FK keyed by `(resourceId,
    groupId)`.

## Content Encryption Formats {#content-encryption-formats}

The `format` and `algorithm` fields of `encryption.ocm-mls` select a
combination below.  The content of the resource served through the
share's access protocol MUST consist of the bytes specified by that
format, not plaintext.  The same format, algorithm and FK MUST be used
for a resource shared with multiple groups; ciphertext MAY be generated
separately for each transfer.  The `resourceId` is encoded as UTF-8
bytes and bound to the content encryption as specified below; the
group's OCM Address is not bound to the content, because multiple groups
can access the same resource.

| `format` | `algorithm` | FK length |
|---|---|---|
| `cose-encrypt0` | `AES-256-GCM` | 32 bytes |
| `cose-encrypt0` | `CHACHA20-POLY1305` | 32 bytes |
| `secretstream` | `XCHACHA20-POLY1305` | 32 bytes |

Recipients MUST reject an unknown combination rather than guess a
content format.  A sending server MUST NOT change either field for an
existing share; changing the content format requires a new share.
Each encryption with the same FK, including separate transfers of
unchanged content, MUST use a fresh nonce or secretstream header.

### COSE_Encrypt0 {#content-cose-encrypt0}

The entire file is one tagged COSE_Encrypt0 message ([RFC9052]
Section 5.2) with attached ciphertext.  The FK is the directly supplied
content-encryption key; there is no COSE recipient structure or
COSE-level key distribution.  The protected header MUST contain the
`alg` parameter (label 1) with the COSE algorithm identifier specified
by [RFC9053]: 3 (A256GCM) for `AES-256-GCM`, or 24
(ChaCha20/Poly1305) for `CHACHA20-POLY1305`.  The unprotected header
MUST contain a full, freshly generated 12-byte Initialization Vector
(IV) in parameter 5.
A Partial IV MUST NOT be used.
The `external_aad` input to the Enc_structure ([RFC9052] Section 5.3)
MUST be the UTF-8 bytes of `resourceId`.  The third COSE_Encrypt0 array
element MUST contain the ciphertext followed by its 16-byte
authentication tag.  The CBOR tag MUST be 16.

The recipient MUST check that the protected `alg` matches the share's
`algorithm`, that the full IV has the required length, and that
decryption and authentication succeed with the FK and `resourceId` from
the share.
It MUST reject a missing ciphertext, an unexpected COSE structure, or
unauthenticated content.  Every encryption MUST use a fresh random IV,
even when the FK and plaintext are unchanged.  This format requires
the whole file for authentication; it does not provide streaming
decryption.

### crypto_secretstream_xchacha20poly1305 {#content-secretstream}

The `secretstream` format uses libsodium's
`crypto_secretstream_xchacha20poly1305` construction
[LIBSODIUM-SECRETSTREAM].  The FK is its 32-byte stream key.  Each
encryption, including a modification encrypted with an existing FK,
MUST initialise a new push state with a fresh 24-byte stream header.
The resource bytes are that header followed by consecutive encrypted
messages, with no length prefixes or other framing.

The plaintext is split into 65536-byte chunks.  Every non-final chunk
MUST contain exactly 65536 bytes and use `TAG_MESSAGE` (0).  The final
chunk MUST contain fewer than 65536 bytes and use `TAG_FINAL` (3).  If
the plaintext length is a multiple of 65536, including zero, an empty
final chunk MUST be emitted.  Each encrypted message is its plaintext
length plus the 17-byte `ABYTES` overhead; thus each non-final message
is 65553 bytes and the final message is between 17 and 65552 bytes.
The additional authenticated data supplied to every `push` and `pull`
call MUST be the UTF-8 bytes of `resourceId`.

The recipient MUST read and authenticate the header and successive
messages with the FK, reject a failed `pull` call or a tag other than
`TAG_MESSAGE` on a full non-final chunk or `TAG_FINAL` on the short
final chunk, and reject a missing final chunk or any trailing data.
It MUST NOT treat a stream as complete before authenticating its final
chunk.  The fixed message sizes allow the recipient to recover chunk
boundaries without an additional framing field.

## FK Re-wrap on Epoch Change {#fk-rewrap}

The Group Key changes with every epoch transition, whatever the reason
for the transition: a Commit covering Add, Remove, Update,
AppDataUpdate, or GroupContextExtensions proposals, or an empty Commit,
all advance the epoch.  To maintain the invariant that the current
Group Key is always sufficient to unwrap the current wrapped FK, a
sending server MUST, after processing an `MLS_COMMIT` for a group, or
after joining the successor group of a reinitialisation via its Welcome
({{reinit}}), for every resource it shares with that group:

1.  Re-wrap the resource's current FK under the new Group Key, following
    the procedure in {{file-key-wrapping}}.
2.  Distribute the new wrapped FK to all current Member Servers, derived
    from the new ratchet tree, via `MLS_APPLICATION`.

Note that the FK itself is unchanged by this procedure; only its
wrapping is refreshed.  Whether the FK is also rotated is a separate,
removal-triggered policy decision ({{fk-rotation}}).

If the Commit added one or more members, the set of Member Servers may
have grown.  The sending server MUST identify Member Servers that are
new to the group and send them the Share Creations for its community
shares with the group, as described in {{share-creation}}, in addition
to the wrapped FKs.  A server that joins the group after a share was
created thereby receives both the share itself and a wrapped FK it can
decrypt, since the `MLS_APPLICATION` is encrypted in an epoch in which
it is a member.

Between processing a Commit and receiving the re-wrapped FK for a
resource, a Member Server holds a wrapped FK produced under the previous
epoch's Group Key.  To remain able to serve access requests in this
window, a Member Server SHOULD retain the previous epoch's Group Key
until it has received a strictly newer wrapped FK ({{key-distribution}})
for every locally stored `(resourceId, groupId)` pair of that group, or
until a bounded time has elapsed, whichever comes first, and MUST delete
it at that point.  The security trade-off of this retention window is
discussed in Security Considerations.

The volume of `MLS_APPLICATION` traffic produced by this rule grows with
the number of shared resources and the frequency of epoch transitions;
see the batching item in Open Issues.

## Key Distribution via MLS Application Messages {#key-distribution}

Wrapped file keys are distributed to Member Servers via MLS Application
Messages, `PrivateMessage` objects carrying application data ([RFC9420]
Section 15).  Wrapped FKs are distributed at share creation and
re-distributed after every epoch transition ({{fk-rewrap}}).  A sending
server MUST process the `MLS_COMMIT` and derive the new Group Key before
sending an `MLS_APPLICATION` with updated wrapped keys, per [RFC9420]
Section 15.2.

The `PrivateMessage` application data is a JSON object carrying the
current wrapped FK for each `(resourceId, groupId)` pair in a `keys`
array, and MAY also carry a `credentials` array ({{credential-update}}):

~~~ json
{
  "keys": [
    {
      "resourceId": "3a02538b-aa54-42f2-8853-a38996e211b1",
      "groupId": "research-group@receiver.example.org",
      "wrappedKey": "<base64url nonce || wrapped_file_key || tag>"
    }
  ]
}
~~~
{:#mls-wrapped-keys-example}

Each `keys` entry MUST contain `resourceId`, `groupId` and
`wrappedKey`.  Application data MUST contain `keys`,
`credentials`, or both.

The `groupId` field carries the group's OCM Address, matching the
`shareWith` of the corresponding share notification, and the
`resourceId` field matches the `resourceId` in the `encryption` object
of that notification.

The `PrivateMessage` is encrypted using the current epoch's keys, so
only current group members can decrypt it.  A just-removed member cannot
decrypt the Application Message even if they receive the notification,
as they do not hold the new epoch's key material.

Member Servers store the received wrapped FKs locally, keyed by
`(resourceId, groupId)`, always replacing any previous wrapped FK for
the same pair with the latest one.  "Latest" is defined by the
authenticated `(epoch, generation)` of the enclosing `PrivateMessage`,
compared lexicographically, not by arrival order: a stored wrapped FK
MUST only be replaced by one with a strictly higher `(epoch,
generation)`.  A sending server MUST send all FK updates for a given
group through a single MLS leaf within any given epoch, since generation
counters are maintained per leaf; updates from a later epoch always
supersede updates from an earlier epoch regardless of leaf.  MLS
Application Messages may be delayed or reordered in transit ([RFC9420]
Section 15.3); a Member Server that receives an out-of-order
`MLS_APPLICATION` simply ignores wrapped FKs that are not newer than
those it already holds.  At access time, the Member Server uses its
current Group Key, derived from its current MLS state for the identified
group, to unwrap the FK.


## Transport Credential Updates {#credential-update}

The per-server transport credential of a share ({{share-creation}}) may
need to be rotated during the lifetime of the share.  In particular, in
native client deployments the user's device interacts directly with the
sending server and therefore holds its server's credential, so when such
a user is removed from the group, the credential of their server can no
longer be considered private to that server's remaining users.  On
removal of a member whose clients may have held a server's transport
credential, the sending server SHOULD rotate that server's credential
for every share affected.  Rotation MAY also be triggered by policy or
suspected leakage.

A rotated credential is delivered in an `MLS_APPLICATION` message sent
only to the affected Member Server, carrying a `credentials` array in
the application data:

~~~ json
{
  "credentials": [
    {
      "providerId": "7c084226-d9a1-11e6-bf26-cec0c932ce01",
      "groupId": "research-group@receiver.example.org",
      "recipient": "othercloud.example.org",
      "sharedSecret": "<new transport credential>"
    }
  ]
}
~~~
{:#mls-credentials-example}

Each `credentials` entry MUST contain `providerId`, `groupId`,
`recipient` and `sharedSecret`.

Each entry identifies the share by its `providerId`, the group by its
OCM Address in `groupId`, and the intended Member Server by its OCM
Server Address in `recipient`.  A Member Server MUST ignore entries
whose `recipient` does not name itself.  Upon accepting an entry, the
Member Server replaces the stored transport credential for that share;
replacement follows the same `(epoch, generation)` supersede rule as
wrapped FKs ({{key-distribution}}).  The sending server invalidates the
old credential once the rotation has been delivered.

Encrypting the credential update in the current epoch guarantees that
the removed member cannot read it, independent of transport protection:
they do not hold the new epoch's key material.  Confidentiality with
respect to other Member Servers, by contrast, rests on targeted
delivery: the `PrivateMessage` is decryptable by any group member that
obtains it, so delivering it to the affected server only is a routing
measure, not a cryptographic one (see Security Considerations).

A `keys` array and a `credentials` array MAY appear in the same
application data object when both are destined for the same single
Member Server.

## Resource Access

To access a resource:

1.  The resource is fetched from the sending server using the standard
    OCM resource access procedure ([OCM]), with the protocol details and
per-server credential from the `protocol` object of the share
notification.  For an encrypted resource, what is fetched is ciphertext.
2.  The MLS client identifies the relevant group from the `shareWith`
    field of the share notification and looks up the locally stored
`wrapped_file_key` for the `(resourceId, groupId)` pair.
3.  The MLS client derives the current Group Key from its local MLS
    state for that group and unwraps FK using the wrap AEAD of the
group's cipher suite.
4.  The MLS client decrypts and authenticates the resource using FK and
    the `format` and `algorithm` fields of the `encryption` object
    ({{content-encryption-formats}}).

In web-client deployments, decryption happens server-side and the
plaintext is served to the user through whatever access protocol is in
use (WebDAV [RFC4918], SFTP, webapp, etc.).  In native client
deployments, decryption happens on the user's device and the client
interacts directly with the sending server, which serves only
ciphertext.

## Resource Modification by Member Servers

A common operation is for a user on a Member Server to open a shared
encrypted resource, modify it, and save it back.  The cryptographic flow
is as follows:

1.  The Member Server fetches the encrypted resource from the sending
    server using the standard OCM resource access procedure, with the
credential from the share's `protocol` object.
2.  The Member Server identifies the relevant group from the `shareWith`
    field of the share notification, looks up the locally stored
`wrapped_file_key` for the `(resourceId, groupId)` pair, derives the
current Group Key from its local MLS state for that group, and unwraps
FK.
3.  The Member Server decrypts the resource using FK and presents the
    plaintext to the user.
4.  The user modifies the resource.
5.  The Member Server re-encrypts the modified resource using the same
    FK, format and algorithm, with a fresh IV or stream header as
    specified in {{content-encryption-formats}}.
6.  The Member Server uploads the encrypted resource to the sending
    server.  This requires the share to grant `write` permission in its
`protocol` object.

The sending server MAY store the uploaded ciphertext or authenticate
and decrypt it before storing the new version as plaintext.  Subsequent
access still serves ciphertext in the selected format.

The FK is reused across modifications of the same resource.  Its
wrapping is bound to the group's OCM Address and `resourceId`; content
encryption is bound to `resourceId` alone, so that the same FK can serve
multiple groups.  No new `MLS_APPLICATION` message is needed, as the
wrapped FK in all Member Servers' local stores remains valid.

FK rotation on member removal is specified in {{fk-rotation}}.



## Sharing a Resource with Multiple Groups {#sharing-multiple-groups}

A sending server MAY share the same encrypted resource with more than
one group.  The same FK, format and algorithm apply to all groups, even
if the server produces different ciphertext for separate transfers.
Before sharing, re-sharing, re-wrapping, or rotating the FK, the sending
server MUST check the authenticated `requirements` and current cipher
suite of every group with access to the resource ({{admin-set}}).  If
any group requires `pq-mls`, the sending server MUST distribute the
resource's FK only to groups whose suite has both a post-quantum KEM
and a post-quantum signature.  It MUST refuse or suspend an
incompatible share before distributing the FK, including a share
created after the PQ-required share.
Suspended shares MUST NOT receive FK updates or access to the
ciphertext.  An FK used for a PQ-required share MUST NOT later be
distributed through an incompatible group, even if the PQ-required
share has ended.  After all PQ-required shares end, the sending server
MAY generate a new FK and re-encrypt before sharing the resource with
an incompatible group.

If the FK was previously distributed through an incompatible group,
merely suspending that share or re-wrapping the FK does not protect
it.  Before serving the resource under `pq-mls`, the sending
server MUST generate a new 32-byte FK, re-encrypt the content in its
existing format and algorithm, and distribute the new FK only to
compatible groups.  It MUST withhold access to the affected content
until the new ciphertext and wrapped keys are ready, and MUST NOT
serve the new ciphertext under the old FK.  This does not protect
previously distributed ciphertext or FKs retroactively.

Each active group receives its own wrapped FK, produced with that
group's wrap AEAD, Group Key, and OCM Address:

~~~
wrapped_file_key_group1 = AEAD-Encrypt(group_key_1, nonce_1, FK,
                  FKWrapAAD(group_ocm_address_1, resource_id))
wrapped_file_key_group2 = AEAD-Encrypt(group_key_2, nonce_2, FK,
                  FKWrapAAD(group_ocm_address_2, resource_id))
~~~

A separate Share Creation is sent to each Member Server of each active
group.
A separate `MLS_APPLICATION` carrying the respective wrapped FK is
broadcast to each group's Member Servers.  Members of each group can
only unwrap the FK using their own group's Group Key and cannot access
the other group's wrapped FK or Group Key.

The sending server MUST maintain a mapping from each resource to all
groups it has been shared with, recording whether the current FK was
distributed through an incompatible group or used for a PQ-required
share.  This mapping is required to enforce the FK restrictions above
and to distribute a rotated FK to every active group with access, as
described below.

## FK Rotation (RECOMMENDED) {#fk-rotation}

FK rotation is distinct from the re-wrap performed on every epoch
change ({{fk-rewrap}}): rotation generates a new FK for subsequent
transfers, whereas a re-wrap only refreshes the wrapping of the
existing FK.  A sending server SHOULD rotate the FK for a resource when
a member is removed from any group that has access to it.  FK rotation
may also be triggered by other factors, such as periodic key rotation
policy, regulatory requirements, or a suspected compromise of key
material.  Applications SHOULD define a policy for the frequency of FK
rotation independent of membership changes.

When rotating the FK for a resource, the sending server:

1.  Generates a new FK for the resource.
2.  Uses the new FK for subsequent encrypted transfers of the resource.
    Ciphertext encrypted under the old FK MUST NOT be served for new
    transfers after the rotation.
3.  For every group that has access to the resource, wraps the new FK
    using that group's current Group Key:

    ~~~
    new_wrapped_file_key_groupN = AEAD-Encrypt(group_key_N, nonce_N,
          new_FK, FKWrapAAD(group_ocm_address_N, resource_id))
    ~~~

4.  Broadcasts an `MLS_APPLICATION` notification carrying the respective
    new wrapped FK directly to each group's Member Servers.

Distributing the new wrapped FK to all groups that share the resource is
necessary because they all use the same FK.  If only one group received
the new wrapped FK, members of other groups would hold a key that no
longer decrypts newly served ciphertext.

A member removed from one group but still a member of another group that
shares the same resource retains the ability to decrypt that resource
through the second group.  This is correct and intended behaviour:
access is determined by current group membership, and the user remains a
member of the second group.  The default safe rule is to rotate the FK
and redistribute to all groups on any removal event.  A sending server
MAY instead compare the unique set of users with access before and after
an epoch change, and skip FK rotation if that set is unchanged, for
example because the removed user remains a member of every other group
that has access to the same resource.  Whether this optimisation is
worth the added complexity depends on the nature of the resource and the
frequency of membership changes.

Member addition does not require FK rotation.  The new member receives
the current Group Key via their Welcome, and the re-wrap triggered by
the Add Commit ({{fk-rewrap}}) delivers a wrapped FK, encrypted in an
epoch in which the new member is a member, that the new member can
unwrap with that Group Key.

## Member Removal: Key-reuse Mode (OPTIONAL)

Where FK rotation is impractical, for example because stored ciphertext
would need re-encryption, and where all participating servers belong to
a formal federation with explicit governance and mutual trust, a sending
server MAY instead keep the existing FK.  In that case no action beyond
the standard re-wrap on epoch change ({{fk-rewrap}}) is required: the
Remove Commit advances the epoch, and the sending server re-wraps the
existing FK under the new Group Key and distributes it to the remaining
Member Servers of the affected group.

When a resource is shared with multiple groups, only the epoch of the
group from which the member was removed has advanced, so only that
group's FK wrapping is refreshed.  The wrapped FKs for other groups are
unchanged and remain valid for their respective members.

In this mode, access-follows-membership relies on trust rather than
cryptography: the FK itself is unchanged, so a removed member's server
and, in native client deployments, the removed user's devices, may still
hold the superseded Group Key together with the old wrapped FK, or the
unwrapped FK itself, any of which decrypts content served with the
unchanged FK.
Key-reuse mode therefore relies on trusting servers to discard key
material they are no longer entitled to after a Remove Commit.  A
removed member who is also a member of another group that has access to
the same resource will still be able to decrypt via that group's wrapped
FK, which is the expected behaviour - they remain a member of that
group.  This assumption is appropriate within a formal federation but
SHOULD NOT be made in open or ad-hoc sharing contexts.

The sending server's choice of mode is its own policy decision and is
not signalled in the protocol.

## Member Removal: OCM Notifications

Member removal requires no OCM-level notification by itself.  Because
community shares are addressed to the group ({{share-creation}}), each
Member Server observes the Remove Commit and re-evaluates which of its
local users the share resolves to; a removed user loses access without
any action by the sending server.  If the removed member's clients may
have held their server's transport credential, the sending server SHOULD
additionally rotate that credential ({{credential-update}}).

When the last member homed on a given server is removed from the group,
that server no longer has any user with access.  A well-behaved sending
server SHOULD then reconcile the OCM state of the share, revoke that
server's per-server transport credential ({{share-creation}}), and send
a `SHARE_UNSHARED` notification to the `/notifications` endpoint of that
server.

# Share Creation {#share-creation}

The sending server sends one OCM Share Creation directly to each current
Member Server, identified through the OCM Addresses in the ratchet
tree's leaf credentials.  This is standard OCM server-to-server
communication, with `shareWith` set to the group's OCM Address and
`shareType` set to `"community"`.  The share is addressed to the group
as the Receiving Party; no per-user notifications are sent.

A community share is a standard OCM share: every field that is REQUIRED
by [OCM], including the `protocol` object, is REQUIRED here too, and
resource access follows the standard OCM resource access procedure
driven by the `protocol` object.  For encrypted resources the protocol
endpoint serves ciphertext; the plaintext is obtained by unwrapping the
FK as described in the Encryption Model.

Each Member Server SHOULD be given its own `sharedSecret` (or equivalent
protocol credential) in its copy of the notification.  The credential is
per server, not per user: all users on a Member Server share it,
mirroring how the server holds MLS state on behalf of its users.
Distinct per-server credentials allow the sending server to revoke a
single server's transport access, for example when the last group member
on that server is removed, without affecting other Member Servers.
Share Creations sent to servers that join the group later
({{fk-rewrap}}) carry credentials minted at that time, and a server's
credential can be rotated during the share's lifetime
({{credential-update}}).

Share Permissions apply uniformly to the whole group: every member of
the group receives the same permissions on the resource.  A sending
server that needs different permissions for different parties should use
separate groups or individual shares.  Receiving Server criteria that
affect the share payload, such as `must-exchange-token`, are evaluated
per Member Server against that server's discovery document, exactly as
in base OCM.

The receiving server resolves `shareWith` against its local MLS state:
it identifies the group whose `group_ocm_address` ({{admin-set}})
matches the `shareWith` value and delivers the share to every local user
whose leaf credential appears in that group's ratchet tree.  On every
subsequent `MLS_COMMIT` the receiving server MUST re-evaluate this
resolution, so that local users added to the group gain access to
existing community shares, and removed users lose it, without any
further OCM notifications.

Addressing the share to the group also allows the receiving server to
distinguish between shares of the same resource arriving via different
groups - a user may be a member of two groups that both have access to
the same resource from the same sending server - and to correctly key
its local wrapped FK store by `(resourceId, groupId)` rather than
`resourceId` alone, where `groupId` is the group OCM Address carried in
`shareWith`, ensuring that FK updates delivered via `MLS_APPLICATION`
are applied to the correct entry.

Because notifications can be delayed or reordered in transit, a
community share MAY arrive before the receiving server has processed
the Welcome or Commit that made it a Member Server of the group.  A
receiving server that does not recognise the `shareWith` value as a
known group SHOULD queue the share, or reject it in a way that causes
the sender to retry, rather than fail it permanently.  Since sending
servers only contact servers present in the ratchet tree, this condition
is transient.

When an `MLS_COMMIT` adds one or more members to the group, the sending
server MUST send each Member Server that is new to the group a Share
Creation for every community share it has with that group, encrypted or
not.  For encrypted resources this accompanies the re-wrapped FK
({{fk-rewrap}}).  A server that joins the group after a share was
created thereby learns of the shares its users now have access to
without any further action by its users.

Each notification MAY include the optional `encryption` field:

~~~ json
{
  "shareWith": "research-group@receiver.example.org",
  "resourceType": "file",
  "shareType": "community",
  "sender": "alice@cloud.example.org",
  "owner": "alice@cloud.example.org",
  "providerId": "7c084226-d9a1-11e6-bf26-cec0c932ce01",
  "name": "experiment-data.tar",
  "protocol": {
    "name": "multi",
    "webdav": {
      "uri": "experiment-data.tar",
      "sharedSecret": "<per-Member-Server secret>",
      "permissions": ["read", "write"]
    }
  },
  "encryption": {
    "resourceId": "3a02538b-aa54-42f2-8853-a38996e211b1",
    "scheme": "ocm-mls",
    "ocm-mls": {
      "format": "cose-encrypt0",
      "algorithm": "AES-256-GCM"
    }
  }
}
~~~
{:#mls-encrypted-share-example}

The `encryption` field is OPTIONAL as per [OCM] Share Creation
specification.  If absent, the resource is unencrypted.  If present, and
the symmetric encryption available via OCM-MLS is to be used, it MUST
carry the encryption-related parameters according to the [OCM]
specification, where:
- `resourceId` is the stable resource identifier described in
{{resource-id}}
- `scheme` is to be set to `"ocm-mls"`
- `format` and `algorithm` select the content encryption profile in
  {{content-encryption-formats}}; both are REQUIRED.

The `ocm-mls` scheme signals that the FK is distributed via the
`MLS_APPLICATION` mechanism keyed by `(resourceId, groupId)`.  No
epoch information is carried in the share notification.  Member Servers
always hold the current wrapped FK for each `(resourceId, groupId)` pair
and use their current Group Key to unwrap it at access time.

The Group Owner Server is not involved in the delivery of OCM Share
notifications.  All other OCM notifications relating to a share, such as
share updates and share deletions, are likewise sent directly from the
sending server to each Member Server, referencing the share by its
`providerId` as in base OCM.

# Servers Federation Groups {#servers-federation-groups}

[OCM] defines a Federation as a group of OCM Servers whose
administrators have established mutual trust, and specifies two models
for maintaining its membership: a peer-announced model, where each
member publishes the membership it knows, and a cryptographically
guaranteed model, which this section specifies.

The model reuses the group machinery of this document with a single
substitution: the members of the group are the OCM Servers of the
Federation, not the users of a federated group.  What follows in this
section stems from that substitution.

## Relationship to Federated Groups

A Servers Federation group is not a Receiving Party.  No Share is ever
addressed to it, no `shareWith` names it, and the Encryption Model of
this document does not apply to it, as there is no shared resource and
therefore no File Key.  Its only purpose is to answer one question -
which OCM Servers are currently members of this Federation - with the
guarantees MLS provides: all members agree on the answer at every
epoch, and each can verify it without trusting any other member's
configuration.

The two kinds of group are independent.  A Federation maintained as a
Servers Federation group MAY host any number of federated groups of
users among its members, and a federated group of users MAY span
servers that share no Federation.  Membership in a Servers Federation
group is not a prerequisite for sending or receiving a share, and a
server does not become a member of a federated group by virtue of
being a member of the Federation.

## Group State {#servers-federation-state}

A Servers Federation group is an MLS group in which:

- each member OCM Server has exactly one leaf node, held by the server
acting as an MLS client on behalf of its administrator.  There are no
per-user leaves and no Virtual Clients.
- the credential at each leaf is a basic credential ([RFC9420] Section
5.3) whose identity field is the UTF-8 encoded absolute URL of the OCM
Server, in the format [OCM] specifies for the `url` field of a
directory document.  This is the same string by which the Federation's
directory identifies that server, so the group membership and the
published membership are directly comparable.
- the MLS `group_id` is the value published as `federation.mlsGroupId`
in the directory document of every member ([OCM]).  As for any group in
this document, it SHOULD be a fresh random value at creation, as
recommended by [RFC9420] Section 11.
- the Federation's identity and its set of Federation Admin Servers are
carried in a GroupContext extension `ocm_servers_federation` ([RFC9420]
Section 13.4), the counterpart of the OCM Community Component
({{admin-set}}):

~~~
struct {
  opaque server_url<V>;
} FederationAdmin;

struct {
  opaque federation_id<V>;
  opaque federation_name<V>;
  FederationAdmin admins<V>;
} OCMServersFederation;
~~~

All URLs are UTF-8 encoded absolute URLs of OCM Servers.  The
`federation_id` field carries the Federation's `federationId` as
defined in [OCM] and MUST NOT change for the lifetime of the group;
`federation_name` carries its human-readable name and MAY change with a
GroupContextExtensions proposal.

The `admins` list governs Commit construction and arbitration exactly
as the `admins` list of {{admin-set}} does: it is ordered by
appointment, its first entry names the Federation Owner Server,
succession is therefore automatic, and the list MUST NOT otherwise be
reordered.  The coupling between the admin set and the membership, the
failover procedure of {{failover}}, the leaf update rules of
{{leaf-key-updates}}, the group state retrieval of {{group-state}}, and
the rejoin and reinitialisation procedures of {{rejoin}} and {{reinit}}
all apply unchanged, reading "Member Server" as "member OCM Server",
"Admin Server" and "admin" as "Federation Admin Server", and "admin
client" as "the MLS client of a Federation Admin Server".  The fallback
Admin Servers of {{group-state}} are those listed in the
`ocm_servers_federation` extension.  As for a federated group, the
group MUST have at least one Federation Admin Server at all times.

A server MUST list the `ocm_servers_federation` extension type in the
`capabilities.extensions` field of the KeyPackages it publishes under
{{server-key-packages}}, since GroupContext extensions must be
supported by every member of the group ([RFC9420] Section 13.4).

## Membership Changes

A change of Federation membership is an MLS group operation:

- admitting an OCM Server is an Add proposal, committed by the MLS
client of a Federation Admin Server, followed by an `MLS_WELCOME` to
the admitted server.  As in {{admins}}, an Add MUST be explicitly
approved by an administrator before it is committed: this leaves
the same human-in-the-loop requirement introduced in [OCM] unchanged,
and recorded here in the group state.
- expelling an OCM Server is a Remove proposal, committed in the same
way and subject to the same approval.  A server MAY always leave a
Federation by proposing its own removal, which requires no approval.

Because the resulting epoch is agreed by every member, an expulsion
takes effect for the whole Federation at once.  This is the guarantee
the peer-announced model cannot offer, where an `OCM_SERVER_LEFT`
Notification only ever states that its sender itself is leaving, and
an unwilling member cannot be expelled by the other members at all.

The notifications that carry these operations are the `MLS_*` types of
{{mls-notification-types}}, with `serverUrl` in place of `userId`.  For
example, the Welcome delivered to a newly admitted server is:

~~~ json
{
  "notificationType": "MLS_WELCOME",
  "senderDomain": "ocm-server.example.org",
  "resourceType": "federation",
  "notification": {
    "federation": {
      "federationId": "sciencemesh",
      "mlsGroupId": "<base64url MLS group ID>",
      "serverUrl": "https://cloud.example.org",
      "content": "<base64url MLS Welcome wire format>"
    }
  }
}
~~~
{: #mls-server-welcome-example}

The Welcome MUST NOT include a `ratchet_tree` extension.  The admitted
server MUST retrieve and verify the ratchet tree of the Welcome's epoch
as specified in {{group-state}} before processing the Welcome
([RFC9420] Section 12.4.3.1).

The `OCM_SERVER_ADDED` notification of [OCM] SHOULD still be sent to a
prospective member before it is admitted, and a server that leaves the
group voluntarily SHOULD still send `OCM_SERVER_LEFT` to the rest of
the group, consistently with the peer-announced model of [OCM].  They
remain useful because they notify the administrators of remote servers
regardless whether they can process the corresponding MLS messages.
An expulsion, by contrast, has no `OCM_SERVER_LEFT` counterpart: the
expelled server instead learns of its expulsion once it can no longer
process the group's Commits.

## Publishing the Membership

Every member of a Servers Federation group SHOULD publish the
Federation at its Directory Endpoint as specified in [OCM], with
`federationId` equal to the `federation_id` of the GroupContext
extension, `mlsGroupId` equal to the group's `group_id`, and one entry
in `servers` per leaf of the ratchet tree at the current epoch, whose
`url` is the identity carried in that leaf's credential.  A member MUST
refresh the published document after processing a Commit that changes
the membership.

The published document carries no signature of its own, as [OCM]
specifies.  A consumer that is itself a member of the group derives the
authoritative membership from the group state; a consumer that is not
a member, such as a WAYF Page, is trusting the server it fetched the
document from in either case.

# Trust and Authentication {#trust-and-authentication}

The Authentication Service role ([RFC9420] Section 3) is fulfilled by
each user's home OCM server: the server that publishes a user's
KeyPackages attests the binding between the user's OCM Address and their
signature key.  Because the basic credential itself carries no
verifiable binding, the attestation lies in the delivery channel.  

## Validation procedure

A KeyPackage is considered validated with the AS when all of the
following hold:

- it was fetched from the `<endPoint>/mls/key-packages` endpoint of the
server named in the credential's OCM Address, over TLS, with the
response signed using HTTP Signatures [RFC9421] verifying against that
server's JWKS [RFC7517];
- the OCM Address in the credential is identical to the `userId` the
KeyPackage was requested for, which is the OCM Address of the user the
requester intends to add; its server part names the server
the KeyPackage was fetched from; and
- the KeyPackage signature verifies with the `signature_key` of its
LeafNode, proving possession of the private key ([RFC9420] Section
10.1).

Requests to the KeyPackage endpoint are signed at the server level
({{security-considerations}}), so in native client deployments the
fetch is performed by the admin's home server on the admin client's
behalf.  The home server SHOULD relay the response with its HTTP
Message Signature and the originating request context intact, allowing
the native client to verify the channel binding end-to-end against the
target server's published JWK Set; a native client that cannot do so
delegates the channel verification to its home server and verifies the
KeyPackage signature itself.

[RFC9420] Section 5.3.1 requires a credential to be validated whenever
it is introduced into the group.  This protocol distributes that duty to
the party that introduces the credential:

- Add: the admin client committing an Add MUST have validated the
KeyPackage as described above.  Other members accept the new leaf on the
strength of the admin-signed Commit; they do not contact the new
member's home server.
- Update proposals, and Commits whose UpdatePath carries a new
credential: the successor credential MUST present the same OCM Address
as the credential it replaces, and members MUST reject the proposal or
Commit otherwise.  This is the successor-credential policy anticipated
by [RFC9420] Section 5.3.1.  Continuity of the signature key is anchored
in MLS itself: the message introducing the new leaf is signed with the
member's current key, so only the holder of the previous key can rotate
to a new one.
- Joining via Welcome: the joiner MUST verify the GroupInfo signature
and the integrity of the ratchet tree as required by [RFC9420] Section
12.4.3.1, and MUST verify that every leaf credential is a basic
credential carrying a well-formed OCM Address.  The joiner accepts the
bindings of those credentials transitively, on the basis that each was
validated by an admin client when it was introduced.  It MAY
additionally re-validate any leaf against the
`<endPoint>/mls/key-packages` endpoint of its home server, but such
re-validation can fail benignly,
since published KeyPackages rotate independently of leaves already in
groups.

In this transitive model, each home server is trusted to attest only its
own users, and each admin client is trusted to have performed the
attestation check at introduction time.  The protocol does not
independently verify assertions made by a user's home server, because
that server is the Authentication Service for its users.  Compromise of
that trusted server is outside the threat model.

Users who require protection of their key material from their own server
should choose a native client implementation where cryptographic
operations occur on the user's device.

## Servers Federation group credentials

In a Servers Federation group ({{servers-federation-groups}}) the
credential identifies an OCM Server rather than a user, so the AS role
collapses onto the subject itself: a server attests its own identity.
A KeyPackage for such a group is considered validated when all of the
following hold:

- it was fetched from the `<endPoint>/mls/key-packages` endpoint of the
server named by the URL in the credential, over TLS, with the response
signed using HTTP Signatures [RFC9421] verifying against that server's
JWKS [RFC7517];
- the URL in the credential is identical to the `serverId` the
KeyPackage was requested for ({{server-key-packages}}), and its host
and optional port identify the server it was fetched from; and
- the KeyPackage signature verifies with the `signature_key` of its
LeafNode.

This is the same channel binding as for a user credential, with the
subject and the attesting party coinciding.  It therefore establishes
only that the party controlling that server address and its keys asked
to join.  It is not evidence that the server ought to be trusted: that
judgement belongs to the administrators, as [OCM] requires, and in this
model it is recorded in the group state by the admin approval of the
Add ({{servers-federation-groups}}).

The successor-credential policy above applies unchanged, with the
server URL taking the place of the OCM Address: a credential replacing
another MUST present the same URL, and members MUST reject the
proposal or Commit otherwise.

# Security Considerations {#security-considerations}

## Threat Model

The threat model follows the Internet threat model described in
[RFC3552] and inherits the trust assumptions of [OCM].  It assumes that
the OCM Servers participating in a group, including Member Servers,
Admin Servers, and the Group Owner Server, have not been compromised and
correctly enforce the protocol and their local authorization policies.
Their administrative interfaces, host operating systems, private keys,
credentials, and underlying storage are part of the trusted endpoints.
Compromise of an OCM Server or its trusted infrastructure is outside the
scope of this specification.

An attacker is assumed to have extensive control of the communication
channel and may observe, block, replay, insert, modify, delay, or
reorder traffic.  TLS, HTTP Message Signatures, and MLS provide the
protections described in this specification against such an attacker.

An attacker may control a remote user, a current or former group member,
or an OCM Server of its own.  It may send malformed messages, retain key
material it legitimately obtained while it was a member, disclose
plaintext or keys available to it, and attempt to cause inconsistent
group state or resource exhaustion.  An attacker-controlled server can
make assertions under its own identity, but must not thereby gain
authority for users outside its administrative domain or admission to a
group without the required authorization.

The distributed Delivery Service is not trusted to provide availability
or consistent delivery.  It can delay, drop, reorder, selectively
deliver, or partition messages and can observe metadata deliberately
exposed by this protocol.  It cannot derive group secrets or forge valid
MLS messages.  The Group Owner Server is trusted to arbitrate Commits,
but its unavailability can stall epoch transitions until failover
completes.

In web-client deployments, the trusted OCM Server acts as the MLS client
and holds MLS state, Group Keys, FKs, and plaintext on behalf of its
users.  Native-client deployments move that cryptographic endpoint to
the user's device.  Exposure of member key material and subsequent
recovery are considered according to the forward-secrecy and
post-compromise-security properties of [RFC9420]; full compromise of an
OCM Server remains outside scope.

Every current group member is an authorized recipient of the group's
cryptographic material.  MLS cannot prevent a member from retaining or
disclosing plaintext, Group Keys, or FKs that it legitimately receives.
A member with write access and the applicable FK can also create a
cryptographically valid arbitrary payload for a shared Resource.  MLS
authenticates the member performing a protocol operation; it does not
establish that the member or supplied content is benign.

This protocol deliberately accepts several deployment-dependent
trade-offs described below.  Encryption is optional.  Key-reuse mode
trades cryptographic revocation for operational efficiency and trust in
former Member Servers.  Temporary retention of previous or forked epoch
state weakens forward secrecy for a bounded period.  Public handshake
messages and distribution of the ratchet tree expose group membership
and membership changes to participating servers.  The protocol does not
provide protection from complete or selective denial of service.

**Virtual Clients.** All Emulator Clients of a Virtual Client hold the
secret state needed to act as that Virtual Client.  Compromise of one
device therefore compromises the Virtual Client, and the devices must
fully trust one another.  Implementations MUST follow the onboarding,
removal, state-transfer, key-deletion, nonce-protection, and ratchet
coordination requirements and security considerations of
[ietf-mls-virtual-clients].

**FK rotation vs key-reuse.** FK rotation prevents a removed member's
old FK from decrypting subsequent transfers, provided old ciphertext
is no longer served.  It SHOULD also be performed periodically or when
key compromise is suspected.  In key-reuse mode the FK is unchanged,
so revocation is not cryptographic: former recipients, including native
clients, may retain the FK.  Key-reuse mode relies on trusting them to
discard all superseded Group Keys, wrapped FKs and unwrapped FKs, and on
prompt revocation of their transport access.  Key-reuse mode SHOULD
only be used where these trust assumptions are acceptable.

**Content encryption and storage.** This specification requires
ciphertext on the resource access and upload protocols but does not
prescribe whether the sending server stores plaintext or ciphertext.
Storing ciphertext limits exposure of the stored file if the FK is kept
separately, but rotating the FK requires replacing that ciphertext.
Storing plaintext permits encryption with the current FK at access time,
so rotation need not rewrite the stored file; it leaves the stored
plaintext accessible to the sending server and to anyone who compromises
that storage.  A sending server that stores plaintext MUST authenticate
an encrypted upload before treating its contents as a new version.
Neither model revokes plaintext or ciphertext already downloaded by a
former member.  After rotation, sender-controlled caches MUST NOT serve
old ciphertext as current content, and uploads encrypted under the old
FK MUST NOT replace current content.  In-flight transfers and delayed
delivery of the new wrapped FK may temporarily prevent access.

**Whole-file and streaming authentication.** COSE_Encrypt0 authenticates
the complete ciphertext with one AEAD tag; recipients MUST NOT expose
plaintext as authenticated before that tag has been verified.  The
secretstream format authenticates each chunk separately and permits
bounded-memory decryption and re-encryption of stored ciphertext.
Authentication of a chunk does not establish that the complete file was
received: recipients MUST verify the final chunk and reject truncated
streams.  With on-access encryption, both formats still require fresh
nonces or stream headers for each encryption under the same FK; the
streaming format permits recipients to authenticate chunks before the
transfer ends.

**Two access-control layers.** For an encrypted community share, access
is controlled at two independent layers: the per-server transport
credential in the `protocol` object gates who can fetch the ciphertext,
and the Group Key gates who can unwrap the FK and decrypt it.
Confidentiality rests on the cryptographic layer alone; the transport
credential provides defence in depth and is shared by all users on a
Member Server.  The two layers can diverge: a server whose last group
member was just removed may still hold a valid transport credential
until the sending server revokes it, which is why revocation SHOULD
accompany the `SHARE_UNSHARED` notification.  For unencrypted community
shares the transport credential is the only access control, exactly as
in base OCM, and access-follows-membership then depends on the receiving
server re-evaluating share resolution on every Commit
({{share-creation}}) and on the sending server revoking the credentials
of departed servers promptly.

**Credential rotation.** Rotated transport credentials are delivered in
group-encrypted `MLS_APPLICATION` messages sent only to the affected
server ({{credential-update}}).  A removed member is excluded
cryptographically: it does not hold the new epoch's key material.  Other
Member Servers are excluded only by targeted delivery; a credential
message that leaks to another member server is readable by it.  Since
every Member Server already holds transport access to the same
ciphertext under its own credential, the impact of such a leak is
limited to transport-layer attribution.

**Key distribution via Application Messages.** Wrapped FKs are
distributed in MLS `PrivateMessage` objects encrypted in the current
epoch.  A removed member cannot decrypt these messages as they do not
hold the new epoch's key material.  Because sending servers re-wrap and
redistribute FKs after every epoch transition ({{fk-rewrap}}), and
Member Servers always replace their locally stored wrapped FK with the
latest received, the current Group Key is always sufficient for
unwrapping once the re-wrapped FKs have arrived.

**Group Key retention window.** Between processing a Commit and
receiving the re-wrapped FKs for the new epoch ({{fk-rewrap}}), a Member
Server may retain the previous epoch's Group Key in order to keep
serving access requests.  This retention extends the lifetime of the
previous epoch's Group Key and therefore weakens forward secrecy for the
duration of the window.  The window is bounded by the arrival of the
re-wrapped FKs, and Member Servers MUST delete the previous Group Key as
soon as it is no longer needed, or after a bounded time, whichever comes
first.

**Commit ordering.** The Group Owner Server is the sole arbiter of
Commits, eliminating conflicting Commits for the same epoch during
normal operation.  An unavailable Group Owner Server can stall epoch
transitions, but the Delivery Service and network attackers cannot cause
the group to accept a Commit constructed by a non-admin client, because
every Member Server independently verifies the committer against the
admin set before processing a Commit ({{admins}}).  The role passes
automatically to the next admin's server when the first admin leaves the
group ({{admin-set}}), and an unavailable arbiter is eventually replaced
through failover ({{failover}}), during which conflicting Commits can
briefly exist and are resolved deterministically.

**Forked-state retention.** During a detected failover window, Member
Servers retain the previous epoch's group state so that they can revert
to the winning Commit ({{failover}}).  Retaining forked state weakens
forward secrecy for its duration; [RFC9420] Section 14 requires such
state to be deleted promptly, so the retention is bounded in time and
limited to servers that have observed the failover trigger.

**Member invitations.** The Admin Server SHOULD generate a fresh,
unpredictable nonce for each `inviteId`, for example 128 random bits
encoded as base64url.  It MUST NOT reuse an `inviteId` for a different
invitation.  Retransmissions of the same invitation use the same
`inviteId`.

The Admin Server MUST process an `MLS_INVITE_RESPONSE` only if its
`inviteId`, `mlsGroupId` and `userId` exactly match a pending
invitation and the HTTP Message Signature authenticates `senderDomain`
as the home server named in that invitation's `userId`.  For the first
matching response, it MUST atomically record the decision and close
the invitation, whether the user accepted or declined.  This prevents
a replayed response from authorising a subsequent addition.

**Rejoin.** The rejoin procedure ({{rejoin}}) lets a home server replace
its own users' leaves with fresh KeyPackages on the strength of its HTTP
Signature alone, without per-request admin approval.  The procedure
relies on the home server's existing role as the Authentication Service
for its own users and therefore introduces no additional trust
assumption.  Because admin clients verify that a rejoin only replaces
leaves whose OCM Addresses name the requesting server and that are
already present in the ratchet tree, a rejoin cannot admit a new party.

**Admin liveness and removal latency.** A Remove proposal takes
cryptographic effect only when an admin client commits it.  Removing
another member additionally requires explicit admin approval, so the
revocation latency for a membership change is bounded by admin
availability.  Groups SHOULD appoint multiple admins, on multiple Member
Servers, to keep this window small and to avoid stalling group
operations when a single admin is offline.  The same bound applies to
the post-compromise security provided by Update proposals, which only
take effect once committed.

**Application message ordering.** Per [RFC9420] Section 15.2, sending
servers MUST apply a new epoch secret before encrypting any application
data.  `MLS_APPLICATION` messages carrying re-wrapped keys MUST be sent
only after the sending server has processed the corresponding
`MLS_COMMIT`.

**Ordering and the DS.** All ordering in this protocol derives from
MLS-authenticated metadata: Commits are ordered by the epoch they
advance, and FK updates by the `(epoch, generation)` of the enclosing
`PrivateMessage`.  No unauthenticated transport counter is relied upon.
Servers in the DS role can still delay, drop, or selectively withhold
messages, but cannot reorder them undetectably or forge them, consistent
with the MLS threat model ([RFC9420] Section 16.9).

**Reinitialisation continuity.** A reinitialisation Welcome is accepted
only with a resumption PSK from the old group's final epoch and after
verification of the old group's ReInit Commit and of membership
preservation ({{reinit}}).  A party that was not a member of the old
group's final epoch cannot produce that PSK, so the binding between a
group's OCM Address and its MLS group state cannot be hijacked through a
forged reinitialisation.

**Handshake message confidentiality.** Proposals and Commits are sent as
PublicMessage, so group operations are visible to the servers that
handle them.  The MLS architecture [RFC9750] recommends encrypting
handshake messages to hide membership changes and signatures from the
Delivery Service; this protocol deliberately departs from that
recommendation because the servers performing the DS role must know the
group's membership anyway: sending servers derive notification
recipients from the ratchet tree, and receiving servers resolve
community shares to their local users.  No information is exposed to
those servers beyond what their OCM duties already require, and
transport protection (TLS and HTTP Signatures [RFC9421]) prevents
exposure to outside observers.  Application Messages, which carry key
material, are always encrypted as PrivateMessage.

**Group membership and admin enumeration.** The ratchet tree contains
the OCM Address of every group member, and the GroupContext contains the
group's admin set.  This information forms part of the MLS group state
and its changes are conveyed in public handshake messages.  Every group
member and every Member Server can therefore enumerate all members and
admins of the group and observe membership and admin-set changes over
time.  This is an accepted privacy trade-off inherent to this design:
servers need the membership information to route shares and
notifications, resolve community shares to local users, and enforce
admin policy.  Federated groups do not provide anonymous membership or
hidden administrator roles.  An invitation ({{member-invitations}})
discloses the group identifiers and the inviting admin's OCM Address
to the invited user and their home server.  The protocol does not
expose the full roster to servers outside the group, although a member
or Member Server can disclose it.  Transport protection prevents
exposure to outside observers in transit.

**Admin set integrity.** The admin set and the group's OCM Address are
carried as OCM Community Component data in the GroupContext
({{admin-set}}), so they are covered by the MLS confirmation tag and
agreed upon by all members of every epoch.  A malicious server cannot
unilaterally appoint admins or seize the Group Owner Server role;
changing the admin set requires an `AppDataUpdate` proposal in a Commit
constructed by an existing admin client.

**Post-compromise security.** Member Servers SHOULD periodically rotate
their users' leaf keys via Update proposals to maintain post-compromise
security ([RFC9420] Section 16.6).  Members that do not update SHOULD
eventually be removed from the group.

**Key material deletion.** Security-sensitive values MUST be deleted as
soon as they are consumed, per [RFC9420] Section 9.2.  In particular,
the OCM component export secret and intermediate values used to derive
the Group Key MUST NOT be retained after the Group Key has been derived.

**KeyPackage reuse.** KeyPackages MUST be one-time use, except for a
designated last resort KeyPackage used when a user's single-use
KeyPackages are exhausted ([RFC9420] Section 16.8).  Servers MUST remove
a KeyPackage that has been consumed, and SHOULD rate-limit KeyPackage
requests to make exhaustion attacks impractical.

**KeyPackage request authentication.** The `senderDomain` parameter on a
KeyPackage request is not authenticated until the request signature has
been verified.  Implementations MUST use it only as a key-selection
hint before verification and MUST apply the network access restrictions
of the OCM Discovery process when retrieving the Discovery document and
JWK Set.  Nonce replay detection prevents a captured signed request from
consuming another KeyPackage.  It does not prevent an authenticated but
malicious OCM Server from making fresh requests, so implementations
SHOULD also rate-limit requests by verified `senderDomain` and `userId`.

**User enumeration.** A server MUST only reply to HTTPS GET requests
signed and verified as specified in {{keypackage-distribution}} and
SHOULD implement rate limiting and other access control methods on the
`<endPoint>/mls/key-packages` endpoint to avoid user enumeration.

**Group state retrieval.** The ratchet trees and Commits that Admin
Servers serve ({{group-state}}) are the public group state that every
Member Server holds and that handshake messages already expose to it.
They are served only to servers named in a leaf credential of the
requested epoch, under the same authentication as KeyPackage requests,
and requests from any other server are indistinguishable from requests
for an unknown group, so nothing is disclosed to servers outside the
group.  Integrity does not rest on the serving server: a retrieved tree
is verified against the `tree_hash` in the GroupInfo ([RFC9420] Section
12.4.3.3) and retrieved Commits are verified like broadcast ones.  A
serving server can withhold state, which delays a join or a catch-up
but cannot cause invalid state to be accepted; the requester turns to
another Admin Server or to the rejoin procedure ({{rejoin}}).

## Underlying Security Specifications

Post-quantum confidentiality from an ML-KEM-containing suite protects
new epochs against harvest-now-decrypt-later attacks, subject to the
security of the selected hybrid KEM.  Post-quantum authentication also
requires an ML-DSA signature suite and a trustworthy binding between
each credential and its OCM Address.

Fresh Updates and Commits continue to be necessary for forward
secrecy and post-compromise security.  The size of KeyPackages and
ratchet-trees, as well as signature verification cost rise
substantially, so servers need bounded requests, rate limits and
adequate reverse proxy header and message limits.

TLS, PKI, Discovery and JWKS trust remain outside the OCM-level PQC
requirement.

This specification relies on the base Open Cloud Mesh protocol [OCM],
the Messaging Layer Security protocol [RFC9420], the safe application
interface and component model in [ietf-mls-extensions], HTTP Message
Signatures [RFC9421], and JSON Web Keys and JWK Sets [RFC7517].  All
security considerations in those specifications apply to implementations
of this protocol.  The security and privacy considerations of the MLS
architecture [RFC9750] also apply.

Implementations using Virtual Clients additionally need to follow all
security considerations of [ietf-mls-virtual-clients], as required
above.  Implementations encrypting content need to follow the security
considerations of [RFC9052], [RFC9053] or [LIBSODIUM-SECRETSTREAM], as
applicable.

# IANA Considerations

The OCM Community Component defined in {{admin-set}} is to be
registered in the "MLS Component Types" registry defined by
[ietf-mls-extensions]:

- Value: 0x0006 (suggested)
- Name: ocm_community
- Where: GC, ES
- Recommended: N
- Reference: This document

The MLS Exporter label `"ocm-group-key"` used in the Group Key
Derivation section is to be registered in the "MLS Exporter Labels"
registry defined in [RFC9420] Section 17.8, to avoid collisions with
other applications using the MLS Exporter:

- Label: "ocm-group-key"
- Recommended: N
- Reference: This document

The GroupContext extension `ocm_servers_federation` defined in
{{servers-federation-state}} is to be registered in the "MLS Extension
Types" registry defined in [RFC9420] Section 17.3:

- Value: TBD
- Name: ocm_servers_federation
- Message(s): GC
- Recommended: N
- Reference: This document

The following notification types are to be registered in the "OCM
Notification Types" registry defined in [OCM], within the "Open Cloud
Mesh (OCM) Parameters" group:

~~~
   +=====================+===========+===============+
   | Notification Type   | Scope     | Reference     |
   +=====================+===========+===============+
   | MLS_INVITE          | Recipient | This document |
   | MLS_INVITE_RESPONSE | Recipient | This document |
   | MLS_WELCOME         | Recipient | This document |
   | MLS_PROPOSAL        | Recipient | This document |
   | MLS_COMMIT          | Recipient | This document |
   | MLS_APPLICATION     | Recipient | This document |
   | MLS_REJOIN          | Recipient | This document |
   +=====================+===========+===============+
~~~

The following entry is to be registered in the "OCM Share Types"
registry defined in [OCM], within the "Open Cloud Mesh (OCM)
Parameters" group:

~~~
   +============+===============+
   | Share Type | Reference     |
   +============+===============+
   | community  | This document |
   +============+===============+
~~~

The following entries are to be registered in the "OCM Share Payloads"
registry defined in [OCM], within the "Open Cloud Mesh (OCM)
Parameters" group.  They extend the existing "webdav", "webapp", and
"ssh" protocols to the "community" share type; the wire format of the
share payload for these combinations is completely specified by this
document together with [OCM] (see {{share-creation}}).  These
registrations do not modify the protocols' own registrations:

~~~
   +===============+============+=====================+===============+
   | Resource Type | Share Type | Protocols           | Reference     |
   +===============+============+=====================+===============+
   | file          | community  | webdav, webapp, ssh | This document |
   | folder        | community  | webdav, webapp, ssh | This document |
   +===============+============+=====================+===============+
~~~

The following entries are to be registered in the "OCM Encryption
Schemes" registry defined in [OCM], within the "Open Cloud Mesh (OCM)
Parameters" group:

~~~
   +=========+============+===============+
   | Scheme  | Share Type | Reference     |
   +=========+============+===============+
   | ocm-pgp | community  | This document |
   | ocm-mls | community  | This document |
   +=========+============+===============+
~~~


# Open Issues

This section collects open design issues and shall be removed before
publication.

- **Application Message batching.** The frequency and batching of
`MLS_APPLICATION` messages carrying wrapped FKs needs to be defined.
Since every epoch transition triggers a re-wrap of every shared
resource's FK ({{fk-rewrap}}), batching is load-bearing when many shares
exist and epoch transitions are frequent.

# Changes

This section collects the changes with respect to the previous
version in the IETF datatracker.  It is meant to ease the review
process and it shall be removed when going to RFC last call.
The complete changelog is updated in the OCM-API GitHub repository.

## WG Version 02
* Added `MLS_INVITE` and `MLS_INVITE_RESPONSE` for obtaining a user's
  consent before adding them to a federated group.
* Specified Servers Federation groups: an MLS group whose members are
  the OCM Servers of a Federation, providing the cryptographically
  guaranteed Directory Service model of [OCM].  One leaf per member
  server, a credential identifying the server by the same URL its
  directory entry uses, a new `ocm_servers_federation` GroupContext
  extension, and Add and Remove Commits as the membership changes.
  The existing group machinery - admin set, failover, leaf updates,
  rejoin and reinitialisation - is reused unchanged.
* Specified that the Welcome of a Servers Federation group omits the
  ratchet tree, which the admitted server retrieves from a Federation
  Admin Server as for other groups.
* Added a `serverId` selector to the KeyPackage endpoint, for the
  server-level MLS client of a Servers Federation group, and specified
  the corresponding credential validation.
* Reused the `MLS_*` notification types for Servers Federation groups,
  with `resourceType` set to `federation` and a `federationId` in the
  `notification.federation` object, as the discriminator between the
  two kinds of group.
* Renamed the share type for federated groups of users from
  `federation` to `community`, which this document now registers, as
  `federation` is registered by [OCM] as the resource type of a
  Federation of OCM Servers.
  The `MLS_*` notifications for federated groups of users accordingly
  carry `shareType` `community` and a `notification.community`
  object.  The corresponding share payload registrations are kept.
* Removed the ratchet tree from the Welcome; newly added Member Servers
  retrieve it from an Admin Server.  Added retrieval of missed Commits
  from Admin Servers, closing the Commit retransmission open issue.
* Specified the 401 response for requests that fail authentication.

## WG Version 01
* Added authenticated requester discovery for KeyPackage requests while
  keeping the HTTP Message Signature `keyid` opaque.
* Added nonce replay protection and request-bound response signatures
  for KeyPackage distribution.
* Replaced the OCM-specific GroupContext extension and exporter label
  with the application component model and safe exporter defined by
  [ietf-mls-extensions].

## WG Version 01
* Added authenticated requester discovery for KeyPackage requests while
  keeping the HTTP Message Signature `keyid` opaque.
* Added nonce replay protection and request-bound response signatures
  for KeyPackage distribution.

## WG Version 00
* First Working Group version, adopted by the OCM Working Group.

## Individual Submission Version 02
* Following the introduction of an `encryption` object for Shares in
  Version 07 of [OCM] and a corresponding IANA Registry, this document
  has been adapted and corresponding registry entries have been added.

## Individual Submission Version 01
* Following the introduction of IANA Registries in Version 06 of [OCM],
  all registry entries related to the `federation` share type have been
  introduced in this document.

# References

## Normative References

[OCM] Lo Presti, G., de Jong, M.B., Baghbani, M. and Nordin, M.  "[Open
Cloud
Mesh](https://datatracker.ietf.org/doc/draft-ietf-ocm-open-cloud-mesh/)",
Work in Progress, Internet-Draft.

[ietf-mls-virtual-clients] Alwen, J., Kohbrok, K., McMillion, B.,
Mularczyk, M. and Robert, R.  "[MLS Virtual
Clients](https://datatracker.ietf.org/doc/html/draft-ietf-mls-virtual-clients-01)",
Work in Progress, Internet-Draft, draft-ietf-mls-virtual-clients-01.

[ietf-mls-extensions] Robert, R.  "[The Messaging Layer Security (MLS)
Extensions](https://datatracker.ietf.org/doc/html/draft-ietf-mls-extensions-11)",
Work in Progress, Internet-Draft, draft-ietf-mls-extensions-11.

[ietf-mls-pq-ciphersuites] Mahy, R. and Barnes, R. "[ML-KEM and Hybrid
Cipher Suites for Messaging Layer Security (MLS)](
https://datatracker.ietf.org/doc/draft-ietf-mls-pq-ciphersuites/)",
Work in Progress, Internet-Draft, draft-ietf-mls-pq-ciphersuites-09.

[ietf-hpke-pq] Barnes, R. and Connolly, D. "[Post-Quantum and
Post-Quantum/Traditional Hybrid Algorithms for HPKE](
https://datatracker.ietf.org/doc/draft-ietf-hpke-pq/)",
Work in Progress, Internet-Draft, draft-ietf-hpke-pq-05.

[RFC2119] Bradner, S.  "[Key words for use in RFCs to Indicate
Requirement Levels](https://datatracker.ietf.org/doc/html/rfc2119)",
March 1997.

[RFC4648] Josefsson, S.  "[The Base16, Base32, and Base64 Data
Encodings](https://datatracker.ietf.org/doc/html/rfc4648)", October
2006.

[RFC7517] Jones, M., "[JSON Web Key
(JWK)](https://datatracker.ietf.org/doc/html/rfc7517)", May 2015.

[RFC8174] Leiba, B.  "[Ambiguity of Uppercase vs Lowercase in RFC 2119
Key Words](https://datatracker.ietf.org/html/rfc8174)", May 2017.

[LIBSODIUM-SECRETSTREAM] The Sodium crypto library,
"[Encrypted streams and file encryption](
https://github.com/jedisct1/libsodium-doc/blob/401182f5abd9aa08f4b0f5d578a866aae2376f0a/secret-key_cryptography/secretstream.md)",
revision 401182f5abd9aa08f4b0f5d578a866aae2376f0a,
9 December 2026.

[RFC9052] Schaad, J.  "[CBOR Object Signing and Encryption (COSE):
Structures and Process](https://www.rfc-editor.org/rfc/rfc9052)",
August 2022.

[RFC9053] Schaad, J.  "[CBOR Object Signing and Encryption (COSE):
Initial Algorithms](https://www.rfc-editor.org/rfc/rfc9053)",
August 2022.

[RFC9420] Barnes, R., Beurdouche, B., Robert, R., Millican, J., Omara,
E. and Cohn-Gordon, K.  "[The Messaging Layer Security (MLS)
Protocol](https://datatracker.ietf.org/doc/html/rfc9420)", July 2023.

[RFC9421] Backman, A., Richer, J. and Sporny, M.  "[HTTP Message
Signatures](https://datatracker.ietf.org/doc/html/rfc9421)", February
2024.

## Informative References

[RFC3552] Rescorla, E. and Korver, B.  "[Guidelines for Writing RFC Text
on Security
Considerations](https://datatracker.ietf.org/doc/html/rfc3552)", BCP 72,
July 2003.

[RFC4918] Dusseault, L. M.  "[HTTP Extensions for Web Distributed
Authoring and
Versioning](https://datatracker.ietf.org/doc/html/rfc4918)", June 2007.

[RFC9750] Beurdouche, B., Rescorla, E., Omara, E., Inguva, S. and Duric,
A.  "[The Messaging Layer Security (MLS)
Architecture](https://datatracker.ietf.org/doc/html/rfc9750)", April
2025.

# Acknowledgements

This work builds on the Open Cloud Mesh specification and the
discussions in the OCM community. In addition valuable feedback
was received from the IETF MLS Working Group and in particular from
Britta Hale, Konrad Kohbrok and Rohan Mahy.

Work on this document has been funded by [Sovereign Tech Agency][sta]
through the [Tech Fund][sta-fund], with a specific [project][sta-ocm].

[sta-ocm]: https://www.sovereign.tech/tech/open-cloud-mesh

[sta-fund]: https://www.sovereign.tech/programs/fund

--- back
