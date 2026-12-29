---
title: 'Open Cloud Mesh'
docname: draft-ietf-ocm-open-cloud-mesh-09
category: std

ipr: trust200902
area: Applications and Real-Time
keyword: Internet-Draft

stand_alone: yes
stream: IETF

author:
  - ins: G. Lo Presti
    name: Giuseppe Lo Presti
    organization: CERN
    email: giuseppe.lopresti@cern.ch
    uri: https://cern.ch/lopresti

  - ins: M.B. de Jong
    name: Michiel de Jong
    organization: Ponder Source
    email: michiel@pondersource.org
    uri: https://pondersource.com

  - ins: M. Baghbani
    name: Mahdi Baghbani
    organization: Ponder Source
    email: mahdi@pondersource.org
    uri: https://pondersource.com

  - ins: M. Nordin
    name: Micke Nordin
    organization: SUNET
    email: kano@sunet.se
    uri: https://code.smolnet.org/micke

--- abstract

Open Cloud Mesh (OCM) is a server federation protocol that is used to
notify a Receiving Party that they have been granted access to some
Resource.  It has similarities with authorization flows such as
OAuth, as well as with social internet protocols such as ActivityPub
and email.

A core use case of OCM is when a user (e.g., Alice on System A) wishes
to share a resource (e.g., a file) with another user (e.g., Bob on
System B) without transferring the resource itself or requiring Bob to
log in to System A.

While this scenario is illustrative, OCM is designed to support a
broader range of interactions, including but not limited to file
transfers.

Open Cloud Mesh handles interactions only up to the point where the
Receiving Party is informed of their access to the Resource.  Actual
Resource access is subsequently managed by other protocols, such as
WebDAV.

--- middle

# Introduction

Open Cloud Mesh was initially conceived of in 2015 and has been deployed
since 2016.  OCM has been implemented by several platforms, including
CERNBox, Nextcloud, OpenCloud, ownCloud, and Seafile.

The goal of OCM is to provide a secure, scalable, and flexible
infrastructure for securely sharing and collaborating on resources and
has seen wide adoption, not least in the academic sector.

The core idea of OCM is to make it simple for users to do the right
thing.  This is achieved by providing a protocol that abstracts away
security and authentication details from the users to the servers acting
on behalf of the users.  Another important point of the protocol is the
invitation mechanism that lets users connect over established human
relationships and use those connections to establish contact between
their respective OCM servers.

# Terms

The key words "MUST", "MUST NOT", "REQUIRED", "SHALL", "SHALL
NOT", "SHOULD", "SHOULD NOT", "RECOMMENDED", "NOT RECOMMENDED",
"MAY", and "OPTIONAL" in this document are to be interpreted as
described in BCP 14 [RFC2119] [RFC8174] when, and only when,
they appear in all capitals, as shown here.

We define the following concepts, with some non-normative references to
related concepts from OAuth [RFC6749] and elsewhere:

* __Collection__ - A grouping of one or more Resources whose membership
  and semantics are defined by the Sending Server.  The Resources MAY
  be at different locations and have different Resource types.
* __Community__ - A loosely coupled group of users spanning multiple
  OCM Servers, and that MAY act as the Receiving Party of a Share,
  identified by the `community` share type and specified in
  [OCM-MLS].  It is not to be confused with a Federation, which is a
  group of OCM Servers.
* __Directory Endpoint__ - The URL, advertised in the
  `directoryEndPoint` field of the OCM API Discovery response, at which
  an OCM Server exposes the Federations it is a member of, along with
  their membership.
* __Directory Service__ - The function that exposes the membership of
  one or more Federations, either as a third-party service or as a
  Directory Endpoint of each OCM Server that is a member of a
  Federation (see [Directory Service](#directory-service)).
* __Discoverable Server__ - A server that tries to supply information in
  OCM API Discovery.
* __Discovering Server__ - A server that tries to obtain information in
  OCM API Discovery.
* __Federation__ - A group of OCM Providers that have established
  mutual trust and agree on certain policies for interaction.  A
  Federation is facilitated by a Directory Service, and an OCM Provider
  MAY be a member of multiple Federations.
* __FQDN__ - Fully Qualified Domain Name, such as `"cloud.example.org"`.
* __Invite Acceptance Gesture__ - Gesture from the Invite Receiver to
  the Invite Receiver OCM Server, supplying the Invite Token as well as
  the OCM Address of the Invite Sender, effectively allowlisting the
  Invite Sender OCM Server for sending Share Creations to the Invite
  Receiver OCM Server.
* __Invite Acceptance Request__ - API call from the Invite Receiver OCM
  Server to the Invite Sender OCM Server, supplying the Invite Token as
  well as the OCM Address of the Invite Receiver, effectively
  allowlisting the Invite Sender OCM Server for sending Share Creations
  to the Invite Receiver OCM Server.
* __Invite Acceptance Response__ - HTTP response to the Invite
  Acceptance Request.
* __Invite Creation Gesture__ - Gesture from the Invite Sender to the
  Invite Sender OCM Server, resulting in the creation of an Invite
  Token.
* __Invite Message__ - Out-of-band message used to establish contact
  between parties and servers in the Invite Flow, containing an Invite
  Token (see below) and the Invite Sender's OCM Address.
* __Invite Receiver__ - The party receiving an Invite, identified by its
  OCM Address.
* __Invite Receiver OCM Server__ - The server holding an address book
  used by the Invite Receiver, to which details of the Invite Sender are
  to be added.
* __Invite Sender__ - The party sending an Invite, identified by its
  OCM Address.
* __Invite Sender OCM Server__ - The server holding an address book
  used by the Invite Sender, to which details of the Invite Receiver are
  to be added.
* __Invite String__ - An Invite Token and the Invite Sender OCM Server
  Address joined by an `@`-sign, then encoded using base64url (the URL-
  and filename-safe alphabet defined in [RFC4648], Section 5) with
  padding omitted.
* __Invite Token__ - A hard-to-guess string used in the Invite Flow,
  generated by the Invite Sender OCM Server and linked uniquely to the
  Invite Sender's OCM Address.
* __OCM Address__ - identifies a user or group "at" an OCM Server.
  The OCM Address contains a server specific Party identifier, a host
  locating the OCM Server and an optional port.  The OCM Address is not
  a URI as it does not have scheme and the identifier may contain
  reserved characters:

      ocm-address = identifier "@" host [ ":" port]

  "identifier" is a non-empty, opaque, case-sensitive UTF-8 string.  It
  is separated from the host by the last "@" in the OCM Address.  It is
  possible to have multiple @-signs in a OCM-address, e.g. when an email
  address is the local part of the address like
  `nomen.nescio@example.org@cloud.example.org`.
  "host" is an IP literal encapsulated within square brackets, an IPv4
  address in dotted decimal form, or a registered name as described in
  [RFC3986]:

      host = IP-literal / IPv4address / reg-name

  The optional port subcomponent can be used to specify a port to use
  for discovery (see Discovery Process).
  The OCM Server MUST be discoverable at the given host and optional
  port via the Well-Known [RFC8615] path `/.well-known/ocm`.  The OCM
  Address MUST NOT contain a path.
* __OCM Server Address__ - The server part of an OCM Address:
  its host and optional port, without an identifier or `@`.  It has no
  scheme, path, query or fragment.  For example, `cloud.example.org`,
  `cloud.example.org:8443`, `192.0.2.1` or `[2001:db8::1]:8443`.
  Server addresses MUST be compared as complete strings after
  lowercasing, preserving explicit ports and all other spelling.
  OCM Addresses use this comparison for their server part and compare
  identifiers byte for byte.  An implementation MUST NOT strip a
  scheme, infer a port, resolve a name or rewrite an IP spelling to
  make identities match.  Invalid input MUST be rejected before use;
  an address that cannot be used for discovery MUST fail rather than
  select another server.  Discovered endpoint URLs locate services;
  they do not change the server's identity.
* __OCM API Discovery__ - Process of evaluating properties of a Remote
  Resource, after establishing contact with an OCM Server.
* __OCM Notification__ - A message from the Receiving Server to the
  Sending Server or vice versa, using the OCM Notifications endpoint.
* __OCM Server__ - A server that has the OCM Provider function.
* __OCM Server Administrator__ - The person or team operating an OCM
  Server, responsible for its trust configuration, including the
  Federations the OCM Server is a member of.  In the peer-announced
  Directory Service model, the Administrator's agreement is the trust
  anchor for any change of Federation membership.
* __Receiving Party__ - A person, group or party who is granted access
  to the Resource through the Share; similar to "Requesting Party / RqP"
  in OAuth-UMA, identified by its OCM Address.
* __Receiving Server__ - The server that:
  - receives Share Creations (see below),
  - actively or passively notifies the receiving user or group of any
    incoming Share Creation,
  - acts as an API client, allowing the receiving user to access the
    Resource through an API (e.g., WebDAV [RFC4918]) of the sending
    server.
* __Remote Resource__ - A Resource provided by the Sending Server.
* __Resource__ - The piece of data or interaction to which access is
  being granted, including but not limited to: a file or folder, a video
  call, a contact, a printer queue, etc.
* __Sending Gesture__ - A user interface interaction from the Sending
  Party to the Sending Server, conveying the intention to create a
  Share.
* __Sending Party__ - A person or party who is authorized to create
  Shares; similar to "Resource Owner" in OAuth [RFC6749], identified by
  its OCM Address.
* __Sending Server__ - The server that:
  - holds the Resource ("file server" or "Entreprise File Sync and Share
  (EFSS) server" role),
  - provides access to it (by exposing at least one "API"),
  - takes the decision to create the Share based on user interface
    gestures from the Sending Party (the "Authorization Server" role in
    OAuth [RFC6749]),
  - takes the decision about authorizing attempts to access the Resource
    (the "Resource Server" role in OAuth [RFC6749]),
  - sends out Share Creations when appropriate (see below).
* __Share__ - A policy rule stating that certain actors have specific
  access rights to a Resource; it MAY also refer to a record in a
  database representing this rule.
* __Share Creation__ - The addition of a Share to the database state of
  the Sending Server, in response to a successful Sending Gesture or for
  another reason.
* __Share Creation__ - A server-to-server request from the sending
  server to the receiving server, notifying the receiving server that a
  Share has been created.
* __Share Name__ - A human-readable string, provided by the Sending
  Party or the Sending Server, to help the Receiving Party understand
  which Resource the Share grants access to.
* __Share Permissions__ - protocol-specific allowances granted to the
  Receiving Party on the modes of accessing the Resource.
* __Share Requirements__ - Protocol-specific restrictions on the modes
  of accessing the Resource.
* __Shared Resource__ - A Resource shared by an OCM Server, becoming a
  Remote Resource if accepted by the Invite Receiver OCM Server.
* __Sharing User__ - A user providing access to a Resource through a
  Share.
* __Trusted Server__ - An OCM Server that is considered trustworthy by
  another OCM Server, based on out-of-band information, federation
  membership or prior interactions, SHOULD be recorded in an internal
  registry of trusted servers, that SHOULD be updated over time based
  on new information.  The registry SHOULD include the
  trusted server's OCM Server Address and the public keys
  (JWK Set [RFC7517]) used for HTTP Message Signatures.  It MAY
  also include additional metadata such as the inviteAcceptDialog URL
  or supported capabilities.
* __WAYF Page__ - A Where-Are-You-From page is a discovery service used
  to identify the OCM Server of an Invite Receiver.


## Functions

Open Cloud Mesh defines distinct functions.  It is not necessary for an
implementation to provide all of them.  In fact, it may be useful to
have separate implementations for different functions.

### OCM Provider

An OCM Provider is an entity that can take on the two _roles_ of a
_Sending Server_ and a _Receiving Server_.  An OCM Provider MUST be a
_Discoverable Server_ and SHOULD be able to receive _Notifications_.

### OCM Directory Service

An OCM Directory Service is a function that exposes information about
one or more _Federations_ of OCM Providers.  It MAY be provided by a
third-party service on behalf of the members of a Federation, or by
each OCM Provider that is a member of a Federation, at its _Directory
Endpoint_.  See [Directory Service](#directory-service).

## Roles

Open Cloud Mesh defines two distinct roles that an OCM Provider MUST
take on: the _Sending Server_ role and the _Receiving Server_ role.

### Sending Server

A Sending Server is an OCM Provider that holds Resources and exposes
APIs to allow access to them.  It allows its users to create _Shares_
to give other users access to those Resources.  A Sending Server MAY
provide its users with the ability to generate _Invites_ to establish
contact with other users on other OCM Providers.  When doing so it MAY
provide a _WAYF Page_ to facilitate the Invite Flow.  The WAYF page MAY
be limited to a set of trusted OCM Providers, for instance those in the
same _Federation_.

### Receiving Server

A Receiving Server is an OCM Provider that receives _Share_ Creation
Notifications from Sending Servers, notifies its users about incoming
_Shares_, and acts as an API client to allow its users to access Remote
Resources.  It MAY provide its users with an _Address Book_ of
_Contacts_ and the ability to accept _Invites_.

In Appendix C, an object model is presented as a non-normative guide for
implementers to understand the relationships between these terms.

# General Flow

The lifecycle of an Open Cloud Mesh Share starts with prerequisites such
as establishing trust, establishing contact, and discovery of the remote
OCM Server.

The share creation involves the Sending Party making a Sending Gesture
to the Sending Server, and the Sending Server preparing the Share and
sending a Share Creation to the Receiving Server.

After this, the Receiving Server MAY notify the Receiving Party and/or
the Sending Server, and will act as an API client through which the
Receiving Party can access the Resource.  The Receiving Party or
the Sending Party MAY then update or delete the Share: the respective
Server MAY send a Notification to the other party about the change.

In what follows all the related flows are detailed.  [OpenAPI] contains
a description of the whole protocol in OpenAPI format.

# Establishing Contact

Before the Sending Server can send a Share Creation to the Receiving
Server, it MUST establish the Receiving Party's OCM Address (containing
the Receiving Party's identifier and the Receiving Server's OCM Server
Address), among other things.  Some steps may preceed the Sending
Gesture, allowing the Sending Party to establish (with some level of
trust) the OCM Address of the Receiving Party.  In other cases,
establishing the OCM Address of the Receiving Party happens as part of
the Sending Gesture.

## Direct Entry

The simplest way for this is if the Receiving Party shares their OCM
Address with the Sending Party through some out-of-band means, and the
Sending Party enters this string into the user interface of the Sending
Server, by means of typing or pasting into an HTML form, or clicking a
link to a URL that includes the string in some form.

## Public Link Flow

An interface for anonymously viewing a Resource on the Sending Server
MAY allow any internet user to type or paste an OCM address into an HTML
form, as a Sending Gesture.  This means that the Sending Party and the
Receiving Party could be the same person, so contact between them does
not need to be explicitly established.

## Public Invite Flow

Similarly, an interface on the Sending Server MAY allow any internet
user to type or paste an OCM address into an HTML form, as a Sending
Gesture for a given Resource, without itself providing a way to access
that particular Resource.  A link to this interface could then for
instance be shared on a mailing list, allowing all subscribers to
effectively request access to the Resource by making a Sending Gesture
to the Sending Server with their own OCM Address.

## Invite Flow

### Rationale

Many methods for establishing contact allow unsolicited contact with the
prospective Receiving Party whenever that party's OCM Address is known.
The Invite Flow requires the Receiving Party to explicitly accept it
before it can be used, which establishes bidirectional trust between the
two parties involved.

OCM Servers MAY enforce a policy to only accept Shares between such
trusted contacts, or MAY display a warning to the Receiving Party when a
Share Creation from an unknown Sending Party is received

### Steps

* the Invite Sender OCM Server generates a unique Invite Token and helps
  the Invite Sender to create the Invite Message
* the Invite Sender uses some out-of-band communication to send the
  Invite Message, containing the Invite Token and the Invite Sender OCM
  Server Address, to the Invite Receiver
* the Invite Receiver navigates to the Invite Receiver OCM Server and
  makes the Invite Acceptance Gesture.  This step MAY be facilitated if
  the Invite Sender OCM Server implements a WAYF Page, such that the
  Invite Message would include a link to it for the Invite Receiver to
  navigate to: the Invite Receiver would then be able to indicate their
  OCM Server and proceed with the Invite Acceptance Gsture without
  manually copying the Invite Token.
* the Invite Receiver OCM Server discovers the OCM API of the Invite
  Sender OCM Server using generic OCM API Discovery (see section below)
* the Invite Receiver OCM Server sends the Invite Acceptance Request to
  the Invite Sender OCM Server


### Invite Acceptance Request Details

Whereas the precise syntax of the Invite Message and the Invite
Acceptance Gesture will differ between implementations, the Invite
Acceptance Request MUST be a HTTP POST request:

* to the `/invite-accepted` path in the Invite Sender OCM Server's OCM
  API
* using `application/json` as the `Content-Type` HTTP request header
* its request body containing a JSON document representing an object
  with the following string fields:
  - REQUIRED: `recipientProvider` - OCM Server Address of the Invite
    Receiver.
  - REQUIRED: `token` - The Invite Token.  The Invite Sender OCM Server
    SHOULD recall which Invite Sender OCM Address this token was linked
    to.
  - REQUIRED: `userID` - The Invite Receiver's identifier at their OCM
    Server.
  - REQUIRED: `email` - Non-normative / informational; an email address
    for the Invite Receiver.  Its domain need not match the
    OCM Server Address.
  - REQUIRED: `name` - Human-readable name of the Invite Receiver, as a
    suggestion for display in the Invite Sender's address book
* using TLS

When HTTP Message Signatures are available, the Invite Acceptance
Request MUST be signed and verified as described in [HTTP Message
Signatures](#http-message-signatures).  As the Invite flow establishes
the trust that later exchanges rely on, implementations SHOULD NOT use
it unless signing is available.

The Invite Receiver OCM Server SHOULD apply its own policies for
trusting the Invite Sender OCM Server before making the Invite
Acceptance Request.

Since the Invite Flow does not require either Party to type or remember
the `userID`, this string does not need to be human-memorable.  Even if
the Invite Receiver has a memorable username at the Invite Receiver OCM
Server, this `userID` that forms part of their OCM Address does not need
to match it.

Also, a different `userID` could be given out to each contact, to avoid
correlation of identities.

If the Invite Sender OCM Server implements a WAYF Page, such a page MAY
include a fixed list of servers, in addition to, or instead of, a
free-text input where any OCM Server can be entered.  This is especially
useful if the Invite Sender is part of a federation of associated OCM
Servers.  In order to populate the list of associated OCM Servers, the
Invite Sender's server MAY make use of a Directory Service, which is
expected to follow the specification detailed in the
[Directory Service](#directory-service) section.

Implementors that provide a WAYF Page SHOULD make the URL for the API
endpoint of such a Directory Service configurable, allowing the OCM
Server to be part of a network of associated OCM Servers.  The
configuration mechanism MAY allow an OCM Server to be part of multiple
Federations, thus displaying a union of multiple lists in its WAYF
Page.

### Invite Acceptance Response Details

The Invite Acceptance Response SHOULD be a HTTP response:

* in response to the Invite Acceptance Request
* using `application/json` as the `Content-Type` HTTP response header
* its response body containing a JSON document representing an object
  with the following string fields:
  - REQUIRED: `userID` - the Invite Sender's identifier at their OCM
    Server
  - REQUIRED: `email` - non-normative / informational; an email address
    for the Invite Sender.  Its domain need not match the
    OCM Server Address
  - REQUIRED: `name` - human-readable name of the Invite Sender, as a
    suggestion for display in the Invite Receiver's address book

A 200 response status means the Invite Acceptance Request was
successful.
A 400 response status means the Invite Token is invalid or does not
exist.
A 401 response status means the requesting server could not be
authenticated (see [Authentication
Challenge](#authentication-challenge)).
A 403 response status means the responding server refuses the request
because it does not trust the requesting server.
A 409 response status means the Invite was already accepted.

Before processing the Invite Acceptance Request and sending the Invite
Acceptance Response, the Invite Sender OCM Server SHOULD apply its own
policies for trusting the Invite Receiver OCM Server.  Any HTTP
Signature on the request is verified as described in [HTTP Message
Signatures](#http-message-signatures).

As with the `userID` in the Invite Acceptance Request, the one in the
Response also doesn't need to be human-memorable, doesn't need to match
the Invite Sender's username at their OCM Server.

### Addition into address books

Following these step, both servers MAY display the `name` of the other
party as a trusted or allowlisted contact, and enable selecting them as
a Receiving Party.  OCM Servers MAY enforce a policy to only accept
Share Creations from such trusted contacts, or MAY display a warning to
users when a Share Creation from an unknown party is received.

Both servers MAY also allowlist each other as a server with which at
least one of their users wishes to interact.

In addition, if the identity provider of either server supports the
registration of external users, it may happen that the just received
email contact from the other party matches an external user already
known in the local identity provider, and therefore already present in
the address book.  In such a case, implementers MAY support linking of
the two identities belonging to that same user, so that when a Share
Creation gesture is made to that recipient, both a regular share and an
OCM Share Creation are issued.

Note that Invites act symmetrically, so once contact has been
established, both the Invite Sender and the Invite Receiver MAY take on
either the Sending Party or the Receiving Party role in subsequent
Share Creation events.

Both parties MAY delete the other party from their address book at any
time without notifying them.

### Invite format
To accept an invite, two pieces of information are required: a `token`
and a `provider`.  There are two recognized formats:

* **Invite string format:**
  The token and the provider's OCM Server Address, joined by an `@`
  sign and then
  encoded using base64url (the URL- and filename-safe alphabet defined
  in [RFC4648], Section 5) with padding omitted.  Example:

  If the `token` is `a55a966e-15c1-4cb9-a39d-4e4c54399baf` and the
  `provider` is `cloud.example.org`, the combined string is
  `a55a966e-15c1-4cb9-a39d-4e4c54399baf@cloud.example.org`,
  which when base64url-encoded becomes
  `YTU1YTk2NmUtMTVjMS00Y2I5LWEzOWQtNGU0YzU0Mzk5YmFmQGNsb3VkLmV4YW1wbGUu
  b3Jn`.

  When parsing an invite string, implementors MUST base64url-decode it
  (accepting the string whether or not padding is present), then split
  on the last `@` sign, taking care to allow multiple `@` characters in
  the token part.

* **Link format:**
  If the inviting OCM Server supports a WAYF page, the invite may be
  provided as a link with the token as a request parameter.  Example:

  `https://cloud.example.org/wayf?token=
  a55a966e-15c1-4cb9-a39d-4e4c54399baf`

Implementations MUST be able to accept invites in the invite string
format.  This format is considered canonical.  The link format is only
useful if the Receiving OCM Server exposes the `inviteAcceptDialog`
in its Discovery endpoint.  Implmentations SHOULD support the link
format when they implement a WAYF Page that leverages those
`inviteAcceptDialog` targets.

### Security Advantages

It is important to underscore the value of the Invite in this scenario,
as it provides four important security advantages.  First of all, if the
Receiving Server blocks Share Creations from Sending Parties who are not
in the address book of the Receiving Party, then this protects the
Receiving Party from receiving unsolicited Shares.  An attacker could
still send the Receiving Party an unsolicited Share, but they would
first need to convince the Receiving Party through an out-of-band
communication channel to accept their invite.  In many use cases, the
Receiving Party has had other forms of contact with the Sending Party
(e.g., in-person or email back-and-forth).  The out-of-band Invite
Message thus leverages the filters and context which the Receiving Party
may already benefit from in that out-of-band communication.  For
instance, a careful Receiving Party MAY choose to only accept Invites
that reach them via a private or moderated messaging platform.

Second, when the Receiving Party accepts the Invite, the Receiving
Server knows that the Sending Server they are about to interact with is
trusted by the Sending Party, which in turn is trusted by the Receiving
Party, which in turn is trusted by them.  In other words, one of their
users is requesting the allowlisting of a server they wish to interact
with, in order to interact with a party they know out-of-band.  This
gives the Receiving Server reason to put more trust in the Sending
Server than it would put into an arbitrary internet-hosted server.

Third, equivalently, the Sending Server knows it is essentially
registering the Receiving Server as an API client at the request of the
Receiving Party, to whom the right to request this has been traceably
delegated by the Sending Party, which is one of its registered users.

Fourth, related to the second one, it removes the partial 'open relay'
problem that exists when the Sending Server is allowed to include any
Receiving Server Address in the Sending Gesture.  Without the use of
Invites, a Distributed Denial of Service attack could be organised if
many internet users collude to flood a given OCM Server with Share
Creations which will be hard to distinguish from legitimate requests
without human interaction.  An unsolicited (invalid) Invite Acceptance
Request is much easier to filter out than an unsolicited (possibly
valid, possibly invalid) Share Creation Request, since the Invite
Acceptance Request needs to contain an Invite Token that was previously
uniquely generated at the Invite Sender OCM server.

# Directory Service

## Federations and Directories

A _Federation_ is a group of OCM Servers whose Administrators have
established mutual trust and agreed on common policies for
interaction.  The membership of a Federation is exposed by a
_Directory Service_, and is typically used to populate a WAYF Page
(see [Invite Flow](#invite-flow)), to pre-populate an allowlist, or to
seed the registry of _Trusted Servers_.

An OCM Server MAY be a member of multiple Federations.  In that case,
its Directory Service exposes all of them (see below), and the OCM
Server uses the union of the respective lists for the purposes above.
Conversely, a Federation MAY include OCM Servers that are themselves
members of other Federations.  Note that the fact that a given OCM
Server is a member of two Federations does not, in itself, make
the members of one Federation trusted by the members of the other.

The Directory Service is deliberately distributed and does not require
a central registry of Federations.  Any group of OCM Servers can form
one.  Two operating models are defined:

* a __peer-announced__ model, specified in [Peer-announced
  Directory](#peer-announced-directory), where each member of the
  Federation publishes the membership it knows about and
  propagates additions by means of the `OCM_SERVER_ADDED` Notification.
  The model is eventually consistent, and trust is delegated to the
  OCM Server Administrators, who agree to each addition.
* a __cryptographically guaranteed__ model, where the Federation is
  managed as an MLS [RFC9420] group of OCM Servers as specified in
  [OCM-MLS], so that the membership of the Federation is attested by
  the MLS group state rather than by the individual configuration of
  each member.  See [MLS-based Directory](#mls-based-directory).

In both models, the membership is published in the same format at the
same endpoint, so that a consumer of a Directory Service does not need
to know which model is in use.

Additionally, a Federation MAY be published by a third-party Directory
Service on behalf of its members, as described in
[Third-party Directory Service](#third-party-directory-service).

## Directory Endpoint

An OCM Server that is a member of one or more Federations SHOULD
advertise a `directoryEndPoint` in its [OCM API
Discovery](#ocm-api-discovery) response, and expose at that URL, via
anonymous HTTPS GET, the Federations it is a member of, in the format
specified in [Directory Payload](#directory-payload).  The presence of
the `directoryEndPoint` field is the only signal that an OCM Server
offers a Directory Service; no dedicated capability is defined.

The response MUST be a JSON object carrying a single REQUIRED
`federation` property.  Its value MUST be either a Federation object as
specified below, when the OCM Server is a member of exactly one
Federation, or a JSON array of Federation objects, one per Federation.
Consumers MUST accept both forms.

The document is not signed.  A consumer MUST NOT consider the listed
OCM Servers as implicitly trustworthy.  In the peer-announced model,
trust resides with the agreement of the OCM Server Administrators, each
of whom approves every member of their own Federation configuration (see
[Peer-announced Directory](#peer-announced-directory)); in the MLS-based
model, the cryptographically verifiable MLS group state guarantees
that the list is trustworthy (see
[MLS-based Directory](#mls-based-directory)).  In either case a
consumer MUST fetch the document over TLS, so that it is attributable
to the host it was fetched from.

An OCM Server MUST NOT expose in its Directory Endpoint a Federation
whose membership it is not willing to disclose publicly.  If the
membership of a Federation is confidential, its members MUST NOT
advertise a `directoryEndPoint` for it, and MUST exchange the
membership out of band or by means of [OCM-MLS].

## Directory Payload

Each Federation object MUST adhere to the following format:

* REQUIRED: `federationId` - a short, stable identifier of the
  Federation, agreed out of band among its members.  Members of the
  same Federation MUST use the same value, as it is used to correlate
  the documents published by the different members, and to identify the
  Federation in an `OCM_SERVER_ADDED` or `OCM_SERVER_LEFT`
  Notification.  It MUST consist of lowercase ASCII letters, digits,
  and hyphens.
* REQUIRED: `name` - a human-readable name of the Federation.
* OPTIONAL: `mlsGroupId` - the identifier of the MLS group that manages
  this Federation, when the cryptographically guaranteed model is in
  use (see [MLS-based Directory](#mls-based-directory)).
* REQUIRED: `servers` - a JSON array of objects to describe the list
  of OCM Servers that are members of the Federation, with the
  following string fields:
  - REQUIRED: `url` - an absolute URL identifying the
    OCM Server.  It MUST:
    - include scheme: either `https://` or
      (for testing purposes) `http://`
    - include host (either a FQDN or an IP address)
    - MAY include a non-default port
    - MUST NOT include a base path (e.g., `/ocm`)
    - MUST NOT include userinfo, query, or fragment
  - REQUIRED: `displayName` - a human-readable name
    for the OCM Server

The publishing OCM Server SHOULD include itself in the `servers`
array.

Example of a document published at the `directoryEndPoint` of a member
of a single Federation:

~~~
{
  "federation": {
    "federationId": "sciencemesh",
    "name": "The ScienceMesh Directory",
    "servers": [
      {
        "url": "https://ocm-server.example.org",
        "displayName": "OCM Server 1"
      },
      {
        "url": "https://ocm-server.example.com:4443",
        "displayName": "OCM Server 2"
      },
      {
        "url": "http://192.168.1.1:8080",
        "displayName": "OCM Server 3"
      }
    ]
  }
}
~~~
{: type="json"}

And of a member of two Federations:

~~~
{
  "federation": [
    {
      "federationId": "sciencemesh",
      "name": "The ScienceMesh Directory",
      "servers": [
        {
          "url": "https://ocm-server-1.example.org",
          "displayName": "OCM Server 1"
        },
        {
          "url": "https://ocm-server-2.example.org",
          "displayName": "OCM Server 2"
        }
      ]
    },
    {
      "federationId": "eosc",
      "name": "The EOSC Federation",
      "mlsGroupId": "51dc30ddc473d43a6011e9ebba6ca770",
      "servers": [
        {
          "url": "https://ocm-server-1.example.org",
          "displayName": "OCM Server 1"
        },
        {
          "url": "https://ocm-server-3.example.com:4443",
          "displayName": "OCM Server 3"
        }
      ]
    }
  ]
}
~~~
{: type="json"}

## Peer-announced Directory

In the peer-announced model, each OCM Server holds its own Federation
configuration, and the trust anchor for every change of that
configuration is the agreement of its Administrator.  Changes are
propagated by means of the `OCM_SERVER_ADDED` and
`OCM_SERVER_LEFT` Notifications (see [Federation
Membership](#federation-membership)), such that the members of a
Federation eventually converge to a consistent membership.

The two Notifications are not symmetric.  `OCM_SERVER_ADDED` concerns
its recipient: an OCM Server A sends it to an OCM Server B to inform B
that A's directory for a given Federation now contains B.
`OCM_SERVER_LEFT` concerns its sender: an OCM Server A sends it to
an OCM Server B to inform B that A itself is leaving a given
Federation, so that A's directory for it no longer applies.

### Adding a Member

An OCM Server A MAY add an OCM Server B to one of its Federations in
either of the following two cases:

1. A received an Invite Acceptance Request from B at its
   `/invite-accepted` endpoint (see [Invite Flow](#invite-flow)), A's
   Administrator was notified of the new peer and agreed to include B
   in the Federation.  Note that in this case one of A's users has
   already established an out-of-band relationship with one of B's
   users, which gives A's Administrator a reason to trust B (see
   [Security Advantages](#security-advantages)).
2. A's Administrator knows about B out of band and loads B into A's
   Federation configuration.

In both cases, A MUST send an `OCM_SERVER_ADDED` Notification to B, as
B is now contained in A's directory for that Federation.  In the second
case, A MUST send it when the configuration is loaded for the first
time, and MUST NOT send it again for a member that is already part of
the Federation configuration, so that reloading or restarting does not
generate duplicate notifications.

If B does not expose the `notifications` capability, or the
notification cannot be delivered, A MAY still keep B in its Federation
configuration, but the membership cannot converge through B: A SHOULD
report the condition to its Administrator, who is then expected to
establish the Federation membership with B out of band.

### Processing an Addition

Upon receiving an `OCM_SERVER_ADDED` Notification from an OCM Server
A, an OCM Server B SHOULD queue it for approval by its own
Administrator, and MUST NOT change its Federation configuration before
its Administrator agrees.  If B's Administrator agrees to join the
Federation identified in the notification, B SHOULD:

1. fetch the current membership from A's Directory Endpoint, as
   advertised in the `directoryEndPoint` field of A's Discovery
   response, and select the Federation object whose `federationId`
   matches the one in the notification;
2. add the members it does not know yet to its own configuration for
   that Federation, including A itself;
3. send an `OCM_SERVER_ADDED` Notification for that Federation to each
   of those members it did not previously know, and only to those, as
   each of them is now contained in B's own directory.

Step 3 is what makes the membership converge: a server that receives
an `OCM_SERVER_ADDED` for a Federation in whose directory it already
appears, from a peer it already knows, MUST respond with HTTP 201 and
MAY otherwise ignore the notification.  Because a notification is only
ever sent to a peer that was not previously known, the propagation
terminates.

If B's Administrator does not agree, B MUST NOT change its
configuration.  B SHOULD still respond with HTTP 201 if the
notification was well-formed, as the response acknowledges the receipt
of the notification, not the acceptance of the Federation membership.
B MAY respond with HTTP 403 to signal that it does not wish to receive
further such notifications from A.

### Removing a Member

An OCM Server MAY leave a Federation on its own initiative at any
time, and does not need any other member's agreement to do so.  A
server that leaves MUST remove itself from its own Federation
configuration, and MUST send an `OCM_SERVER_LEFT` Notification to
every other member it is aware of, informing each of them that it is
leaving and that their directories should no longer list it as a
member.

An `OCM_SERVER_LEFT` Notification always concerns the sending OCM
Server itself: unlike `OCM_SERVER_ADDED`, there is no notification by
which an OCM Server can remove another member from the Federation.
An OCM Server Administrator MAY still drop any other member from its
own configuration unilaterally, for instance because it no longer
trusts that member, but this is a purely local decision that is not
announced on the wire, and does not by itself remove that member from
any other server's directory.

Upon receiving an `OCM_SERVER_LEFT` Notification from A, an OCM
Server B MUST remove A from its own configuration for that Federation,
without requiring its Administrator's agreement.  B identifies A's
entry as the one whose `url` has the same host and port as the verified
`senderDomain`.  B SHOULD still notify its Administrator of the change.

Because `OCM_SERVER_LEFT` only ever concerns the sender, it cannot
be used to eject an unwilling member: the remaining members of a
Federation have no notification to compel a peer's departure.  An
ejection is instead a local policy decision by each remaining member's
Administrator, coordinated out of band with the other Administrators,
each of them dropping the ejected member from their own configuration
as described above.  Such an ejection converges only as fast as the
Administrators act on it, and is not enforceable; until they have all
acted, a member that one Administrator considers untrustworthy may
still be listed by others.  Federations that require a consistent and
enforceable removal of members are expected to use the model described
in the next section.

Note that removing a member from a Federation is not equivalent to
withdrawing trust from it: an OCM Server MAY keep interacting with a
former co-member, for instance because their users established contact
through the [Invite Flow](#invite-flow).  A Federation removal only
withdraws the membership, and any further consequence, such as
denylisting the peer or removing the Shares exchanged with it, is a
local policy decision.

### Recovering from Downtime

An OCM Server that has been offline, for instance for maintenance, may
have missed `OCM_SERVER_ADDED` or `OCM_SERVER_LEFT` Notifications
sent to it while it was unreachable, leaving its Federation
configuration stale.  Upon restart, it SHOULD therefore inspect the
Directory Endpoint of the other members it already knows, for each
Federation it is a member of, and apply the same processing as in
[Processing an Addition](#processing-an-addition) and [Removing a
Member](#removing-a-member) to the differences it finds, repeating the
process against any newly discovered member until no further change
results.  This lets it reconstruct an up-to-date view of each
Federation's membership without depending on the redelivery of
notifications it missed while offline.

## MLS-based Directory

In the cryptographically guaranteed model, the Federation is managed
as an MLS [RFC9420] group whose members are the OCM Servers of the
Federation, as specified in [OCM-MLS].

An OCM Server that participates in such a Federation MUST still
advertise a `directoryEndPoint` and publish the membership in the
format specified in [Directory Payload](#directory-payload), for the
benefit of consumers that only need the list of members, such as a
WAYF Page.  In that case it MUST include the `mlsGroupId` field, and
the published list MUST reflect the membership of the group at the
current epoch.  The published document remains informative: the
authoritative membership is the MLS group state, which every member
can verify cryptographically and which therefore needs no signature of
its own on the published document.

The membership changes of such a Federation are carried by the `MLS_*`
Notifications registered by [OCM-MLS], which already provide the
transport for MLS group operations: an addition is an MLS Add Commit
and a removal an MLS Remove Commit, and both are enforceable on all
members at the resulting epoch.  The `OCM_SERVER_ADDED` and
`OCM_SERVER_LEFT` Notifications MAY still be used within such a
Federation to inform a prospective or departing member, and its
Administrator, before or after the corresponding MLS operations take
place, but they are not what establishes the membership.  The
processing of the MLS messages themselves is specified in [OCM-MLS].

## Third-party Directory Service

A third-party Directory Service is a back-end service used to federate
multiple OCM Servers and facilitate the Invite flow.  It is expected to
expose, via anonymous HTTPS GET, a document that adheres to the format
specified in [Directory Payload](#directory-payload).

In this arrangement, the members of the Federation delegate the
curation of the membership to the operator of the Directory Service,
which is trusted to only include audited servers.  Members MAY
configure such a Directory Service in addition to the Federations they
maintain themselves, as one more source of the union described in
[Federations and Directories](#federations-and-directories).

The Directory Payload is a format, not a mandate on how the membership
behind it is obtained: an operator MAY derive it from any existing
trust framework, such as an OpenID Federation [OpenID-Federation] trust
anchor, and publish the result as a third-party Directory Service.

An OCM Server Administrator MAY likewise pre-populate a Federation
configuration with a list of servers assembled out of band, without
using any Directory Service at all.  This is the same case already
covered by bullet 2 of [Adding a Member](#adding-a-member): the
curation of the membership is a one-time act of the Administrator
rather than a continuous one delegated to a third-party operator, but
in both this case and the third-party Directory Service case above,
the resulting members were not learned incrementally through the
convergence mechanism of [Peer-announced
Directory](#peer-announced-directory).

For this reason, upon startup an OCM Server MUST send an
`OCM_SERVER_ADDED` Notification, for the relevant Federation, to every
member it learned of through a third-party Directory Service or an
out-of-band pre-populated list, the first time each such member
appears in its configuration; it MUST NOT send it again for a member
that is already known, so that restarting the OCM Server does not
generate duplicate notifications.  This lets those members become
aware of the sending OCM Server and apply the processing described in
[Processing an Addition](#processing-an-addition), so that a
Federation entered through either of these two backward-compatible
routes still joins the peer-announced convergence.

# OCM API Discovery

## Introduction

After establishing contact as discussed in the previous section, the
Sharing User MAY send the Share Creation Gesture to the Sending Server.
The Sharing User MUST provide the following information:

* Resource to be shared
* Protocol to be offered for access
* Sending Party's identifier
* Receiving Party's identifier
* Receiving Server Address
* OPTIONAL: Share Requirements
* OPTIONAL: Share Name
* OPTIONAL: Share Permissions

The next step is for the Sending Server to additionally discover:

* if the Receiving Server is trusted
* if the Receiving Server supports OCM
* if so, which version and with which optional functionality
* at which URL
* the public keys the Receiving Server will use for HTTP Message
  Signatures (if any), published as a JWK Set at the URL given by the
  `jwksUri` field

The Sending Server MAY first perform denylist and allowlist checks on
the OCM Server Address.

If a finite allowlist of Receiving Servers exists on the Sending Server
side, then this list MAY already contain all necessary information.

If the server address passes these checks, but no details
about its OCM API are known, the Sending Server can use the following
process to try to fetch this information from the Receiving Server.

This process MAY be influenced by a VPN connection and/or IP
allowlisting.

When OCM API Discovery can occur in preparation of a Share Creation, the
Sending Server takes on the 'Discovering Server' role
and the Receiving Server plays the role of 'Discoverable Server'.
For a navigation index of discovery fields, capabilities, and related
informative aids, see [Appendix D: Navigation
Index](#appendix-d-navigation-index).

## Process

At the start of the process, the Discovering Server has either an OCM
Address, or an OCM Server Address from, for instance, the
`recipientProvider` field of an Invite Acceptance Request.

Step 1: From an OCM Address, extract its OCM Server Address
(the part after the last `@` sign), called `<server-address>` below.
Step 2: The Discovering Server SHOULD attempt OCM API Discovery via a
HTTP GET request to `https://<server-address>/.well-known/ocm`.
Step 3: If that results in a valid HTTP response with a valid JSON
response body within reasonable time, go to step 5.
Step 4: If not, fail.  Implementations MAY fallback to HTTP instead
of HTTPS in testing setups and retry steps 2-3, in particular when
an optional port is given in the address.
Step 5: The JSON response body is the data that was discovered.

## Fields

The JSON response body offered by the Discoverable Server SHOULD
contain the following information about its OCM API:

* REQUIRED: enabled (boolean) - Whether the OCM service is enabled at
  this endpoint
* REQUIRED: apiVersion (string) - The OCM API version this endpoint
  supports.  Example: `"1.6.0"`
* REQUIRED: endPoint (string) - The URI of the OCM API available at
  this endpoint.  Example: `"https://cloud.example.org/ocm"`
* OPTIONAL: provider (string) - A friendly branding name of this
  endpoint.  Example: `"MyCloudStorage"`
* REQUIRED: resourceTypes (array) - A list of all resource types this
  server supports in both the Sending Server role and the Receiving
  Server role, with their access protocols.  Each item in this list
  MUST itself be an object containing the following fields:
  - name (string) - A supported resource type, such as file, calendar,
    contact, etc.  Implementations MUST offer support for at least one
    resource type: `file` is the commonly supported one, and
    other values are to be registered in the "OCM Resource Types"
    registry (see [IANA Considerations](#iana-considerations)).
    Each resource type is identified by its `name`: the list MUST NOT
    contain more than one resource type object per given `name`.
  - shareTypes (array of string) -
    The supported recipient share types.  MUST contain
    `"user"` at a minimum, plus optionally `"group"` or any
    other value registered in the "OCM Share Types" registry
    (see [IANA Considerations](#iana-considerations)).
    Example: `["user"]`
  - protocols (object) - The supported protocols for accessing Shared
    Resources of this type.  Implementations that offer `file`
    Resources MUST support at least `webdav`, any other combination
    of Resources and protocols is optional.  Example:

    ~~~
            {
              "webdav": "/remote/dav/ocm/",
              "webdav-receive": { "uri": "absolute" },
              "webapp": {},
              "webapp-receive": { "targets": ["blank", "iframe"] },
              "talk": "/apps/spreed/api/"
            }
    ~~~
    {: type="json"}

    The `protocols` object distinguishes a server's role for each
    protocol: a property named after the protocol (e.g. `webdav`,
    `webapp`, `ssh`) advertises support for acting as a Sending
    Server, while a property suffixed with `-receive` (e.g.
    `webdav-receive`, `webapp-receive`, `ssh-receive`) advertises
    support for acting as a Receiving Server.

    Fields:
    - webdav (string) - The top-level WebDAV [RFC4918] path at this
      endpoint.  In order to access a Remote Resource, implementations
      SHOULD use this path as a prefix (see sharing examples).
    - webdav-receive (object) - Advertised by implementations that
      support receiving WebDAV shares.  It contains a `uri` property
      whose value MUST be either `"absolute"` or `"relative"`,
      signalling the URI format this endpoint accepts.  Note that
      older implementations MAY not support this property.
    - webapp (object) - Advertised, as an empty object, by
      implementations that support sending WebApp shares.
    - webapp-receive (object) - Advertised by implementations that
      support receiving WebApp shares.  It contains a `targets`
      array listing the ways this endpoint is able to present a
      WebApp share to the user.  A subset of:
      - `blank` - the endpoint can open the URI in a top-level
        browsing context, such as a new window or tab, or a full page
        navigation in the current window.
      - `iframe` - the endpoint can embed the URI in an iframe
        within its own UI, when the Sending Server allows framing
        by this receiver.
    - ssh (string) - The top-level address in the form `host:port`
      of an endpoint that supports ssh and scp with a public/private
      key based authentication.
    - ssh-receive (object) - Advertised, as an empty object, by
      implementations that support receiving SSH shares.
    - Any additional protocol supported for this Resource type SHOULD be
      advertised here, where the value MAY correspond to a top-level
      URI to be used for that protocol.  Similarly, additional receiving
      capabilities for custom protocols SHOULD be advertised using a
      `-receive` suffixed property.  Additional protocols are to be
      registered in the "OCM Protocols" registry (see
      [IANA Considerations](#iana-considerations)).
* OPTIONAL: capabilities (array of string) - The optional capabilities
  supported by this OCM Server.  As implementations MUST accept Share
  Creations to be compliant, it is not necessary to expose that as a
  capability.  Example: `["exchange-token", "protocol-object"]`.  The
  array MAY include one or more of the following items:
  - `"enforce-mfa"` - to indicate that this OCM Server can apply a
  Sending Server's MFA requirements for a Share on their behalf.
  - `"exchange-token"` - to indicate that this OCM Server supports the
  OCM token exchange via an [RFC6749]-compliant token endpoint.  When
  this OCM Server acts as Sending Server, it advertises `tokenEndPoint`.
  When it acts as Receiving Server, it can honor inbound shares that
  require token exchange.
  - `"http-sig"` - to indicate that this OCM Server supports
  [RFC9421] HTTP Message Signatures and advertises the public keys
  for signature verification, in the format specified by [RFC7517],
  at the URL given by the `jwksUri` field.
  - `"invites"` - to indicate the server would support acting as an
  Invite Sender or Invite Receiver OCM Server.  This might be useful
  for suggesting to a user that existing contacts might be upgraded
  to the more secure (and possibly required) invite flow.
  - `"notifications"` - to indicate that this OCM Server handles
  notifications to exchange updates on shares and invites.
  - `"invite-wayf"` - to indicate that this OCM Server exposes a WAYF
  Page to facilitate the Invite flow.
  - `"protocol-object"` - to indicate that this OCM Server can
  receive a Share Creation whose `protocol` object contains one property
  per supported protocol instead of containing the standard `name` and
  `options` properties.
* OPTIONAL: criteria (array of string) - The criteria for accepting a
  Share Creation and, for `must-use-pqc`, OCM exchanges received in
  the Receiving Server role.
  As all Receiving Servers SHOULD require the use of TLS in API
  calls, it is not necessary to expose that as a criterium.
  Example: `["must-use-http-sig"]`.  The array MAY include
  for instance:
  - `"must-use-http-sig"` - to indicate that API requests
  without http signatures will be rejected.
  - `"must-use-pqc"` - to indicate that this server requires
  post-quantum authentication when acting as a Receiving Server, as
  specified in [Post-Quantum OCM Policy](#post-quantum-ocm-policy).
  - `"must-exchange-token"` - to indicate that when this OCM Server
  acts as Receiving Server, it requires an [RFC6749]-compliant token
  exchange for all inbound shares.  Shares that do not include
  `must-exchange-token` in the requirements of each protocol offered
  for access will be rejected.  An OCM Server advertising this
  criterium MUST also expose the `exchange-token` capability.  See
  the [Token Exchange](#token-exchange) section.
  Informative: The string `must-exchange-token` also appears in
  `protocol.*.requirements[]` on outbound shares.  The binding between
  receiver `criteria[]` and sender `requirements[]` is defined in
  [Share Creation](#share-creation).
  - `"denylist"` - some servers MAY be blocked based on their IP
  address
  - `"allowlist"` - unknown servers MAY be blocked based on their IP
  address
  - `"must-invite"` - an invite MUST have been exchanged between the
  sender and the receiver before a Share Creation can be sent
* OPTIONAL: directoryEndPoint (string) - URL of the Directory Endpoint
  hosted by this OCM Server, where it exposes the Federations it is a
  member of, as specified in [Directory
  Service](#directory-service).  The URL MUST use HTTPS and is
  discovered from this field; it is not a fixed path in the OCM API.
  As with the Discovery Process, implementations MAY fallback to HTTP
  instead of HTTPS in testing setups.
  Example: `"https://cloud.example.org/ocm/directory"`.
* OPTIONAL: inviteAcceptDialog (string) - URL path of a web page where
  a user can accept an invite, when query parameters `"token"` and
  `"providerDomain"` are provided.  Implementations that offer the
  `"invites"` capability SHOULD provide this URL as well in order to
  enhance the UX of the Invite Flow.  If for example
  `"/index.php/apps/sciencemesh/accept"` is specified here then a WAYF
  Page SHOULD redirect the end-user to `/index.php/apps/sciencemesh/
  accept?token=zi5kooKu3ivohr9a&providerDomain=cloud.example.org`.
* OPTIONAL: jwksUri (string) - URL of a JWK Set document [RFC7517]
  containing the public keys this OCM Server uses for HTTP Message
  Signatures.  The URL MUST use HTTPS and is discovered from this field.
  It MAY refer to a different host, not necessarily to the same OCM
  Server.  It is not a fixed path in the OCM API.  A server that
  advertises `http-sig` or signs Token Requests MUST provide this URL.
  As with the Discovery Process, implementations MAY fallback to HTTP
  instead of HTTPS in testing setups.
  Example: `"https://cloud.example.org/ocm/jwks"`.
* OPTIONAL: tokenEndPoint (string) - Absolute URL of the token
  endpoint designated by the Sending Server.  Its origin MAY differ
  from that of the Discovery endpoint.  The Receiving Server POSTs
  here to exchange a `sharedSecret` for a short-lived bearer token.
  Implementations that offer the `"exchange-token"` capability MUST
  provide this URL as well.
  Example: `"https://cloud.example.org/ocm/token"`.

# HTTP Message Signatures

A number of OCM API requests are signed "using httpsig [RFC9421]", as
described in the respective sections.  This section specifies the
normative requirements for producing and verifying those signatures.
Appendix B contains a complete example.

Public keys for signature verification are distributed as follows:
an OCM Server that advertises the `http-sig` capability MUST
publish its public keys as a JWK Set [RFC7517] at the URL
advertised in the `jwksUri` field of its
[Discovery](#ocm-api-discovery) response.

## Applicability

Every [Token Request](#token-request) MUST be signed by the
Receiving Server and verified by the Sending Server, regardless of
whether either peer advertises `http-sig`.  The Sending Server MUST
reject an unsigned Token Request.

For other requests, subject to the requirements of each operation,
support for HTTP Message Signatures is negotiated through `http-sig`
in the [Discovery](#ocm-api-discovery) response.

* A Server that implements HTTP Message Signatures MUST use them when
  interacting with another Server that advertises the `http-sig`
  capability.
* Such a Server MAY nonetheless continue to interact, without signing,
  with a Server that does not advertise the `http-sig` capability, for
  backwards compatibility.
* A Server that implements HTTP Message Signatures MUST verify any
  signature present on a request it receives, as specified below.
* A Server MAY accept an unsigned request from a Server that does not
  advertise the `http-sig` capability; a Server that advertises the
  `must-use-http-sig` criterion MUST reject unsigned requests.
* A Server that does not implement HTTP Message Signatures operates
  without them.

Because the [Invite Acceptance
Request](#invite-acceptance-request-details) and the [Request_Share
Notification](#notifications) establish the trust that later exchanges
rely on, implementations SHOULD NOT use those features unless HTTP
Message Signatures are available.

## Post-Quantum OCM Policy

An OCM Server requiring `must-use-pqc` when acting as a Receiving
Server MUST advertise both `must-use-pqc` in `criteria` and `http-sig`
in `capabilities`, and MUST publish its signing keys at `jwksUri` and
support `ML-DSA-65`.
It MUST reject OCM protocol requests from a Sending Server in that
receiving role unless they carry a valid HTTP Message Signature made
with an approved post-quantum signature algorithm, even for operations
that otherwise permit unsigned requests.  An unsupported peer cannot
use a classical signature or an unsigned request as a fallback.  A
server without this policy MAY accept classical signatures according
to the normal applicability rules.  Discovery and JWKS retrieval are
public bootstrap operations, not authenticated OCM protocol requests.

This criterion announces the Receiving Server's policy; the server
MUST enforce its configured policy independently of what a peer has
learned from Discovery.  The Receiving Server MUST use a post-quantum
signature on any response required to be signed in that exchange, with
a signed `sha-512` `Content-Digest` for responses carrying a body.
Its policy does not constrain its own outgoing shares when it acts as
a Sending Server; those exchanges are governed by the other party's
receiving policy.
The requirement does not impose requirements on TLS, PKI, or
resource access protocols.

## Signing Requirements

A signed request MUST cover at least the following Signature-Input
components:

* "@method"             - HTTP method
* "@target-uri"         - full request URI (scheme, authority,
                          path, query)
* "content-digest"      - [RFC9530] digest of the body
* "content-length"      - message size

The signature parameters MUST include `created` and `keyid`.
Freshness is anchored on `created` (see Verification Requirements);
`created` bounds how long a captured signature stays acceptable, but
does not by itself detect replay within that window (see Section
7.2.2 of [RFC9421]).  The `keyid` value MUST be equal to the
`kid` value of the corresponding key in the signer's JWK Set (see
[Keys and Algorithms](#keys-and-algorithms)).

The `Date` header is deliberately not covered by the signature:
intermediaries sometimes rewrite it (see Section 6.6.1 of [RFC9110]),
which would make signatures fragile, and the `created` signature
parameter already conveys the message's creation time (see
Section 7.2.4 of [RFC9421]).

The `content-digest` component binds the request body to the signature,
protecting it against modification in transit.  Its value MUST use a
hash algorithm from the IANA "Hash Algorithms for HTTP Digest Fields"
registry [IANA-DIGEST-ALG]; implementations MUST support `sha-256`.
For requests subject to `must-use-pqc`, signers MUST use `sha-512` and
verifiers MUST check it against the received body.  Other supported
digests MAY also be present, subject to the verification rules below.

A request signed in the context of OCM MUST carry the signature
parameter `tag="ocm"` (see Section 2.3 of [RFC9421]).  Unlike the
signature label, which is a dictionary key that is not covered by the
signature and MAY be rewritten in transit, the `tag` parameter is part
of the signature base and is therefore integrity-protected.

A request MUST include one and only one signature carrying
`tag="ocm"`.  The signature label MAY be any value; it is not
significant to OCM processing.

The signature algorithm is determined by the signing key material;
see [Keys and Algorithms](#keys-and-algorithms).

## Keys and Algorithms

Each key published in the signer's JWK Set MUST include the `kid`
and `alg` parameters [RFC7517].  The JWK `alg` value MUST identify
an asymmetric signature algorithm registered in the IANA "JSON Web
Signature and Encryption Algorithms" registry [RFC7518], and SHOULD
be a fully-specified algorithm [RFC9864]; `Ed25519` ([RFC8032],
[RFC9864]) is RECOMMENDED.

For post-quantum signatures, implementations SHOULD support `ML-DSA-65`
and MAY support `ML-DSA-44` and `ML-DSA-87` [RFC9964].  Their public
JWKs use the Algorithm Key Pair (`AKP`) key type in `kty`, with `alg`
set to the exact ML-DSA algorithm name, `pub` holding its
base64url-encoded public key, and no `priv` parameter in a published
JWK.  The corresponding HTTP Signature Algorithms `ml-dsa-44`,
`ml-dsa-65`, and `ml-dsa-87` are specified in [C2SP-HTTPSIG-PQ]
and registered in [IANA-SIG-ALG].
Signers MAY publish classical and ML-DSA keys together in one JWKS for
rollover.  Each `kid` MUST identify only one key in the signer's JWKS;
verifiers MUST reject ambiguous `kid` values, incompatible key type
or key size, unsupported algorithms, and signatures that do not verify
under the selected key.  Key rollover MUST NOT weaken a receiving
server's `must-use-pqc` policy.

The signature algorithm is derived from the key material rather
than declared by the message: signers and verifiers MUST determine
the algorithm from the `alg` parameter of the JWK identified by the
`keyid` signature parameter, and apply it to the signature base as
specified in Section 3.3.7 of [RFC9421].

This way, implementations are neither restricted to the algorithms
listed in the IANA "HTTP Signature Algorithms" registry
(Section 6.2 of [RFC9421]), nor is an update to this document
needed as new algorithms, for example post-quantum ones, are
registered for JOSE: as noted in that section, an application is
free to use any algorithm provided the signer and verifier can
agree on it in a secure and deterministic fashion, and the JWK
`alg` parameter provides that agreement.

The JWS algorithm `none` and symmetric MAC algorithms, such as
`HS256`, MUST NOT be used: the former provides no protection, while
the latter would require the verifier to have prior access to a
shared secret.

The `alg` signature parameter is OPTIONAL: the algorithm is always
determined by the JWK, as described above.  Note that this
parameter takes its values from a different registry than the JWK
`alg` value.  If the parameter is present, the algorithm it names
in the IANA "HTTP Signature Algorithms" registry [IANA-SIG-ALG]
MUST denote the same algorithm as the JWK `alg` value, for
example, `ed25519` for a JWK with `alg` `Ed25519`, and verifiers
MUST reject the signature otherwise
(see Section 7 of [RFC9421] on algorithm confusion and substitution
attacks).  When the JWK algorithm has no counterpart in that
registry, the `alg` signature parameter MUST be omitted.
When `must-use-pqc` applies, the HTTP signature `alg` parameter MUST
be present and name a registered post-quantum signature algorithm
matching the JWK `alg`.  The presence of a PQ key in the JWKS does not
make a signature made with a classical key acceptable.

## Verification Requirements

Verifiers MUST reject signatures that omit any of the mandatory
components listed under Signing Requirements or the `created` or
`keyid` parameters, and MUST reject signatures whose `created` value
is more
than a small implementation-defined skew tolerance in the future, or
older than the verifier's freshness window.

A valid signature covering `content-digest` does not prove that the
field matches the body.  Verifiers MUST recompute the digest of the
received message content [RFC9530] for every algorithm in the
`Content-Digest` field that they recognise, and compare it with the
value sent; they MUST NOT accept the field value without this
recomputation.  Verifiers MUST reject the request if the field carries
no recognised algorithm or if no recognised digest matches the body.
A `Content-Digest` header value carrying multiple algorithms MUST have
every recognised digest match the body; a single match alongside a
recognised mismatch MUST be treated as an integrity failure.

Verifiers MUST reject a signature if the signer's JWK Set contains
no key whose `kid` equals the `keyid` parameter, if the JWK
identified by `keyid` does not carry an acceptable `alg` value (see
[Keys and Algorithms](#keys-and-algorithms)), or if an `alg`
signature parameter is present and does not correspond to the
algorithm derived from that JWK.

Verifiers MUST identify the OCM signature by its `tag="ocm"`
parameter, examining the parameters of each member of the
`Signature-Input` field and disregarding the dictionary labels.
Verifiers MUST verify only that signature.  If more than one signature
carries `tag="ocm"`, the entire message MUST be rejected.  A request
that carries no signature with `tag="ocm"` is unsigned and is handled
as described in [Applicability](#applicability).  Other signatures
(e.g. proxy-attached signatures) MAY coexist but verifiers MUST NOT
process them as part of OCM signature processing.

After successful signature verification, the verifier SHOULD confirm
that the payload is consistent with the signer, i.e. that the
actions implied by the payload were initiated on behalf of the
origin of the request.

## Authentication Challenge

A 401 response to an OCM API request means that its sender could not be
authenticated.  For example, a required HTTP Message Signature may be
missing or fail the checks in [Verification
Requirements](#verification-requirements), including when no key to
verify it can be found.  The response MUST include a `WWW-Authenticate`
header field (see Section 15.5.2 of [RFC9110]) with a challenge for the
`OCM-Signature` authentication scheme:

~~~
HTTP/1.1 401 Unauthorized
WWW-Authenticate: OCM-Signature
~~~
{: type="http"}

This scheme is for origin servers only.  It asks the client to sign the
request as described in [Signing Requirements](#signing-requirements).
The credentials are carried in the `Signature-Input` and `Signature`
fields [RFC9421].  The challenge has no parameters, and clients MUST
ignore any that they do not recognise.

As HTTP caches do not recognise these credentials, a response that could
otherwise be cached, such as any response to a signed GET request, MUST
include `Cache-Control: no-store` (see Section 16.4.2 of [RFC9110]).

After a 401 response, a sender MUST NOT repeat a signed request without
its signature, whether or not the response carries this challenge.

## Signing Direction Index

This subsection is informative.  Signing always applies to Token
Requests.  For other requests, see [Applicability](#applicability)
and the rules for the operation in question.

* __Share Creation__ (`POST /shares`) - the Sending
  Server signs; the Receiving Server verifies.  See
  [Share Creation](#share-creation),
  [Decision to Discard](#decision-to-discard), and [HTTP Message
  Signatures](#http-message-signatures).
* __Token Request__ (`POST {tokenEndPoint}`) - the Receiving Server
  signs; the Sending Server verifies.  See [Token
  Request](#token-request), [Token Response](#token-response), and
  [HTTP Message Signatures](#http-message-signatures).
* __Invite Acceptance__ (`POST /invite-accepted`) - the Invite Receiver
  signs; the Invite Sender verifies.  See [Invite Flow](#invite-flow)
  and [HTTP Message Signatures](#http-message-signatures).
* __Share Acceptance Notification__ (`POST /notifications`) - the
  Receiving Server signs; the Sending Server verifies.  See
  [Notifications](#notifications) and
  [HTTP Message Signatures](#http-message-signatures).
* __Sender-initiated Notification__ (`POST /notifications`) - the
  Sending Server SHOULD sign; the Receiving Server verifies.  See
  [Notifications](#notifications) and
  [HTTP Message Signatures](#http-message-signatures).
* __Federation Membership Notification__ (`POST /notifications` with
  `OCM_SERVER_ADDED` or `OCM_SERVER_LEFT`) - the sender signs; for
  `OCM_SERVER_ADDED`, the added OCM Server verifies; for
  `OCM_SERVER_LEFT`, the recipient, which the departing sender
  informs, verifies, using the JWK Set discovered from the
  `senderDomain`.  See [Federation Membership](#federation-membership)
  and [HTTP Message Signatures](#http-message-signatures).

# Share Creation

To create a Share, the Sending Server SHOULD make a HTTP POST request

* to the `/shares` path in the Receiving Server's OCM API
* using `application/json` as the `Content-Type` HTTP request header
* its request body containing a JSON document representing an object
  with the fields as described below
* using TLS
* using httpsig [RFC9421]

Before constructing the payload, the Sending Server MUST query the
Receiving Server's OCM API Discovery endpoint.  If the Receiving Server
advertises `must-exchange-token` in its `criteria` and the Sending
Server exposes the `exchange-token` capability with a `tokenEndPoint`,
the Sending Server MUST include `must-exchange-token` in the
requirements of each protocol offered for access and MUST NOT fall
back to legacy shared-secret access.  If the Receiving Server
advertises `must-exchange-token` but the Sending Server does not
expose the `exchange-token` capability or does not have a
`tokenEndPoint`, the Sending Server MUST NOT create the share, as the
Receiving Server would reject any Share that lacks the token-exchange
requirement.
If the Receiving Server does not advertise `must-exchange-token` in its
`criteria`, the Sending Server MAY still include `must-exchange-token`
voluntarily.

The Sending Server SHOULD NOT create a share for a combination of
resource type, share type, and protocol that the Receiving Server does
not advertise in its Discovery response.  Specifically, for the
share's `resourceType` and `shareType`, and for each protocol offered
in the `protocol` object, the Receiving Server's `resourceTypes` array
SHOULD contain an entry whose `name` equals the `resourceType`, whose
`shareTypes` array contains the `shareType`, and whose `protocols`
object contains that protocol's `-receive` property.  Each such
combination corresponds to an entry in the "OCM Share Payloads"
registry (see [IANA Considerations](#iana-considerations)).
For backwards compatibility reasons, the Sending Server MAY still send
a share with the `file, user, webdav` combination if the Receiving
server does not advertise it, as it MAY be assumed to be supported.

When the payload includes `protocol.webapp`, the Sending Server
MUST expose the `exchange-token` capability and a `tokenEndPoint`,
because WebApp access requires the Receiving Server to use
`protocol.webapp.sharedSecret` as refresh token to be exchanged for
an access token, before presenting the WebApp to the browser.  If the
Sending Server cannot offer a token exchange, it MUST NOT include
`protocol.webapp` in the payload.  A Sending Server MAY serve Web apps
either from the same hosting infrastructure or from external servers
in the same organization: to facilitate the integration of external
servers, [OCM-IP] is the RECOMMENDED reference implementation.

## Fields

* REQUIRED shareWith (string)
  OCM Address of the user or group the provider wants to share the
  Resource with.  This MUST be known in advance, either via a previous
  Invitation or through other means.
  Example: "51dc30ddc473d43a6011e9ebba6ca770@cloud.example.org"
* REQUIRED name (string)
  Name of the Resource (file or folder).
  Example: "resource.txt"
* OPTIONAL description (string)
  Optional description of the Resource (file or folder).
  Example: "This is the Open API Specification file (in YAML
  format) of the Open Cloud Mesh API."
* REQUIRED providerId (string)
  Opaque value to identify the Shared Resource at the provider side.
  This MUST be unique per Resource and per share, such that multiple
  shares of a given Resource are guaranteed to get different values.
  Example: 7c084226-d9a1-11e6-bf26-cec0c932ce01
* OPTIONAL collectionId (string)
  Opaque identifier of the Collection to which the Shared Resource
  belongs.  Multiple Resources and Shares MAY carry the same value;
  global uniqueness is not required.  This identifier MAY be advertised
  out of band, for example in a catalog, and used in a `REQUEST_SHARE`
  notification.  It MAY also be included in unsolicited Shares.
  The Receiving Server MAY use it to associate incoming Shares with a
  pending request for the Collection to the Sending Server.
  It does not replace `providerId` or grant access to any Resource.
  Example: "research-data-123"
* OPTIONAL collectionSize (integer)
  Total number of distinct Shares representing the Collection for this
  recipient, including this Share.  When `collectionId` is present and
  the total is known, `collectionSize` SHOULD be included.  When
  present, it MUST be at least 1 and MUST be accompanied by
  `collectionId`.  If the total is unknown, `collectionSize` MUST be
  omitted.  A Share offering multiple protocols counts as one Share.
  When included in Shares fulfilling the same request, the values MUST
  agree.  The Receiving Server MAY compare this value with the number
  of distinct `providerId` values received for the Collection and
  recipient from the Sending Server to determine whether receipt of the
  Collection is complete.
* REQUIRED owner (string) -
  OCM Address of the user who owns the
  Resource.
  Example: "6358b71804dfa8ab069cf05ed1b0ed2a@cloud.example.org"
* REQUIRED sender (string) -
  OCM Address of the user that wants to share
  the Resource.
  Example: "527bd5b5d689e2c32ae974c6229ff785@cloud.example.org"
* OPTIONAL ownerDisplayName (string)
  Display name of the owner of the Resource
  Example: "Dimitri"
* OPTIONAL senderDisplayName (string)
  Display name of the user that wants to share the Resource
  Example: "John Doe"
* REQUIRED shareType (string)
  SHOULD have a value of "user" or "group", to indicate that the first
  part of the `shareWith` OCM Address refers to a Receiving Party who
  is a single user of the Receiving Server, or a group of users at the
  Receiving Server.  Other values MAY be used provided they are
  registered in the "OCM Share Types" registry (see
  [IANA Considerations](#iana-considerations)); for example, [OCM-MLS]
  specifies the use of the "community" share type for a group of
  users that spans multiple OCM Servers.
  The Sending Server SHOULD only use a `shareType` that the Receiving
  Server advertises for the share's `resourceType` in its Discovery
  response, i.e. one listed in the `shareTypes` array of the matching
  `resourceTypes` entry (see
  [Share Creation](#share-creation)).
* REQUIRED resourceType (string)
  Resource type (file, folder, calendar, contact, ...).  If the
  Resource is a folder, implementations SHOULD advertise it as
  `folder` rather than `file`, in order to streamline the processing
  by the Receiving Server.
  Registered values are listed in the "OCM Resource Types" registry
  (see [IANA Considerations](#iana-considerations)).
* OPTIONAL expiration (integer)
  The expiration time for the OCM share, in seconds
  of UTC time since Unix epoch.  If omitted, it is assumed that the
  share does not expire.  A sender server MAY use it to signal that
  the resource represents a cached copy of a dataset that was made
  available for an efficient data transfer to the destination server.
* OPTIONAL encryption (object)
  Optional JSON object with encryption information for the share.  If
  omitted, it is assumed that the resource is not encrypted.  For
  encrypted resources, the actual key material is to be exchanged out
  of band, and this object MUST include:
  - REQUIRED resourceId (string) - a unique identifier of the
    underlying resource.
  - REQUIRED scheme (string) - an identifier of the encryption scheme
    used to encrypt the resource, such as "ocm-pgp".  Registered values
    are listed in the "OCM Encryption Schemes" registry (see
    [IANA Considerations](#iana-considerations)).
  - REQUIRED {schemeObject} (object) - an object keyed with the given
    scheme, containing the details of the encryption used.
    For the "ocm-pgp" scheme, it MUST contain:
    - fingerprints (array of strings) - one or more fingerprints of
      the public keys used to encrypt the resource.
    For the "ocm-mls" scheme, it MUST contain:
    - format (string) - the content encryption format.
    - algorithm (string) - the content encryption algorithm for that
      format.
* REQUIRED protocol (object)
  JSON object with specific options for each protocol.
  The supported protocols are:
  - `webdav`, to access the data via HTTP WebDAV.
  - `webapp`, to access remote web applications.
  - `ssh`, to access the data via a public/private key pair.
  Other custom protocols might be added in the future.
  Registered protocol values are listed in the "OCM Protocols"
  registry, and the valid resource-type/share-type/protocol
  combinations in the "OCM Share Payloads" registry (see
  [IANA Considerations](#iana-considerations)).
  In case a single protocol is offered, there are three ways to
  specify this object:
  Option 1: Set the `name` field to the name of the protocol,
  and put the protocol details in a field named `options`.
  Option 2: Set the `name` field to the name of the protocol,
  and put the protocol details in a field carrying the name of
  the protocol.
  Option 3: Set the `name` field to `multi`, and put the
  protocol details in a field carrying the name of the protocol.
  Option 1 using the `options` field is _deprecated_.
  Implementations are encouraged to transition to the new
  optional properties defined below, such that this field
  may be removed in a future major version of the spec.
  When specifying more than one protocol as different ways to
  access the Share, the `name` field needs to be set to `multi`.
  If `multi` is given, one or more protocol
  endpoints are expected to be defined according to the
  optional properties specified below.
  Otherwise, at least `webdav` is expected to be
  supported, and its options MAY be given in the opaque
  `options` payload for compatibility with v1.0
  implementations (see examples).  Note though that this
  format is _deprecated_.
  Warning: client implementers should be aware that v1.1+
  servers MAY support both `webdav` and `multi`, but v1.0
  servers MAY only support `webdav`.
* Protocol details for `webdav` MAY contain:
  - OPTIONAL accessTypes (array of strings) - The type of access
    being granted to the remote resource.  If omitted, it defaults to
    `['remote']`.  A subset of:
    - `remote` signals the recipient that the resource is available
    for remote access and interactive browsing.
    - `datatx` signals the recipient that the resource is
    available for data transfer.  If no expiration is given, the share
    is suitable e.g. for sync use-cases, whereas if an expiration date
    is set, the above clause MAY apply and the recipient SHOULD notify
    the sender upon completing the data transfer, in order to ease
    cache operations on the Sending Server.  The recipient MAY delegate
    a third-party service to execute the data transfer on their behalf.
  - REQUIRED uri (string)
    A URI to access the Remote Resource.  The URI MAY be relative,
    such as a key or a UUID, in which case the prefix exposed by the
    `/.well-known/ocm` endpoint MUST be used to access the Resource,
    or it MAY be absolute.  An absolute URI MAY have a different
    origin from the Sending Server's Discovery endpoint.  In either
    case, for a `folder` Resource, the composed URI acts as the root
    path.  Other files within it MUST be accessible by appending
    their relative paths to that URI.
  - REQUIRED sharedSecret (string)
    A secret used as a refresh token for Token Exchange or, when
    permitted, as a legacy WebDAV credential.  See
    [Resource Access](#resource-access).  It MUST NOT appear in any
    URI.
  - OPTIONAL permissions (array of strings) -
    The permissions granted to the sharee.  If present, it MUST NOT
    be empty.  If omitted, the permissions are unspecified and access
    remains subject to the Sending Server's authorization.  A subset
    of:
    - `read` allows read-only access including download of a copy.
    - `create` allows creating new Resources within the shared
      Resource, e.g. in an upload-only folder.
    - `update` allows updating existing Resources.
    - `delete` allows deleting Resources.
    - `write` allows create, update, and delete rights on the
      Resource.  It is kept for backwards compatibility and MUST be
      interpreted as the union of `create`, `update`, and `delete`
      in any given permissions set.
    - `share` allows re-share rights on the Resource.

    None of `create`, `update`, or `delete` implies either of the
    others.  The Receiving Server decides which operations to offer
    under its local policy.  If a Share grants some but not all of
    `create`, `update`, and `delete`, the Receiving Server MAY offer
    or withhold any of these operations whose permission it cannot
    interpret or represent separately.  The Sending Server decides
    whether to authorize each request it receives for access to the
    Resource.
  - OPTIONAL requirements (array of strings) -
    The requirements that the sharee MUST fulfill to
    access the Resource.  If present, it MUST NOT be empty.  A subset
    of:
    - `must-exchange-token` requires the recipient to
    exchange the given `sharedSecret` via a signed HTTPS request
    to the Sending Server's {tokenEndPoint} [RFC6749].
    This MAY be used if the Sending Server exposes the
    `exchange-token` capability and `tokenEndPoint`, and MUST be
    included when the Receiving Server advertises `must-exchange-token`
    in criteria.
    - `must-use-mfa` requires the consumer to be MFA-authenticated.
    This MAY be used if the recipient provider exposes the
    `enforce-mfa` capability.
  - OPTIONAL size (integer)
    The size of the resource to be transferred, useful
    especially in case of `datatx` access type.
* Protocol details for `webapp` MAY contain:
  - REQUIRED uri (string)
    A URI to a client-browsable view of the Shared Resource, such
    that users MAY use a web application available at the Sending
    Server.  The URI MUST be absolute, including a hostname.  In
    case the underlying Resource is a folder, the URI MUST act as a
    root path, such that files located within the folder are made
    accessible in the web app by appending their relative path to
    the URI.
  - REQUIRED targets (array of strings) - How the recipient SHOULD
    present the URI to the user.  The `targets` array MUST NOT be
    empty.  A subset of:
    - `blank` signals the recipient to open the URI in a top-level
      browsing context chosen by the receiver, such as a new window or
      tab, or a full page navigation in the current window.
    - `iframe` signals the recipient to embed the URI in an iframe
      within its own UI, when the Sending Server allows framing by
      this receiver.
    A Sending Server MUST NOT offer a target that the recipient did
    not advertise in its `webapp-receive` discovery property.
  - REQUIRED permissions (array of strings) -
    The permissions granted to the sharee.  MUST NOT be empty.
    A subset of:
    - `view` allows access to the web app in view-only mode.
    - `read` allows read and download access via the web app.
    - `create` allows creating new Resources via the web app.
    - `update` allows updating existing Resources via the web app.
    - `delete` allows deleting Resources via the web app.
    - `write` allows full editing rights via the web app.  It is
      kept for backwards compatibility and MUST be interpreted as
      the union of `create`, `update`, and `delete` in any given
      permissions set.
    - `share` allows re-share rights on the Resource.  This only
      applies to web apps that provide a mechanism for re-sharing.
  - REQUIRED requirements (array of strings) -
    The requirements that the sharee MUST fulfill to
    access the Resource.  The requirements MUST at least include
    `must-exchange-token`.  If multiple protocols are present in the
    share payload, the requirements for the different protocols MUST
    agree.  For example, if a webapp share is sent in the same payload
    as a webdav share, both protocols MUST carry the same
    requirements, and both requirement arrays MUST include
    `must-exchange-token`.
  - REQUIRED sharedSecret (string)
    A secret for accessing the remote web app.  To give access to the
    remote app, the receiver MUST first exchange this value at the
    Sending Server's {tokenEndPoint} using the [RFC6749]-compliant
    Token Exchange, then perform an HTTP POST request to the given
    `uri` with the resulting bearer token in a form field named
    `access_token` (see [Resource Access](#resource-access)).  The
    shared secret MUST NOT be exposed to the browser and MUST NOT
    appear in any URI.
  - OPTIONAL apps (array of objects)
    The web applications available at the Sending Server to access
    the Shared Resource.  This is useful in particular when the
    Resource is a folder, whose files can be opened by different web
    applications depending on their format, and the OCM share payload
    includes as well a transport protocol such as `webdav`: the
    receiving OCM server MAY then implement a UI that allows users to
    navigate the folder, and open the files on the offered web apps
    according to the files' type.  If present, the array MUST NOT be
    empty and MUST NOT contain more than one entry per given `name`.
    Each entry contains:
    - REQUIRED name (string) - A human-friendly name of the web
      application, to be used in user interfaces when referring to
      this Share.
    - REQUIRED mediaTypes (array of strings) - The media types (MIME
      types) that this web application can handle.  The array MUST NOT
      be empty and MUST NOT contain duplicate strings.  This can be any
      media type entries from the IANA Media Type registry.  The
      receiver MAY use this as a hint for UI or routing decisions,
      e.g. to show which web application opens a given file, and MAY
      ignore values it does not understand.
      Unlike `appIconHint`, this describes formats the web
      application can open rather than the share-level icon hint.
      [RFC6838]

    The order of the entries MAY be used by the Sending Server to
    express a preference: when multiple web applications can handle
    the same media type, the receiver SHOULD consider the first
    matching entry as the default one.  All web applications listed
    are accessed through the same `uri`, `sharedSecret`, `targets`,
    `permissions` and `requirements`.  Example:

    ~~~
            "apps": [
              {
                "name": "HedgeDoc",
                "mediaTypes": ["text/markdown", "text/html"]
              },
              {
                "name": "Collabora",
                "mediaTypes": [
                  "application/vnd.oasis.opendocument.text",
                  "application/vnd.oasis.opendocument.spreadsheet"
                ]
              }
            ]
    ~~~
    {: type="json"}
  - OPTIONAL appIconHint (string)
    A string in the form of a media type (MIME type) that describes the
    share as a whole, primarily intended as a way for the receiving
    server to select an appropriate local icon for the share.  This is
    display metadata and MUST NOT be interpreted as fetchable or
    executable content.  It does not need to appear in any of the
    `apps` media types, but SHOULD describe the primary shared
    resource. [RFC6838]
* Protocol details for `ssh` MAY contain:
  - OPTIONAL accessTypes (array of strings) - The type of access
    being granted to the remote resource.  If omitted, it defaults to
    `['remote']`.  A subset of:
    - `remote` signals the recipient that
    the resource is available for remote access, e.g. via sshfs.
    - `datatx` signals the recipient to transfer the resource
    from the given URI via scp.  The recipient MAY delegate a
    third-party service to execute the data transfer on their behalf.
  - REQUIRED uri (string) The full address to be used for ssh or scp
    access, in the form `username@host.fqdn:port/resource/path`, where
    the `username` is chosen by the Sending Server and does not
    necessarily need to match the recipient's OCM Address.
    Authentication is expected to take place via public/private key: the
    Receiving Server MUST reply to such a Share Creation by sending back
    their public key, for the Sender Server to authorize access to the
    Resource.

## Response

The Share Creation Response SHOULD be a HTTP response:

* in response to the Share Creation Request
* using `application/json` as the `Content-Type` HTTP response header

A 201 response status means the Share Creation Request was successful.
In this case, the response body MUST contain a JSON document
representing an object with the following string fields:
  - REQUIRED: `recipientDisplayName` - the Recipient's display name.
  - OPTIONAL: `recipientPublicKeys` - the Recipient's public key(s).
    This property MUST be returned when the protocol of the incoming
    share was `ssh`.
A 400 response status means some parameters were invalid or missing.
A 401 response status means the Sending Server could not be
authenticated, for instance when the request carries no HTTP Message
Signature or its signature does not verify (see [Authentication
Challenge](#authentication-challenge)).
A 403 response status means the Sending Server is not authorized to
create shares, e.g. because of a local policy at the Receiving Server.
Other status codes carry their ordinary HTTP semantics [RFC9110].

## Decision to Discard

The Receiving Server MAY discard the notification if any of the
following hold true:

* the HTTP Message Signature is missing but the Sending Server
  advertises the `http-sig` capability in the Discovery response
  obtained from the server part of the `sender` field in the request
  body
* the Sending Server advertises the `http-sig` capability but its
  Discovery response carries no `jwksUri`
* the HTTP Message Signature is missing
* the HTTP Message Signature is not valid (see [HTTP Message
  Signatures](#http-message-signatures))
* no trusted JWK Set can be obtained for the server part of the
  `sender` field in the request body, via the `jwksUri` field of its
  Discovery response
* that JWK Set contains no key whose `kid` equals the `keyid`
  signature parameter (see [HTTP Message
  Signatures](#http-message-signatures))
* the Sending Server is denylisted
* the Sending Server is not allowlisted
* the Sending Party is not trusted by the Receiving Party (e.g., no
  Invite was exchanged and/or the Sending Party's OCM Address does not
  appear in the Receiving Party's address book)
* the Receiving Server is unable to act as an API client for (any of)
  the protocol(s) listed for accessing the Resource
* an initial check shows that the Resource cannot successfully be
  accessed through (any of) the protocol(s) listed

## Receiving Party Notification

If the Share Creation is not discarded by the Receiving Server, they MAY
notify the Receiving Party passively by adding the Share to some inbox
list, and MAY also notify them actively through for instance a push
notification or an email message.

They could give the Receiving Party the option to accept or reject the
share, or add the share automatically and only send an informational
notification that this happened.


# Notifications

This optional endpoint reports events concerning a previously known
Resource, Collection or Recipient, or the membership of a Federation of
OCM Servers.

A Server that intends to send a notification SHOULD make a HTTP POST
request:

* to the `/notifications` path in the target OCM Server's OCM API
* using `application/json` as the `Content-Type` HTTP request header
* its request body containing a JSON document representing an object
  with the fields as described below
* using TLS
* using httpsig [RFC9421]

## Fields

* REQUIRED notificationType (string) - a non-empty string, compared
  exactly as sent.  A Sending Server MUST use a value in the "OCM
  Notification Types" registry (see [IANA
  Considerations](#iana-considerations)).
* REQUIRED senderDomain (string) - the sender's OCM Server Address
  (host and optional port), as defined in [Terms](#terms).  A Receiving
  Server SHOULD use this information to verify the HTTP message
  signature and validate the underlying share or resource.
* OPTIONAL resourceType (string) - the type of the resource this
  notification is about (e.g., `file`).
* OPTIONAL shareType (string) - the type of recipient this notification
  is about (e.g., `user`).
* OPTIONAL providerId (string) - the identifier assigned by the
  Sending Server to the underlying share, if applicable. This
  field is _deprecated_ and SHOULD NOT be used.
* OPTIONAL collectionId (string) - the identifier of the Collection.
  It is REQUIRED for `REQUEST_SHARE` and for a `SHARE_DECLINED`
  notification declining such a request.
* OPTIONAL notification (object) - optional additional parameters,
  depending on the notification and the resource type.

A Notification payload MUST include either the `resourceType` or the
`shareType`, or both when relevant.  Collection-scoped notifications
MUST set `resourceType` to `collection` and MUST include `collectionId`.
`REQUEST_SHARE` MUST also include `shareType`.
Multiple Notification types are defined for different purposes, and
additional types MAY be defined by implementers and registered in the
"OCM Notification Types" IANA Registry.  For each notification type,
a specific format MAY be defined for the optional notification object.
In the sections below, the base Notification types are detailed along
with their specific payload.

## Receiver Processing

Before applying a notification, the receiver MUST validate its envelope,
payload and identity bindings.

* Malformed envelopes and malformed payloads for known notification
  types MUST receive HTTP 400.
* A receiver SHOULD accept and ignore a valid unknown notification
  type.  It MUST NOT reject it merely because the type is unknown, or
  apply another type's payload requirements to it.
* A receiver MAY return HTTP 501 for a known, valid notification type
  whose operation it does not implement.

## Response

A receiver that accepts a notification MUST respond with HTTP 201 and
no body.  Senders SHOULD treat any 2xx response as confirmation of
receipt and MUST ignore its body.  Receipt does not confirm completion
of the requested action.

A 401 response status means the sender could not be authenticated (see
[Authentication Challenge](#authentication-challenge)).
A 403 response status means the sender is not authorized to send the
notification or to request the operation, e.g. because of a local
policy at the receiver.
For [Federation Membership](#federation-membership) notifications,
the receiver can also use 403 to decline further such notifications
from this sender.

## Share Acceptance and Updating

A server MAY send a share-state notification about an existing Share.
The rules in this section apply only to resource-scoped events, whose
`resourceType` MUST NOT be `collection` or `federation`.  A collection
request decline MUST NOT select an existing Share, even if
`notification.file` is present.

For these resource events, `notificationType` MUST be one of:
- "SHARE_ACCEPTED", to inform about the acceptance of a share.
- "SHARE_DECLINED", to report a recipient's refusal of an offered or
  previously accepted share.
- "SHARE_UNSHARED", to inform the Receiving Server that the share
  was removed and is not accessible any longer.
- "SHARE_CHANGE_PERMISSION", to inform the Receiving Server that
  the permissions of a share were updated.

Further, the `notification` object MUST include the following fields:
* OPTIONAL message (string) - an optional human-readable message that
  describes the event.
* REQUIRED file (object) - an object containing the details of the
  event, including:
  * REQUIRED providerId (string) - the identifier assigned by the
    provider to the underlying Share in the original Share Creation.
  * OPTIONAL permissions (array of strings) - The permissions granted
    to the sharee, in case they have changed in the context of a
    `SHARE_CHANGE_PERMISSION` notification.  The allowed values match
    the `permissions` values specified in the `webdav` and `webapp`
    protocols of a
    [Share Creation](#share-creation).

`SHARE_UNSHARED` and `SHARE_CHANGE_PERMISSION` MUST identify the
individual Share by `providerId` and carry its `resourceType`, including
when that Share carries a `collectionId`.  The `collectionId` MUST NOT
be used as the target identifier of these notifications.

The same notifications identically apply to resources of type `folder`.
For other resources with a different `resourceType` attribute, a
Sending Server MAY implement the same notifications, provided that
they get registered in the related IANA Registry.  Note that the
Sending Server MAY at any time revoke access to a Resource (effectively
undoing or deleting the Share) without notifying the Receiving Server.

### Share Identity

`notification.file.providerId` identifies the Share within its resource
provider, the sender of the original Share Creation.  It is unique
within that provider, not across providers.

* For "SHARE_UNSHARED" and "SHARE_CHANGE_PERMISSION", `senderDomain`
  names the provider.  The recipient MUST select its received Share
  using that provider and `notification.file.providerId`.
* For "SHARE_ACCEPTED" and "SHARE_DECLINED", `senderDomain` names the
  recipient server.  The provider MUST select its own outgoing Share
  using `notification.file.providerId` and verify that the sender is
  a recipient server of that Share.  For community Shares, this is the
  actual member server that received the grant; the group's OCM Address
  alone does not establish this binding.

The `resourceType` MUST match the selected Share (e.g., `file` or
`folder`); `shareType` MAY be omitted but MUST match when present.
If no Share matches, the notification MUST NOT affect another Share.
Compare grant identifiers byte for byte and complete server addresses
as defined in [Terms](#terms).  Credentials, deprecated fields and
protocol URLs MUST NOT replace explicit notification selectors.

For these share-state events, "SHARE_DECLINED" reports recipient intent
to decline an offered Share or stop receiving an accepted Share; it does
not itself withdraw the provider's grant.  Later acceptance depends on
that grant and local policy.  Only "SHARE_UNSHARED" reports provider
withdrawal, after which the recipient SHOULD stop using the Share and
presenting it as active.  Withdrawal is terminal for that provider and
identifier: later share-state events MUST NOT revive the Share.  A new
Share with a different identifier is separate.
This does not guarantee ordering of permission changes or other events.

## Resharing and Request to Share

The "REQUEST_RESHARE" notification type MAY be used by the Receiving
Server to ask the Sending Server to share a given, previously shared
Resource, with another third Receiving Party.  The Sending Server MAY
discard this request, e.g. in case the third party is not trusted, or
the share was originally granted without a `share` permission.  If
the Sending Server accepts the request, it MUST create a new share to
the third party: in this case, all necessary exchanges and access
requests MUST take place between the third party and the Sending
Server, without further including the Receiving Server in the process.

For a "REQUEST_RESHARE" notification, the `resourceType` MUST match the
`resourceType` of the original share (e.g., `file`, `folder`, ...), the
`shareType` MAY be omitted but if present it MUST match the `shareType`
of the original share, and the the `notification` object MUST include
the following fields:
* OPTIONAL message (string) - an optional human-readable message that
  describes the request.
* REQUIRED file (object) - an object containing the details of the
  request, including:
  * REQUIRED providerId (string) - the unique identifier assigned by the
    Sending Server to the underlying share in a previous Share Creation.
  * REQUIRED shareWith (string) - the OCM Address of the third party
    the underlying share should be reshared with.
  * OPTIONAL permissions (array of strings) - The permissions to be
    granted to the third party.  The allowed values match the
    `permissions` values specified in the `webdav` and `webapp`
    protocols of a
    [Share Creation](#share-creation).

The Receiving Server SHOULD receive a response whether the reshare
request was fulfilled or not.  In any case, a Receiving Server MUST
NOT directly reshare a Resource, even when a `share` permission was
granted, and MUST always send a `"REQUEST_RESHARE"` Notification
to the Sending Server.

Similarly, the `"REQUEST_SHARE"` notification type MAY be used by a
given Recipient OCM Server, to ask a remote OCM Server to share and
grant access to a Collection, previously made known to the Recipient
Server out of band, for example through a catalog.  The `resourceType`
MUST be `collection`.  The `collectionSize` field applies only to Share
Creations and MUST NOT be included in the request.  The request has the
following top-level fields:

* REQUIRED collectionId (string) - Opaque identifier of the requested
  Collection.  Example: "research-data-123".
* REQUIRED shareType (string) - Type of the recipient identified by
  `notification.collection.shareWith`, according to the "OCM Share
  Types" registry, for example `user`, `group`, or `federation`. Each
  resulting Share Creation MUST use this `shareType`.
* REQUIRED notification (object) - an object containing:
  * OPTIONAL message (string) - an optional human-readable message that
    describes the request.
  * REQUIRED collection (object) - an object containing the details of
    the request, including:
    * REQUIRED owner (string) - OCM Address of the user who will be
      requested to share the Collection's Resources.
    * REQUIRED shareWith (string) - OCM Address of the recipient that
      wishes to receive Shares of the Collection's Resources.
      Example: "51dc30ddc473d43a6011e9ebba6ca770@cloud.example.org"
    * REQUIRED permissions (array of strings) - The permissions to be
      granted to the requesting party.  The allowed values match the
      `permissions` values specified in the `webdav` and `webapp`
      protocols of a
      [Share Creation](#share-creation).

The remote OCM Server MAY accept the request for consideration according
to its trust policies: in that case, it MUST respond with HTTP 201
to the caller, and asynchronously ask for permission to the `owner`
user.  If the owner agrees, it MUST send one or more
[Share Creations](#share-creation), each
including the `shareWith` recipient and the requested `collectionId`
unchanged.  Each Share MUST have its own `providerId` and declare its
own `resourceType` and protocols.  The Sending Server determines the
number of Shares and MAY offer multiple protocols for a Resource in
one Share.

If the owner disagrees, the remote OCM Server MUST send back a
`"SHARE_DECLINED"` notification with the requested `collectionId` and
the requested recipient in `notification.collection.shareWith`.
This notification MUST set `resourceType` to `collection` and MAY echo
the request's `shareType`.  No `providerId` is required because no Share
has been created.
It MUST NOT be interpreted as removing or changing any existing Share.
The remote OCM Server MAY also decline such request because of its
policies, without even informing the `owner`: in this case, it MUST
respond to the `"REQUEST_SHARE"` notification with an appropriate HTTP
response type such as HTTP 404.


## Recipient Removal

A notification MAY report a single contact removal, a user leaving
the Sending Server's realm, or a group removal.

For "CONTACT_REMOVED", the Receiving Server MAY reciprocally remove
the contact between the two identified users. This notification alone
MUST NOT withdraw or reject existing Shares in either direction, or
affect other users' contacts. Each user MAY separately withdraw Shares
they issued or decline Shares they received, using the corresponding
per-share notifications.

For "USER_REMOVED" and "GROUP_REMOVED", the Receiving Server SHOULD
remove the departed recipient from its trusted users and related
shares. A single contact removal MUST NOT be reported as user departure.

For these cases, a notification payload is to be formed such that the
`resourceType` MUST be omitted, the `shareType` is set to the affected
shareType being removed, such as `user` or `group`, and the
`notificationType` MUST be one of:
- "CONTACT_REMOVED", to inform that a single user contact was removed
  from the list of trusted contacts by the peer user.
- "USER_REMOVED", to inform that a user left or was removed from the
  realm of the sending OCM Server, and is therefore no longer reachable
  as a contact.
- "GROUP_REMOVED", to inform about a removed group of users.
Further, the `notification` object MUST include the following fields:
* OPTIONAL message (string) - an optional human-readable message that
  describes the event.
* REQUIRED user or group (object) - an object containing the details
  of the recipient to be removed. In case of `user`, it MUST include:
  * REQUIRED userId (string) - OCM Address of the user that performed
    the removal, or that left.
  * REQUIRED targetUserId (string) - only for "CONTACT_REMOVED": OCM
    Address of the user, local at the target server, that was removed
    by the above peer contact.  It MUST be omitted for "USER_REMOVED",
    where all contacts and shares related to `userId` at the target
    server are to be removed.
  Whereas in case of `group`, it MUST include:
  * REQUIRED groupId (string) - identifier of the group to be removed
    from the target OCM Server.

## Federation Membership

A notification MUST be sent by an OCM Server to inform another OCM
Server of a change of Federation membership, as described in
[Peer-announced Directory](#peer-announced-directory).  Such
notifications are addressed to the OCM Server Administrator rather
than to a user: the recipient SHOULD notify its Administrator.  Upon
an `OCM_SERVER_ADDED` notification, the recipient SHOULD NOT alter its
Federation configuration without its Administrator's agreement; upon
an `OCM_SERVER_LEFT` notification, the recipient MUST remove the
sender from its configuration for that Federation, without requiring
such agreement, since the notification only ever speaks of the
sender's own departure.

For these cases, a notification payload is to be formed such that the
`resourceType` MUST be set to `federation`, the `shareType` MUST be
omitted, and the `notificationType` MUST be one of:

- "OCM_SERVER_ADDED", to inform the target OCM Server that the
  sender's directory for the given Federation now contains it.
- "OCM_SERVER_LEFT", to inform the target OCM Server that the
  sender is leaving the given Federation, and that the target's
  directory should no longer contain the sender.

Further, the `notification` object MUST include the following fields:

* OPTIONAL message (string) - an optional human-readable message that
  describes the event, such as the reason why the target OCM Server
  was added, or the sender is leaving, for the benefit of its
  Administrator.
* REQUIRED federation (object) - an object containing the details of
  the Federation, including:
  * REQUIRED federationId (string) - the identifier of the
    Federation, matching the `federation.federationId` field of the
    corresponding document published at the sender's Directory
    Endpoint (see [Directory Payload](#directory-payload)).
  * OPTIONAL name (string) - the human-readable name of the
    Federation, for the benefit of the recipient's Administrator.
  * OPTIONAL mlsGroupId (string) - the identifier of the MLS group
    that manages the Federation, when the model described in
    [MLS-based Directory](#mls-based-directory) is in use.

The recipient of either notification SHOULD respond with HTTP 201 if
the notification is well-formed, irrespective of whether its
Administrator agrees to the resulting change of its own configuration
in the `OCM_SERVER_ADDED` case, and MAY respond with HTTP 403 to
signal that it does not wish to receive further such notifications
from the sender.  As an `OCM_SERVER_ADDED` notification establishes
trust between servers that may have had no prior relationship, it
SHOULD NOT be used unless HTTP Message Signatures are available on
both sides.

Within a Federation managed as an MLS group, these notifications MAY
be used to inform a prospective or departing member and its
Administrator, but they are not what changes the membership: the
`MLS_*` notifications registered by [OCM-MLS] carry the group
operations that do, as described in [MLS-based
Directory](#mls-based-directory).


# Resource Access

The Sending Server designates the token endpoint in Discovery and the
WebDAV URI in the Share Creation.  Delegation to another origin does
not change the Sending Server's identity.  The Receiving Server MUST
send credentials only to destinations allowed by local policy.  For a
relative WebDAV URI, it MUST check the URI resolved as described below.
It MUST use HTTPS except in testing setups, where it MAY use HTTP
with test credentials.

The Receiving Server MUST NOT follow a redirect of a Token Request
or an authenticated WebDAV request.  It MUST treat the redirect as a
failure of that request.  If an exchange fails, the receiver MUST
stop that access attempt (see the [Decision
Table](#decision-table)).  If a WebDAV request fails, the receiver
MUST NOT retry it with the `sharedSecret` in place of an access
token.

To access the Resource, the Receiving Server MAY use multiple ways,
depending on the body of the Share Creation and the protocol required
for access.  A Receiving Server MUST reject a Share
if it cannot understand or enforce a requirement of the protocol
selected for access, and MUST NOT skip that requirement.  The
procedure is as follows:

1.  The receiver MUST extract the OCM Server Address from `sender`
    and query [Discovery](#ocm-api-discovery) at that address.
    For WebDAV, the receiver MUST determine the destination before
    requesting a token for it and MUST check it against local policy.

    * Use an absolute `protocol.webdav.uri` as supplied.
    * For a relative URI or the deprecated `protocol.options` method
      in step 5, find the `resourceTypes` entry whose `name` matches
      the Share's `resourceType`.  Use its `protocols.webdav` value
      as `<sender-ocm-path>` on the sender's host.  If the entry or
      prefix is missing, the receiver MUST stop that WebDAV access
      attempt.  For a relative URI, append the identifier to the
      prefix with a single slash between them.

2.  If `protocol.name` is `multi`, the receiver MUST inspect the
    `protocol.{protocolName}` properties corresponding to the protocol
    of concern, and act according to its semantics.  For the specific
    case where `protocol.webdav` is available and the receiver wants
    to use it, the following steps are to be followed.
3.  The `protocol.webdav.requirements` MUST be inspected:
3.1. If it includes `must-exchange-token`, the receiver MUST make a
     signed POST request to the path in the Sending Server’s
     {tokenEndPoint}, to exchange the `protocol.webdav.sharedSecret`
     token for a short-lived bearer token, and only use that bearer
     token to access the Resource (see
     [Token Exchange](#token-exchange)).  If `must-exchange-token`
     is absent, the receiver MAY use legacy WebDAV access directly.
     It MAY instead perform the same signed exchange if the sender
     advertises `exchange-token` and a `tokenEndPoint`.
     If an exchange fails, whether required or optional, the
     receiver MUST stop that access attempt and MUST NOT retry it
     with the `sharedSecret` as a WebDAV credential.
3.2. If it includes `must-use-mfa`, the Receiving Server MUST ensure
     that the Receiving Party has been authenticated with MFA, or prompt
     the consumer in order to elevate their session, if applicable.
4. The receiver MUST send a PROPFIND request to the WebDAV URI
   checked in step 1.  It MUST include a bearer token in the
   `Authorization` header.  For legacy access chosen in step 3.1,
   the token is `protocol.webdav.sharedSecret`.  After Token
   Exchange, it is the issued access token.
5. Otherwise, if `protocol.name` is `webdav` the receiver SHOULD inspect
   the `protocol.options` property: if `protocol.options.sharedSecret`
   is defined, then the receiver SHOULD make a HTTP PROPFIND request to
   `https://<sharedSecret>:@<sender-host><sender-ocm-path>`.  Note that
   this access method, based on Basic Auth, is _deprecated_ and may be
   removed in a future release of the Protocol.  If a secret cannot be
   identified (e.g. because `protocol.options` is undefined), then
   the receiver SHOULD discard the share as invalid.
6. For the specific case where `protocol.webapp` is available and the
   receiver wants to use it, the receiver MUST present the web app to
   the user by opening `protocol.webapp.uri` using a target selected
   from the intersection of `protocol.webapp.targets` and the targets
   advertised in the receiver's `webapp-receive` discovery property.
   If this intersection is empty, the receiver MUST treat the `webapp`
   option as unusable for this Share.  If the selected target is
   `blank`, the receiver MAY use `_blank` or `_top` according to its
   local presentation policy.  The receiver MUST inspect
   `protocol.webapp.requirements`: if it includes `must-use-mfa`, the
   Receiving Server MUST ensure that the Receiving Party has been
   authenticated with MFA, or prompt the consumer in order to elevate
   their session, if applicable.  The receiver MUST NOT place the
   `protocol.webapp.sharedSecret` in the URI and MUST NOT expose it to
   the browser.  Instead, the receiver MUST first exchange it at the
   Sending Server's {tokenEndPoint} as described in
   [Token Exchange](#token-exchange).  If the exchange fails, the
   receiver MUST stop that access attempt without submitting the
   form.  On success, it MUST POST the resulting bearer token to
   `protocol.webapp.uri` in a form field named `access_token` along
   with another form field named `expired_session_redirect_uri`.  The
   `expired_session_redirect_uri` value MUST be an absolute HTTPS URI
   controlled by the Receiving Server.  The Sending WebApp MAY navigate
   the browser to this URI when the posted session expires so that the
   Receiving Server can restart access and obtain a fresh token; it
   MUST NOT place the shared secret or access token in that URI.
   Sending WebApps that do not support session refresh MAY ignore this
   field.  This is typically achieved with an auto-submitting
   HTML form whose `target` attribute selects the chosen
   presentation (e.g. an iframe name, `_blank`, or `_top`).

For a shared folder, the Receiving Server SHOULD append each
child's relative path to the folder URI.  For example, if the
WebDAV root is `https://dav.example.org/ocm/42/`, the Sending Server
SHOULD support requests for a child such as
`https://dav.example.org/ocm/42/path/to/resource.txt`.


# Token Exchange

In OCM, Token Exchange uses the OAuth 2.0 refresh token grant
defined in Section 6 of [RFC6749].  The Receiving Server uses the
`sharedSecret` from Share Creation as the refresh token to obtain
short-lived bearer access tokens.  The exchange takes place between
servers without user interaction.

## Token Request

To obtain an access token, the Receiving Server MUST send an HTTP POST
request to the Sending Server’s {tokenEndPoint} as discovered in the
OCM provider metadata, following section 6 of [RFC6749].  The request
payload MUST be in `application/x-www-form-urlencoded` form, as shown
in the following example, where the discovered `tokenEndPoint` is
`https://cloud.example.org/ocm/token`:

<sourcecode type="http" anchor="token-exchange-request-example">
NOTE: '\' line wrapping per RFC 8792

POST /ocm/token HTTP/1.1
Host: cloud.example.org
Content-Type: application/x-www-form-urlencoded
Content-Digest: sha-256=:+6fpdgptKsjTdCa2M0Rt6bf11HBNatxjn+s12xqQUWk=:
Content-Length: 86
Signature-Input: sig1=("@method" "@target-uri" "content-digest" \
  "content-length");created=1730815200;\
  keyid="receiver.example.org#key1";alg="ed25519";tag="ocm"
Signature: sig1=:qf50RIJHc4B7bXPGw9io6oii6d9/DFJT6XKks7ITcI23I3BnMbraC\
  x6e5I4dLpPNSdbgXQJNgk30aLp5969nCQ==:

grant_type=refresh_token&client_id=receiver.example.org&refresh_token=\
  my_shared_secret
</sourcecode>

The `/ocm/token` path is illustrative: the request goes to the
discovered `tokenEndPoint`, which is not a fixed path in the OCM API.
The Receiving Server MUST sign each Token Request as specified in
[HTTP Message Signatures](#http-message-signatures).  It MUST publish
its public verification keys at the `jwksUri` in its Discovery
response.  It MUST set `client_id` to its OCM Server Address and
`refresh_token` to the `sharedSecret` received in the Share Creation.

The Sending Server MUST verify the signature using the public keys
at the `jwksUri` discovered for the Receiving Server identified by
`client_id`.  It MUST check that `client_id` identifies the signer,
that the refresh token is valid and that it was issued to that
Receiving Server.  It MUST verify that the Share still authorizes
the requested access.  The issued access token MUST be limited to
the authorized Resources, permissions and resource servers of that
Share.

The Receiving Server MAY reuse a valid refresh token to obtain a
new access token.  The Sending Server MUST NOT reject the refresh
token solely because it was used before.

The Sending Server MUST ignore unrecognized request parameters as
specified in Section 3.2 of [RFC6749].  The `scope` parameter, if
present, is subject to Section 6 of [RFC6749].  OCM defines no
mapping from Share permissions to OAuth scope values.

The example signature can be verified with the Ed25519 test key
`test-key-ed25519` defined in Appendix B.1.4 of [RFC9421], which the
Receiving Server would publish in its JWK Set with a `kid` set to
`receiver.example.org#key1`.

## Token Response

On success, the Sending Server MUST return HTTP 200 OK with a JSON
response as specified in Section 5.1 of [RFC6749].  It MUST include
`Cache-Control: no-store` and `Pragma: no-cache`.  An example follows.

~~~
{
  "access_token": "8f3d3f26-f1e6-4b47-9e3e-9af6c0d4ad8b",
  "token_type": "Bearer",
  "expires_in": 300
}
~~~
{: type="json"}

The `access_token` is an opaque bearer credential with no internal
structure visible to the Receiving Server.  The token authorizes the
Receiving Server to access the shared resource using the appropriate
transport protocol (e.g., WebDAV).  The `expires_in` value indicates
the token lifetime in seconds.  No new `refresh_token` is issued in the
response: instead, the original `sharedSecret` remains valid, as its
validity is tied to that of the associated Share. Revoking or expiring
the Share is what makes the `sharedSecret` invalid.
Once the Receiving Server has established that the Token Exchange flow
is to be adopted, and issued a Token Request, it MUST NOT fall back to
using the `sharedSecret` as a WebDAV credential, even if it received no
response.  When it needs another access token, it MUST send a new
signed Token Request.


## Error Responses

If the request is invalid, the Sending Server MUST return an HTTP 400
response with a JSON object containing an OAuth 2.0 error code
[RFC6749]:

~~~
{ "error": "invalid_request" }
~~~
{: type="json"}

If the Receiving Server cannot be authenticated, the error code is
`invalid_client`.  As an exception to the above, the Sending Server MAY
then use HTTP 401 instead of 400 (see Section 5.2 of [RFC6749]), with
the challenge described in [Authentication
Challenge](#authentication-challenge).

Permitted error codes are `invalid_request`, `invalid_client`,
`invalid_grant`, `unauthorized_client`, `unsupported_grant_type`
and `invalid_scope` (Section 5.2 of [RFC6749]).

##  Decision Table

The following cases concern WebDAV-only Shares.  A Share that
includes WebApp always requires Token Exchange, including for
WebDAV if offered in the same Share (see
[Share Creation](#share-creation)).

1.  If `protocol.webdav.requirements` includes `must-exchange-token`,
    the Receiving Server MUST use Token Exchange.  It MUST reject the
    Share if it cannot understand or enforce that requirement.  A
    failed Token Request ends the current access attempt.
2.  If the Receiving Server does not advertise `exchange-token`,
    the Sending Server SHOULD NOT include `must-exchange-token` in
    a WebDAV-only Share.
3.  If `must-exchange-token` is absent and the Sending Server
    advertises `exchange-token` and a `tokenEndPoint`, the Receiving
    Server MAY make a signed Token Request.  It MAY instead choose
    legacy access up front if it has never sent this `sharedSecret`
    in a Token Request.  If the exchange fails, it MUST stop that
    access attempt and MUST NOT fall back to legacy access.
4.  If `must-exchange-token` is absent and the Sending Server does
    not offer exchange, the Receiving Server MAY use legacy access
    only if it has never sent this `sharedSecret` in a Token Request.
    Otherwise, if it has no usable access token, it MUST stop that
    access attempt.

The following examples illustrate typical end-to-end outcomes:

1.  Strict required token exchange: Provider A acts as Sending Server
    and exposes the `exchange-token` capability with a `tokenEndPoint`.
    Provider B acts as Receiving Server and advertises both
    `exchange-token` and `must-exchange-token`.  After discovering B's
    `must-exchange-token` criteria, A MUST include `must-exchange-token`
    in `protocol.webdav.requirements`.  B MUST exchange the
    `sharedSecret` at A's `tokenEndPoint` and then use only the bearer
    token to access the Resource.
2.  Optional exchange on a WebDAV-only Share.  Provider A advertises
    `exchange-token` and a `tokenEndPoint`.  Provider B does not
    require exchange.  A offers WebDAV without `must-exchange-token`.
    On first access B can choose legacy access.  If B requests a
    token instead and receives no response, B stops that access
    attempt.  It does not send the `sharedSecret` to WebDAV.
3.  Legacy share to a token-exchange-capable peer: Provider A does not
    expose the `exchange-token` capability.  Provider B does expose
    `exchange-token`, so B is capable of honoring strict inbound shares
    from other peers.  Because A does not advertise a `tokenEndPoint`,
    A can only offer legacy access.  On first access B uses the
    `sharedSecret` directly for WebDAV.
4.  Asymmetric role behavior: Provider A exposes `exchange-token` and
    `must-exchange-token`, so it can require token exchange for inbound
    shares when it acts as Receiving Server.  When A later acts as
    Sending Server toward Provider B, and B does not advertise
    `must-exchange-token`, A MAY omit it on a WebDAV-only Share.
    On first access B can choose legacy access or request a token.
    If B requests a token and the exchange fails, B stops.  A can
    thus require exchange on inbound Shares while allowing legacy
    access on outbound Shares.


# IANA Considerations

[RFC Editor: please replace all occurrences of "RFC XXXX" with the
RFC number assigned to this document and remove this note.]

## Well-Known URI for the Discovery

The following value is to be registered in the "Well-Known URIs"
registry (using the template from [RFC8615]):

URI suffix:
: ocm

Change controller:
: IETF

Specification document(s):
: RFC XXXX (this document)

Status:
: permanent

Related information:
: N/A

## HTTP Authentication Scheme

The following value is to be registered in the "Hypertext Transfer
Protocol (HTTP) Authentication Scheme Registry" (see Section 16.4.1 of
[RFC9110]):

Authentication Scheme Name:
: OCM-Signature

Pointer to specification text:
: RFC XXXX (this document), [](#authentication-challenge)

Notes:
: For origin servers only.  The credentials are carried in the
  Signature-Input and Signature fields.

## JSContact Types Registry

The following entry is to be registered in the "JSContact Types"
registry (using the template from [RFC9553]):

Type Name:
: ocmAddress

Intended Usage:
: common

Since Version:
: 1.0

Until Version:
: N/A

Change Controller:
: IETF

Reference or Description:
: An object representing an OCM address.  The object contains:

  - "address" (String, required): The full OCM Address, as
    defined in [Terms](#terms).
  - "trusted" (Boolean, optional): Whether shares from this address
    are automatically accepted.  Default: false.
  - "source" (String, optional): How this address was established.
    See "JSContact Enum Values" registry for allowed values.
  - "label" (String, optional): Human-readable label for this
    address.

  See RFC XXXX, [](#jscontact-types-registry).

## JSContact Properties Registry

The following entry is to be registered in the "JSContact Properties"
registry (using the template from [RFC9553]):

Property Name:
: ietf.org:ocmAddresses

Property Type:
: String[ocmAddress]

Property Context:
: Card

Intended Usage:
: common

Since Version:
: 1.0

Until Version:
: N/A

Change Controller:
: IETF

Reference or Description:
: A map of OCM addresses for a contact.  The keys are arbitrary
  identifiers (e.g., "primary", "work") and the values are
  ocmAddress objects as defined in the JSContact Types Registry.
  See RFC XXXX, [](#jscontact-properties-registry).

## JSContact Enum Values Registry

The following entry is to be registered in the "JSContact Enum
Values" registry (using the template from [RFC9553]):

Property Name:
: ietf.org:ocmAddresses/source

Context:
: Card

Since Version:
: 1.0

Until Version:
: N/A

Change Controller:
: IETF

Reference or Description:
: Values indicating how an OCM address was established.  See
  RFC XXXX, [](#jscontact-enum-values-subregistry).

### JSContact Enum Values Subregistry

IANA will create a subregistry for "ietf.org:ocmAddresses/source"
(Context: Card) in accordance with [RFC9553], Section 3.7.2.  All
entries in the initial contents below have a Since Version of 1.0,
no Until Version, and IETF as the Change Controller.  Initial
contents:

~~~
   +==============+==========================================+
   | Enum Value   | Reference/Description                    |
   +==============+==========================================+
   | invite       | Address established via OCM invite flow  |
   | share        | Address established by receiving a share |
   | direct entry | Address added directly by the user       |
   |--------------|------------------------------------------|
~~~

## Open Cloud Mesh Parameters Registry Group

IANA is requested to create a new registry group titled "Open Cloud
Mesh (OCM) Parameters", containing the registries defined in the
following subsections.  Unless stated otherwise, the registration
policy for each registry in this group is "Specification Required"
[RFC8126].  The Designated Expert SHOULD verify that a requested entry
is documented in a stable, publicly available specification and that it
does not duplicate an existing entry.

### OCM Resource Types Registry

IANA is requested to create the "OCM Resource Types" registry in the
"Open Cloud Mesh (OCM) Parameters" group.  This registry records the
resource type values used in the "resourceType" field of a
[Share Creation](#share-creation) or
[Notification](#notifications), and in the "name" field of each entry
in the "resourceTypes" array advertised by the
[OCM API Discovery](#ocm-api-discovery) endpoint.  The `collection`
value is a meta resource type used only for collection-scoped
Notifications; it MUST NOT be used in Share Creations or
Discovery.  The `federation` resource type identifies a Federation of
OCM Servers, as used in the Notifications of
[Federation Membership](#federation-membership): it is not shared
through a Share Creation, and it is not advertised in the
"resourceTypes" array of the Discovery response, as support for
Federations is signalled by the `directoryEndPoint` field instead.

   Registration Policy: Specification Required [RFC8126]

   Initial Contents:

~~~
   +===============+============================+===============+
   | Resource Type | Description                | Reference     |
   +===============+============================+===============+
   | file          | A single file              | This document |
   | folder        | A folder/collection        | This document |
   | collection    | A Collection meta-resource | This document |
   | federation    | A Federation of OCM        | This document |
   |               | Servers                    |               |
   +===============+============================+===============+
~~~

### OCM Protocols Registry

IANA is requested to create the "OCM Protocols" registry in the "Open
Cloud Mesh (OCM) Parameters" group.  Each entry records a protocol
property name that MAY appear in the "protocols" object advertised by
the [OCM API Discovery](#ocm-api-discovery) endpoint or in the
"protocol" object of a
[Share Creation](#share-creation).

A property whose "Role" is "send" (e.g. "webdav") advertises support
for the Sending Server role in Discovery and is the value used in the
share "protocol" object.  Its "-receive" suffixed counterpart (e.g.
"webdav-receive"), whose "Role" is "receive", advertises support for
the Receiving Server role in Discovery.  Which protocols MAY be used
for a given resource type and share type is governed by the
[OCM Share Payloads](#ocm-share-payloads-registry) registry.

   Registration Policy: Specification Required [RFC8126]

   Initial Contents:

~~~
   +================+=========+===============+
   | Property       | Role    | Reference     |
   +================+=========+===============+
   | webdav         | send    | This document |
   | webdav-receive | receive | This document |
   | webapp         | send    | This document |
   | webapp-receive | receive | This document |
   | ssh            | send    | This document |
   | ssh-receive    | receive | This document |
   +================+=========+===============+
~~~

### OCM Share Types Registry

IANA is requested to create the "OCM Share Types" registry in the
"Open Cloud Mesh (OCM) Parameters" group.  Each entry records a share
type that MAY appear in the "shareTypes" array advertised by the
[OCM API Discovery](#ocm-api-discovery) endpoint or in the "shareType"
field of a [Share Creation](#share-creation),
or in the "shareType" field of a [Notification](#notifications).  Other
specifications MAY register additional share types in this registry.
For instance, the case of a group of users that spans multiple OCM
Servers acting as the Receiving Party of a share is identified by the
"community" share type, registered by [OCM-MLS].

   Registration Policy: Specification Required [RFC8126]

   Initial Contents:

~~~
   +============+===============+
   | Share Type | Reference     |
   +============+===============+
   | user       | This document |
   | group      | This document |
   +============+===============+
~~~

### OCM Share Payloads Registry

IANA is requested to create the "OCM Share Payloads" registry in the
"Open Cloud Mesh (OCM) Parameters" group.  Whereas the "OCM Resource
Types", "OCM Share Types", and "OCM Protocols" registries record the
identifiers advertised in Discovery, this registry records the
wire format of the share payload itself: each entry binds a meaningful
combination of resource type, share type, and one or more protocols to
the document that completely specifies the wire format of the
[Share Creation](#share-creation) for that
combination.  Two implementations may agree on the Discovery
identifiers and still fail to interoperate if the fields and structure
of the payload are left unspecified; this registry is where that wire
format is pinned down.

Every value in the "Resource Type", "Share Type", and "Protocols"
columns MUST already appear in the corresponding "OCM Resource Types",
"OCM Share Types", or "OCM Protocols" registry.  For each entry,
the Designated Expert MUST verify that the referenced specification
completely specifies the wire format of the share payload for the
combination, including every required and optional field and the full
shape of the "protocol" details object.

The registered combinations are a constrained subset, not the full
Cartesian product of those three registries, even though for the
initial content the subset and the Cartesian product correspond.
However, in other cases beyond file sharing, a protocol may only be
meaningful for certain resource types.  A calendar event, for example,
is usually shared over CalDAV or JMAP, not over ssh.  Other
specifications MAY register additional combinations, including ones
that extend an already-registered protocol to a new resource type or
share type; doing so does not modify that protocol's own registration.
The community combinations are registered in this way by [OCM-MLS].
If someone wants to specify how to share calendar events over ssh in an
interoperable way, they can do so using this very mechanism.

   Registration Policy: Specification Required [RFC8126]

   Initial Contents:

~~~
   +===============+============+=====================+===============+
   | Resource Type | Share Type | Protocols           | Reference     |
   +===============+============+=====================+===============+
   | file          | user       | webdav, webapp, ssh | This document |
   | file          | group      | webdav, webapp, ssh | This document |
   | folder        | user       | webdav, webapp, ssh | This document |
   | folder        | group      | webdav, webapp, ssh | This document |
   +===============+============+=====================+===============+
~~~

### OCM Notification Types Registry

IANA is requested to create the "OCM Notification Types" registry in
the "Open Cloud Mesh (OCM) Parameters" group.  This registry records
the values that MAY appear in the "notificationType" field of an OCM
notification sent to the "/notifications" endpoint (see
[Notifications](#notifications)).

The "Scope" field indicates whether the notification refers to a
Resource, a Collection, or a Recipient.  A Resource-scoped notification
MUST identify that Resource in the payload, ordinarily with
"providerId"; the one exception is the "federation" resourceType,
where the Resource is the Federation itself and is instead identified
by the REQUIRED "federation" object, whose "url" field carries the
identity of the OCM Server the notification concerns (see [Federation
Membership](#federation-membership)).  Collection-scoped notifications
MUST set "resourceType" to "collection" and include "collectionId";
this scope applies only to `REQUEST_SHARE` and a `SHARE_DECLINED`
response to that request.  It does not define recipient membership for
a Collection.  Recipient-scoped notifications refer to the shareType in
a [Share Creation](#share-creation) and MUST
include a corresponding identifier such as "userId" in the payload.

   Registration Policy: Specification Required [RFC8126]

   Initial Contents:

~~~
   +=========================+======================+===============+
   | Notification Type       | Scope                | Reference     |
   +=========================+======================+===============+
   | SHARE_ACCEPTED          | Resource             | This document |
   | SHARE_DECLINED          | Resource, Collection | This document |
   | SHARE_UNSHARED          | Resource             | This document |
   | SHARE_CHANGE_PERMISSION | Resource             | This document |
   | REQUEST_RESHARE         | Resource             | This document |
   | REQUEST_SHARE           | Collection           | This document |
   | USER_REMOVED            | Recipient            | This document |
   | GROUP_REMOVED           | Recipient            | This document |
   | CONTACT_REMOVED         | Recipient            | This document |
   | OCM_SERVER_ADDED        | Resource             | This document |
   | OCM_SERVER_LEFT         | Resource             | This document |
   +=========================+======================+===============+
~~~

### OCM Encryption Schemes Registry

IANA is requested to create the "OCM Encryption Schemes" registry in
the "Open Cloud Mesh (OCM) Parameters" group.  This registry records
the values that MAY appear in the "encryption.scheme" field of a
[Share Creation](#share-creation).

   Registration Policy: Specification Required [RFC8126]

   Initial Contents:

~~~
   +=========+============+===============+
   | Scheme  | Share Type | Reference     |
   +=========+============+===============+
   | ocm-pgp | user       | This document |
   | ocm-pgp | group      | This document |
   +=========+============+===============+
~~~

# Security Considerations

## Post-Quantum Authentication

The `must-use-pqc` criterion protects OCM-level authentication against
an active quantum-capable attacker only when the signer's key is bound
to the expected peer through a trusted JWKS and the verifier enforces
the criterion.  Publishing both classical and PQ keys does not
authorize a downgrade to a classical signature.  Discovery and JWKS
retrieval rely on their existing trust model and on TLS and PKI;
`must-use-pqc` does not make these dependencies post-quantum secure.
ML-DSA signatures and their public keys are larger than classical
ones.  Implementations need to accommodate larger Signature headers
and JWKS documents at proxies and gateways, while limiting request
sizes and verification work to resist denial of service.

## Threat Model

The threat model follows the Internet threat model described in
[RFC3552].  It assumes that the Sending Server and Receiving Server
participating in an OCM exchange have not been compromised.  Their
administrative interfaces, host operating systems, private keys,
credentials, and underlying storage are part of the trusted endpoints.
Compromise of either endpoint or its trusted infrastructure is outside
the scope of this specification.

An attacker is assumed to have extensive control of the communication
channel and may observe, block, replay, insert, or modify traffic.  TLS
and, where used, HTTP Message Signatures provide the protections
described in this specification against such a network attacker.

An attacker may operate an OCM Server of their own, control a remote
user, send malformed or deceptive protocol messages, or steal bearer
credentials.  An attacker-controlled server can make arbitrary
assertions under its own identity, but must not thereby gain authority
for users or Resources outside its administrative domain.
Implementations are expected to authenticate peers where required,
enforce local authorization policies, validate protocol inputs, and
protect credentials.

Trust in one OCM Server does not imply trust in every OCM Server.  A
TLS and HTTP Message Signatures permit attribution to the server
controlling the relevant credentials, but do not establish that its
assertions are truthful or that supplied content is safe.  Resource
names, descriptions, URIs, metadata, and Resource contents received from
another server remain untrusted input and need to be handled according
to local security policy.

A malicious or unavailable peer can refuse to deliver notifications or
Resources and can attempt to exhaust network, processing, or storage
capacity.  The protocol cannot guarantee availability when a necessary
peer refuses service.  Implementations should nevertheless apply
appropriate timeouts, request and response size limits, rate limits,
quotas, and concurrency limits to contain such failures.

## Trust

There are several areas that are not covered by this specification.
Most importantly we do not provide a way of establishing trust between
servers, even though some features of the protocol rely on trust, such
as the `must-use-mfa` requirement.

Trust needs to be established out of band, but there are some features
of the protocol that _can_ be used to assist operators in establishing
trust.  For instance, invite flow can be used to establish that users
know and have out of band connections with other users on an OCM server.

Furthermore the [Directory Service](#directory-service) feature can be
used to establish a trusted federation.  In the third-party model, a
central authority can be trusted to implement measures for auditing and
adding only trusted servers into the directory; an Administrator who
instead pre-populates a Federation configuration out of band, as
described in [Third-party Directory
Service](#third-party-directory-service), plays that same role locally.
In the peer-announced model, there is no such central authority: trust
is delegated to the OCM Server Administrators, each of whom agrees to
every addition to their own Federation configuration.  This has a
number of consequences that Administrators need to be aware of:

* A member of a Federation can cause any other member to be presented
  with a new peer, by adding that peer and letting the propagation
  described in [Processing an Addition](#processing-an-addition) take
  place.  The human in the loop is what contains this: an
  `OCM_SERVER_ADDED` Notification is a proposal, not an instruction,
  and an Administrator that does not recognise a proposed peer is
  expected to refuse it.  Implementations MUST NOT apply such a
  notification automatically.
* The `OCM_SERVER_ADDED` Notifications an OCM Server sends on startup
  for members obtained from a third-party Directory Service or an
  out-of-band pre-populated list (see [Third-party Directory
  Service](#third-party-directory-service)) reach servers with which
  no prior peer-announced exchange took place.  A recipient has no way
  to distinguish such a notification from one resulting from the
  incremental convergence of [Peer-announced
  Directory](#peer-announced-directory): its own Administrator's
  agreement remains the only safeguard, as noted above.
* Membership is only eventually consistent.  In particular, an
  `OCM_SERVER_LEFT` Notification only ever states that the sender
  itself is leaving, and provides no way to eject an unwilling member:
  a server that is no longer trusted by one Administrator may still be
  listed by others until each of them acts on it out of band (see
  [Removing a Member](#removing-a-member)).
* The membership published at a Directory Endpoint is available to
  anonymous clients, and thus discloses the peers of a Federation.
  Federations whose membership is confidential are expected not to
  publish it, as stated in [Directory
  Endpoint](#directory-endpoint).
* An `OCM_SERVER_ADDED` Notification reaches a server with which no
  trust relationship exists yet, so its signature can only be verified
  against key material discovered from the `senderDomain`.  This
  attributes the notification to the sender's domain, and nothing more;
  it is the Administrator's decision that establishes trust.
* Conversely, an unauthenticated or spoofed `OCM_SERVER_LEFT` would
  be an inexpensive way to have a member drop a legitimate peer.  A
  recipient MUST therefore verify the notification as any other, and
  MUST apply it only to the sender's own membership.

The threat model of the peer-announced model is thus the following.
The adversary is either a malicious or compromised member of a
Federation, or an arbitrary OCM Server that is able to reach the
Notification endpoint of a victim: as an OCM Server may be invited to
join a Federation it has never heard of, the sender of a notification
is not required to be known in advance.  Such an adversary can attempt
to (a) have a victim adopt a rogue peer, or a whole rogue Federation,
by sending or propagating `OCM_SERVER_ADDED` Notifications, possibly
claiming the `federationId` or name of a legitimate Federation in
order to deceive the Administrator, who by approving also imports the
membership published by the sender; (b) have a victim drop a
legitimate peer, by sending or forging `OCM_SERVER_LEFT`
Notifications; (c) flood a victim's Administrator with proposals, as a
denial of service on the approval queue; and (d) learn the membership
of a Federation from its Directory Endpoint.  The mitigations are,
respectively, the Administrator's approval of every change, which is
the only gate and is expected to include a review of the proposed
membership and its verification out of band; the verification of the
notification's signature and the restriction of a removal to the
sender's own membership; the freedom of the recipient to respond with
HTTP 403 and to rate-limit or ignore a sender; and the non-publication
of confidential memberships.  The model does not protect against an
Administrator that approves a rogue peer, nor against a member that is
compromised after having been approved: such a member retains the
standing of any other member until it is removed by each Administrator
individually.

Federations that need membership to be consistent, enforceable, and
cryptographically verifiable are expected to use the MLS-based model
described in [MLS-based Directory](#mls-based-directory) and specified
in [OCM-MLS].

### httpsig

It is RECOMMENDED to use signed messages, "httpsig" [RFC9421], to
verify that an OCM server is the server you expect it to be, and SHOULD
be done unless you have a niche use case.  Where signatures are used,
they MUST follow the requirements in
[HTTP Message Signatures](#http-message-signatures).

## Legacy shared secrets

The legacy format of an OCM Share Notification with shared secrets is
only provided for backwards compatibility with existing implementations.
Implementers SHOULD NOT use it and prefer short-lived tokens instead.

##  Token Exchange

Every Token Request MUST be signed using HTTP Message Signatures
and sent over HTTPS.  The testing exception in
[Resource Access](#resource-access) applies only to transport.
Bearer tokens MUST be treated as confidential and never logged,
persisted beyond their lifetime, or transmitted over unsecured
channels.

## Underlying Security Specifications

This specification relies on HTTP Message Signatures [RFC9421], JSON
Web Keys and JWK Sets [RFC7517], and Digest Fields [RFC9530].  All
security considerations in those specifications apply to
implementations of OCM.  Implementers need to consider those
specifications together: a message signature is only as trustworthy as
the provenance and protection of its verification key, and signing a
`Content-Digest` field provides content integrity only when both the
signature and digest are correctly validated.

# Copying conditions

The author(s) agree to grant third parties the irrevocable right to
copy, use and distribute the work, with or without modification, in
any medium, without royalty, provided that, unless separate permission
is granted, redistributed modified works do not contain misleading
author, version, name of work, or endorsement information.

# References

## Normative References

[OpenAPI] "[Open Cloud Mesh protocol specification in OpenAPI format](
https://cs3org.github.io/OCM-API/docs.html?branch=develop&repo=OCM-API&user=cs3org)".

[IANA-DIGEST-ALG] IANA, "[Hash Algorithms for HTTP Digest Fields](
https://www.iana.org/assignments/http-digest-hash-alg/http-digest-hash-alg.xhtml)".

[IANA-SIG-ALG] IANA, "[HTTP Signature Algorithms](
https://www.iana.org/assignments/http-message-signature/http-message-signature.xhtml#signature-algorithms)".

[C2SP-HTTPSIG-PQ] C2SP, "[Post-Quantum Algorithms for HTTP Message
Signatures, version 1.0.1](https://c2sp.org/httpsig-pq@v1.0.1)".

[RFC2119] Bradner, S. "[Key words for use in RFCs to Indicate
Requirement Levels](https://datatracker.ietf.org/doc/html/rfc2119)",
March 1997.

[RFC3986] Berners-Lee, T., Fielding, R. and Masinter, L.
"[Uniform Resource Identifier (URI): Generic Syntax
](https://datatracker.ietf.org/doc/html/rfc3986)", January 2005

[RFC4648] Josefsson, S. "[The Base16, Base32, and Base64 Data
Encodings](https://datatracker.ietf.org/doc/html/rfc4648)", October
2006.

[RFC4918] Dusseault, L. M. "[HTTP Extensions for Web Distributed
Authoring and Versioning](https://datatracker.ietf.org/html/rfc4918/)",
June 2007.

[RFC6749] Hardt, D. (ed), "[The OAuth 2.0 Authorization Framework](
https://datatracker.ietf.org/html/rfc6749)", October 2012.

[RFC6838] Freed, N., Klensin, J., Hansen, T. "[Media Type
Specifications and Registration Procedures
](https://datatracker.ietf.org/html/rfc6838)", January 2013.

[RFC7517] Jones, M., "[JSON Web Key (JWK)](
https://datatracker.ietf.org/doc/html/rfc7517)", May 2015.

[RFC7518] Jones, M., "[JSON Web Algorithms (JWA)](
https://datatracker.ietf.org/doc/html/rfc7518)", May 2015.

[RFC8032] Josefsson, S., Liusvaara, I., "[Edwards-Curve Digital
Signature Algorithm (EdDSA)](
https://datatracker.ietf.org/doc/html/rfc8032)", January 2017.

[RFC9964] "[ML-DSA for JSON Object Signing and Encryption (JOSE) and
CBOR Object Signing and Encryption (COSE)](
https://www.rfc-editor.org/rfc/rfc9964.html)", 2026.

[RFC8126] Cotton, M., Leiba, B. and Narten, T. "[Guidelines for
Writing an IANA Considerations Section in RFCs](
https://datatracker.ietf.org/doc/html/rfc8126)", June 2017.

[RFC8174] Leiba, B. "[Ambiguity of Uppercase vs Lowercase in RFC 2119
Key Words](https://datatracker.ietf.org/html/rfc8174)", May 2017.

[RFC8615] Nottingham, M. "[Well-Known Uniform Resource Identifiers
(URIs)](https://datatracker.ietf.org/doc/html/rfc8615)", May 2019

[RFC9110] Fielding, R., Nottingham, M. and Reschke, J. "[HTTP
Semantics](https://datatracker.ietf.org/doc/html/rfc9110)",
June 2022.

[RFC9421] Backman, A., Richer, J. and Sporny, M. "[HTTP Message
Signatures](https://tools.ietf.org/html/rfc9421)", February 2024.

[RFC9530] Polli, R., Marwood, D., "[Digest Fields](
https://datatracker.ietf.org/doc/html/rfc9530)", February 2024.

[RFC9553] Stepanek, R., Loffredo, M., "[JSContact: A JSON
Representation of Contact Data](
https://datatracker.ietf.org/doc/html/rfc9553), May 2024"

[RFC9864] Jones, M., Steele, O., "[Fully-Specified Algorithms for
JSON Object Signing and Encryption (JOSE) and CBOR Object Signing
and Encryption (COSE)](https://datatracker.ietf.org/doc/html/rfc9864)",
October 2025.

## Informative References

[RFC3552] Rescorla, E. and Korver, B.  "[Guidelines for Writing RFC Text
on Security
Considerations](https://datatracker.ietf.org/doc/html/rfc3552)", BCP 72,
July 2003.

[OCM-IP] Nordin, M., Lo Presti, G., and Baghbani, M. "[Open Cloud Mesh
Integration
Protocol](https://datatracker.ietf.org/doc/draft-ietf-ocm-integration-protocol/)",
Work in Progress, Internet-Draft.

[OCM-MLS] Nordin, M., Lo Presti, G., and Baghbani, M. "[Federated Groups
in Open Cloud Mesh using Messaging Layer
Security](https://datatracker.ietf.org/doc/draft-ietf-ocm-mls-federated-groups/)",
Work in Progress, Internet-Draft.

[OpenID-Federation] Hedberg, R., Ed., Jones, M.B., Solberg, A.A.,
Bradley, J., De Marco, G., and V. Dzhuvinov, "[OpenID Federation
1.0](https://openid.net/specs/openid-federation-1_0.html)", OpenID
Foundation.

[RFC9420] Barnes, R., Beurdouche, B., Robert, R., Millican, J.,
Omara, E. and Cohn-Gordon, K., "[The Messaging Layer Security (MLS)
Protocol](https://datatracker.ietf.org/doc/html/rfc9420)", July 2023.

[RFC8792] Watsen, K., Auerswald, E., Farrel, A., Wu, Q., "[Handling
Long Lines in Content of Internet-Drafts and RFCs](
https://datatracker.ietf.org/doc/html/rfc8792)", June 2020.


# Appendix A: Multi-factor Authentication

If a Receiving Server exposes the capability `enforce-mfa`, it
indicates that it will try and comply with a MFA requirement set on a
Share.  If the Sending Server trusts the Receiving Server, the Sending
Server MAY set the requirement `must-use-mfa` on a Share, which the
Receiving Server MUST honor.  A compliant Receiving Server that signals
that it is MFA-capable MUST NOT allow access to a Resource protected
with the `must-use-mfa` requirement, if the Receiving Party has not
provided a second factor to establish their identity with greater
confidence.

Since there is no way to guarantee that the Receiving Server will
actually enforce the MFA requirement, it is up to the Sending Server to
establish a trust with the Receiving Server such that it is reasonable
to assume that the Receiving Server will honor the MFA requirement.
This establishment of trust will inevitably be implementation
dependent, and can be done for example using a pre approved allow list
of trusted Receiving Servers.  The procedure of establishing trust is
out of scope for this specification: a mechanism similar to the
[ScienceMesh](https://sciencemesh.io) integration for the
[Invite](#invite-flow) capability may be envisaged.

# Appendix B: JWKS and HTTP Signature Examples

This appendix is informative.

## Published JWK Set

An OCM Server that advertises the `http-sig` capability publishes
its public keys, in the format specified by [RFC7517], at the URL
advertised in the `jwksUri` field of its Discovery response (see
[HTTP Message Signatures](#http-message-signatures)).  Here is
an example response from `https://sender.example.org/ocm/jwks`:

~~~
{
  "keys": [
    {
      "kty": "OKP",
      "crv": "Ed25519",
      "alg": "Ed25519",
      "kid": "sender.example.org#key1",
      "x": "AzeStPAdQ-vbi6bJVxcQjBPF2I7fDZdfDZ_XZ3J4Azs"
    }
  ]
}
~~~
{: type="json"}

## Signing a Request (Sender)

Given a Share Creation request:

<sourcecode type="http" anchor="core-share-request-example">
POST /ocm/shares HTTP/1.1
Host: receiver.example.org
Content-Type: application/json
Content-Digest: sha-256=:/Uz47cfD1HOdMTIqcWjd84iMLQ4gVJdC7ZFACf1ViqU=:
Content-Length: 521

{
  "shareWith": "marie@receiver.example.org",
  "name": "spec.yaml",
  "providerId": "7c084226-d9a1-11e6-bf26-cec0c932ce01",
  "owner": "einstein@sender.example.org",
  "sender": "einstein@sender.example.org",
  "ownerDisplayName": "Albert Einstein",
  "senderDisplayName": "Albert Einstein",
  "shareType": "user",
  "resourceType": "file",
  "protocol": {
    "name": "multi",
    "webdav": {
      "uri": "spec.yaml",
      "sharedSecret": "hfiuhworzwnur98d3wjiwhr",
      "permissions": ["read", "write"]
    }
  }
}
</sourcecode>

The signature base is constructed according to [RFC9421]:

<sourcecode type="http">
NOTE: '\' line wrapping per RFC 8792

"@method": POST
"@target-uri": https://receiver.example.org/ocm/shares
"content-digest": sha-256=:/Uz47cfD1HOdMTIqcWjd84iMLQ4gVJdC7ZFACf1ViqU=:
"content-length": 521
"@signature-params": ("@method" "@target-uri" "content-digest" \
  "content-length");created=1785060500;\
  keyid="sender.example.org#key1";alg="ed25519";tag="ocm"
</sourcecode>

Sign this base using for example Ed25519 ([RFC8032]) to produce the
signature, and then add headers.  Note that the dictionary label
(`sig1` below) is arbitrary; the signature is marked as belonging
to OCM by its `tag="ocm"` parameter, which is part of the signature
base above:

<sourcecode type="http">
NOTE: '\' line wrapping per RFC 8792

Content-Digest: sha-256=:/Uz47cfD1HOdMTIqcWjd84iMLQ4gVJdC7ZFACf1ViqU=:
Content-Length: 521
Signature-Input: sig1=("@method" "@target-uri" "content-digest" \
  "content-length");created=1785060500;\
  keyid="sender.example.org#key1";alg="ed25519";tag="ocm"
Signature: sig1=:Epax4XFqvbrrDzQUAaNl+uECasEKbArgz8AlEkXspvYX2fSkQFlC\
  kaXImZnYU898C2t0IdmbFhjR8bkN0hZgCg==:
</sourcecode>

See [HTTP Message Signatures](#http-message-signatures) for the
normative requirements illustrated by this example.

## Verifying a Signature (Receiver)

The normative verification requirements are specified in
[HTTP Message Signatures](#http-message-signatures).  The following
illustrates the procedure to verify an incoming signed request:

1. Extract the provider domain from the `sender` field in the
   request body
2. Fetch the Discovery response from
   `https://<provider-domain>/.well-known/ocm` and read its
   `jwksUri` field.  If the Sending Server advertises the `http-sig`
   capability but no `jwksUri` is present, the receiver can discard
   the notification, as described in [Decision to
   Discard](#decision-to-discard)
3. Fetch the public keys from the URL given by `jwksUri`
4. Locate the unique signature carrying the `tag="ocm"` parameter in
   the `Signature-Input` header, disregarding its dictionary label
   (here `sig1`)
5. Extract `keyid` from `Signature-Input` header and find the key
   matching the `kid` value in the [RFC7517] response
6. Reconstruct the signature base from the request using the
   components listed in `Signature-Input` as specified in [RFC9421]
7. Verify the signature using the algorithm derived from the `alg`
   value of that JWK (e.g., Ed25519 [RFC8032]), as described under
   Keys and Algorithms in
   [HTTP Message Signatures](#http-message-signatures)

## Validating the Payload

Following the validation of the signature, the host also confirms
the validity of the payload, as specified under Verification
Requirements in
[HTTP Message Signatures](#http-message-signatures).

As an example, if the payload is about initiating a new share, the file
owner has to be an account from the instance at the origin of the
request.

# Appendix C: Object models

An implementor of OCM MAY choose any internal object model to represent
an _Address Book_, a _Contact_, an _Invite_, a _Provider_, a _Share_,
and a _User_.  The following diagrams are provided to clarify
the concepts and their relationships, as a guide for implementors.

## Address Book

An _OCM Provider_ MAY offer its _Users_ an address book tool, where OCM
Addresses can be stored over time in a labeled and/or searchable way.
This decouples the act by which the OCM Address string is passed into
the Sending Server's database from the selection of the _Receiving
Party_ in preparation for Share Creation.

The Address Book entity maintains a collection of contacts for a user
within the OCM provider.  It serves as the primary mechanism for
managing federated relationships between users across different OCM
Servers. _Contacts_ may be added to the Address Book through the Invite
flow or direct entry.  It provides a convenient way for users to
organize and access their federated contacts, and MAY allow users to
generate _Invites_.

~~~
+-----------------+
|  Address Book   |
|                 |
| - owner: User   |--------+
| - contacts: []  |        |
+-----------------+        |
       |                   |
       | contains          | generates
       | 0..*              |
       v                   v
+-----------------+  +----------------+
|    Contact      |  |    Invites     |
+-----------------+  +----------------+
~~~

### Properties

* __owner__: Reference to the User who owns this address book
* __contacts__: Array of Contact objects stored in the address book

### Relationships

* An Address Book belongs one or more Users.
* An Address Book contains zero or more Contacts.
* An Address Book MAY allow its owner to generate Invites.

## Contact
A Contact represents a federated user relationship established through
the OCM protocol.  Contacts are stored in _Address Books_ and may be
created through the Invite process or via direct entry.  A Contact MAY
of course contain much more detailed information about the referenced
user such as if it was added via _Invites_ or direct entry.

~~~
+-----------------+
|    Contact      |
+-----------------+
| - addedDate     |
| - email         |
| - name          |
| - provider      |
| - userID        |
+-----------------+
       ^
       | referenced by
       |
+-----------------+
|  Address Book   |
+-----------------+
~~~

### Properties

* __addedDate__: Timestamp of when contact was added
* __email__: Contact email address (informational)
* __name__: Human-readable display name
* __userID__: The identifier of the contact at their OCM Server
* __provider__: The contact's OCM Server Address

### Relationships

* A Contact may be referenced by one or more Address Books.

## Invite

The Invite entity represents the bidirectional trust establishment
mechanism in OCM.  It facilitates secure contact exchange between users
on different OCM Servers.

~~~
+-----------------+
|     Invite      |
+-----------------+
| - acceptedTime  |
| - createdTime   |
| - sender: User  |
| - token         |
+-----------------+
       |
       | generated by
       v
+-----------------+
|   Address Book  |
+-----------------+

~~~

### Properties

* __acceptedTime__: Timestamp of invite acceptance (if accepted)
* __createdTime__: Timestamp of invite creation
* __sender__: Reference to the User who sent the Invite
* __token__: Unique, hard-to-guess string generated by Invite Sender
             OCM Server

### Relationships

* An Invite is generated by an Address Book entry action.
* An Invite is associated with exactly one User as the sender.

## Provider

The Provider entity represents an OCM Server's capabilities and
configuration as discovered through the OCM API Discovery process.  It
represents both the Sending Server and Receiving Server roles, and an
implementor might find it useful to have a Provider object model to
store the discovered information about federation peers or other remote
OCM Providers.

The following diagram is illustrative and non-exhaustive.  The single
source of truth for Provider properties is the OCM API Discovery Fields
section; for the box contents below, see the Properties subsection and
the normative capability, criteria, and resource type definitions in
that section.

~~~
            +-----------------------+
            |      Provider         |
            |    (OCM Server)       |
            +-----------------------+
            | - apiVersion          |
            | - directoryEndPoint   |
            | - enabled             |
            | - endPoint            |
            | - inviteAcceptDialog  |
            | - provider            |
            | - tokenEndPoint       |
            | - ...                 |
            +-----------------------+
                   |
                   | exposes
                   |
         +---------+---------+----------------------+
         |                   |                      |
         v                   v                      |
+------------------+  +------------------+          |
| ResourceTypes[]  |  | Capabilities[]   |          |
+------------------+  +------------------+          |
| - name           |  | - enforce-mfa    |          |
| - shareTypes[]   |  | - exchange-token |          |
| - protocols{}    |  | - http-sig       |          |
| - ...            |  | - invites        |          |
+------------------+  | - notifications  |          |
       |              | - protocol-object|          |
       |              | - ...            |          |
       |              +------------------+          |
       |                                            |
       |                           +----------------+
       |                           |
       |                           v
       |              +--------------------------+
       |              |    Criteria[]            |
       |              +--------------------------+
       |              | - allowlist              |
       |              | - denylist               |
       |              | - must-use-http-sig      |
       |              | - must-invite            |
       |              | - must-exchange-token    |
       |              | - ...                    |
       |              +--------------------------+
       |
       | supports
       v
+------------------+
|   Protocols      |
+------------------+
| - ssh            |
| - ssh-receive    |
| - webapp         |
| - webapp-receive |
| - webdav         |
| - webdav-receive |
| - ...            |
+------------------+
~~~

### Properties

* __apiVersion__: Version string of supported OCM API
* __capabilities__: Optional features supported
* __criteria__: Criteria for accepting a Share Creation
* __directoryEndPoint__: URL where the Federations this OCM Server is a
  member of are exposed
* __enabled__: Boolean indicating if OCM service is active
* __endPoint__: Base URI for OCM API endpoints
* __provider__: Friendly branding name
* __resourceTypes__: Array of supported resource types with protocols

## Share

The Share entity represents a policy granting access to a _Resource_
from a Sending Party to a Receiving Party.


~~~
+-----------------+                      +------------------+
|  Sending Party  |                      | Receiving Party  |
+-----------------+                      +------------------+
       |                                        |
       | creates                                | accesses
       v                                        v
+------------------+     notification    +------------------+
|     Share        |-------------------->| Receiving Server |
+------------------+                     +------------------+
| - expiration     |                            |
| - name           |                            | mediates access to
| - owner          |                            v
| - protocol       |                     +------------------+
| - providerId     |                     | Resource (remote)|
| - requirements[] |                     +------------------+
| - resourceType   |
| - sender         |
| - shareType      |
| - shareWith      |
| - state          |
+------------------+
       |
       | governs access to
       v
+-----------------+
|    Resource     |
+-----------------+
~~~

### Properties

* __expiration__: Optional expiration timestamp
* __name__: Human-readable name of the shared Resource
* __owner__: OCM Address of the Resource owner
* __protocol__: Access protocol name and details (webdav, ssh, webapp)
* __providerId__: Unique identifier for the Share at the provider
* __requirements__: Array of access requirements (must-use-mfa,
                    must-exchange-token)
* __resourceType__: Type of resource (file, folder, calendar, etc.)
* __sender__: OCM Address of the party creating the Share
* __shareType__: Type of recipient (user, group, etc.)
* __shareWith__: OCM Address of the Receiving Party
* __state__: Current state of the Share (accepted, pending, deleted)

#### Share States

* __Accepted__: Share accepted, Resource accessible
* __Deleted__: Share removed or expired
* __Pending__: Awaiting acceptance by Receiving Party

### Relationships

* A Share is created by a User (local).
* A Share is received by a User (remote).
* A Share governs access to a Resource.

## User

The User entity represents the party in OCM who can send and receive
Shares and Invites and manage Contacts, and interact with Resources.

~~~
                +-----------------------+
                |        User           |
                +-----------------------+
                | - email               |
                | - name                |
                | - ocmAddress          |
                | - uid                 |
                +-----------------------+
                            |
                  +---------+---------+
                  |                   |
                  | owns              | participates in
                  v                   v
         +------------------+  +------------------+
         |  Address Book    |  |    Shares        |
         +------------------+  +------------------+
         | - contacts[]     |  | - receiving[]    |
         +------------------+  | - sending[]      |
                  |            +------------------+
                  |
                  | issues
                  v
         +------------------+
         |    Invites       |
         +------------------+
         | - sent[]         |
         +------------------+
~~~

### Properties

* __email__: User's email address
* __name__: Human-readable display name
* __ocmAddress__: Full OCM Address
* __uid__: Unique identifier within the OCM Provider

### Relationships

* A User owns one or more Address Book(s).
* A User issues zero or more Invites.
* A User participates in zero or more Shares as Sending or Receiving
  Party.

## Resource

The Resource entity represents the data or service being shared between
OCM Providers.  It is the target of Shares and is accessed by the
Receiving Party through the Sending Server's API.  In general a Resource
is a much more complex entity, but for the purpose of OCM we only need
to model a few key properties.

~~~
+-----------------+
|    Resource     |
+-----------------+
| - location      |
| - owner: User   |
| - resourceID    |
| - type          |
+-----------------+
       ^
       |
       | accessed via
       |
       v
+------------------+
|     Share        |
+------------------+
~~~

### Properties

* __location__: URI or path to access the Resource
* __owner__: Reference to the User who owns the Resource
* __resourceID__: Unique identifier of the Resource
* __type__: Type of Resource (file, folder, calendar, etc.)


# Appendix D: Navigation Index

This appendix is informative.  It points to normative sections and
informative aids; it introduces no new rules.

* __Discovery fields__ - [OCM API Discovery](#ocm-api-discovery),
  [Fields](#fields)
* __Capabilities__ - advertised in `capabilities[]`; see [OCM API
  Discovery](#ocm-api-discovery)
* __Criteria__ - advertised in `criteria[]` as inbound admission gates;
  see [OCM API Discovery](#ocm-api-discovery)
* __Per-share requirements__ - in `protocol.*.requirements[]`; see
  [Share Creation](#share-creation)
* __Per-share protocol shape__ - in `protocol.*` fields; see [Share
  Creation](#share-creation)
* __Same-string note__ - `must-exchange-token` in [OCM API
  Discovery](#ocm-api-discovery) criteria and in share
  `protocol.*.requirements[]`
* __Signing__ - [HTTP Message Signatures](#http-message-signatures),
  [Signing Direction Index](#signing-direction-index)
* __Directory Service__ - [Directory Service](#directory-service);
  the `directoryEndPoint` field is advertised in [OCM API
  Discovery](#ocm-api-discovery)
* __Federation membership__ - propagated with `OCM_SERVER_ADDED` and
  `OCM_SERVER_LEFT`; see [Federation Membership](#federation-membership)
* __Object models__ - [Appendix C: Object
  models](#appendix-c-object-models)
* __Informative diagrams__ - in the OCM-API repository under `diagrams/`

# Changes

This section collects the changes with respect to the previous
version in the IETF datatracker.  It is meant to ease the review
process and it shall be removed when going to RFC last call.
The complete changelog is updated in the OCM-API GitHub repository.

## Version 09
* Promoted the Directory Service to a normative section following the
  Invite Flow, and made it distributed: the membership of a Federation
  is now published by each member at the `directoryEndPoint` advertised
  in its Discovery response, in addition to the pre-existing
  third-party Directory Service.  Two operating models are defined: a
  peer-announced, eventually consistent one, where trust is delegated
  to the OCM Server Administrators, and a cryptographically guaranteed
  one based on [OCM-MLS].  An OCM Server MAY be a member of multiple
  Federations in both models.
* Simplified the Directory payload: the JWS envelope is gone, as trust
  in the peer-announced model rests with the OCM Server Administrators
  who approve every membership change, and the MLS-based model is
  cryptographically guaranteed by construction.  The `federation`
  field is now an object carrying a stable `federationId` and a
  human-readable `name`.
* Introduced the `OCM_SERVER_ADDED` and `OCM_SERVER_LEFT`
  notification types, with `resourceType` set to `federation`, to
  propagate Federation membership between OCM Servers, to be consumed
  by the OCM Server Administrator.  `OCM_SERVER_ADDED` states only
  that the sender's directory now contains the recipient, and
  `OCM_SERVER_LEFT` only that the sender itself is leaving the
  Federation, so that every assertion on the wire is attributable to,
  and limited to, the Administrator who made it.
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
  (Section 6 of [RFC6749]).  Token Requests now use
  `grant_type=refresh_token` and `refresh_token` in place of
  `grant_type=authorization_code` and `code`.
* Where exchange is optional, a receiver can choose legacy WebDAV
  access up front.  A failed exchange now ends the access attempt.
* Fixed signatures and examples.

## Version 08
* Introduced an `apps` array in the `webapp` protocol payload, listing
  the available web applications each with the media types it can
  handle.  It replaces the `appName` and `mediaTypes` properties.
* Introduced a CONTACT_REMOVED notification.
* Added reference to the OpenAPI protocol specification.

## Version 08
* Introduced an `apps` array in the `webapp` protocol payload, listing
  the available web applications each with the media types it can
  handle.  It replaces the `appName` and `mediaTypes` properties.
* Introduced a CONTACT_REMOVED notification.
* Added reference to the OpenAPI protocol specification.

## Version 07
* Required the `keyid` signature parameter and that it matches the
  `kid` of the verification key in the signer's JWK Set.
* The HTTP Message Signature algorithm is now derived from the JWK
  identified by `keyid`, per Section 3.3.7 of [RFC9421], instead of
  being restricted to the "HTTP Signature Algorithms" registry; the
  `alg` signature parameter is optional and checked for consistency.
* Replaced the unregistered `/.well-known/jwks.json` endpoint with a
  `jwksUri` field in the Discovery response, from which the location
  of the JWK Set for HTTP Message Signatures is discovered.
* The `Date` header is no longer covered by signatures: freshness is
  anchored on the `created` signature parameter (see Section 7.2.4
  of [RFC9421]).
* Clarified that `created` bounds the lifetime of a captured
  signature but does not by itself detect replay within that window
  (see Section 7.2.2 of [RFC9421]).
* `jwksUri` and `{tokenEndPoint}` transport: HTTPS remains mandatory,
  with the same HTTP fallback allowance for testing setups that the
  Discovery Process has; dropped the HTTPS-only schema pattern from
  spec.yaml accordingly.
* Appendix B now defers the missing-`jwksUri` case to [Decision to
  Discard](#decision-to-discard) instead of stating a stronger
  requirement in an informative section.
* Updated the signature examples: replaced the legacy `Digest` header
  with `Content-Digest` [RFC9530] and applied [RFC8792] line
  wrapping.
* Added informative aids: same-string note for `must-exchange-token`,
  Appendix D criteria label fix, [Signing Direction
  Index](#signing-direction-index), the Navigation Index appendix,
  and companion diagrams under `diagrams/` in the OCM-API repository.
* Rehaul of the Notification (formerly "Share Acceptance
  Notification") endpoint and payload, and adaptation of the IANA
  registries.  The core notifications have now been fully spelled
  out, clarifying their scope.
* Introduced an `encryption` optional object in the Share Creation
  payload, and defined a corresponding Encryption Schemes OCM IANA
  Registry.

## Version 06
* Introduced IANA Registries for resource types, protocols, share
  types, and share payloads, and populated them with all relevant
  values defined in this document.
* Moved the `federation` share type definition along with the
  corresponding share payload description to the [OCM-MLS] Draft.
* Improved the http-sig related text, and promoted it from an
  appendix to a normative section. In addition, made the use of
  http-sig a MUST for implementations that offer it as capability.
* Sorted the Terms and removed duplicates.
* Addressed the IANA early review: added the Status field to the
  Well-Known URI registration, added section references to the
  JSContact registrations, moved the creation of the JSContact enum
  values subregistry to a dedicated subsection, and reformatted the
  registration templates so each field renders on its own line.

## Version 05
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
* On a Share Creation, made the `sharedSecret` a required parameter for
  all protocol payloads that specify it.
* Fixed all example URIs to use `example.org` across the spec.
* Improved the JWKS-related text and fixed obsoleted references.
* Removed the already deprecated `/ocm-provider` endpoint and the
  draft-cavage public key advertisement in the OCM Discovery endpoint
  as all known implementations have migrated to the recommended
  alternatives.

## Version 04
* Clarified that the diagrams in Appendix D are illustrative and
  not normative.
* Minor formatting fixes.

## Version 03
* Fixed formatting of artworks, code blocks and bullet lists.

## Version 02
* Added the _Changes_ section.

## Version 01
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


# Acknowledgements

Our deepest thanks and appreciation go to the people who started the
work on what would become this specification in 2015.  In particular we
want to thank (in alphabetical order) Guido Aben, Russell Albert,
Holger Angenent, David Antoš, Hrachya Astsatryan, Kurt Bauer,
Charles du Jeu, Andreas Eckey, David Gillard, Andranik Hayrapetyan Wahi,
Dimitri van Hees, Christoph Herzog, David Jericho, Frank Karlitschek,
Christian Kracher, Ralph Krimmel, Massimo Lamanna, Simon Leinen,
Jari Miettinen, Jakub Moscicki, Frederik Orellana, Vlad Roman,
Christian Schmitz, Woojin Seok, Rogier Spoor, Christian Sprajc,
Peter Szegedi, Ron Trompert, Benedikt Wegmann and Jonathan Xu.

We would also like to thank Ishank Arora, Gianmaria Del Monte,
Jörn Friedrich Dreyer, Richard Freitag, Hugo González Labrador,
Matthias Kraus, Maxence Lange, Lovisa Lugnegård, Thibault Meunier,
Sandro Mesterheide, Antoon Prins, Justin Richer and Björn Schießle for
their direct contributions to the specification.

Over the years many more people have been involved in the development
of OCM.  We would like to thank all of them for their contributions,
including Jean-Thomas Acquaviva, Samuel Alfageme Sainz,
Karsten Asshauer, Miroslav Bauer, Felix Böhm, Maciej Brzeźniak,
Diogo Castro, Gavin Charles Kennedy, Jarosław Czub, Milan Danecek,
Michael D'Silva, Lukasz Dutka, Pedro Ferreira, Renato Furter,
Klaas Freitag, Raman Ganguly, Eva Gergely, Hilary Goodson, Daniel Halbe,
Dave Heyns, Jan Holesovsky, Jan Hornicek, Carina Kemp, Fergus Kerins,
Andreas Klotz, Matthias Knoll, Christian Kracher, Mario Lassnig,
Claudius Laumanns, Anthony Leroy, Patrick Maier, Vladislav Makarenko,
Anna Manou, Rita Meneses, Zheng Meyer-Zhao, Crystal Michelle Chua,
Yoann Moulin, Daniel Müller, Frederik Müller, Rasmus Munk,
Michał Orzechowski, Jacek Pawel Kitowski, Enrique Pérez Arnaud, Iosif
Peterfi, Alessandro Petraro, Rene Ranger, Angelo Romasanta, David
Rousse, Carla Sauvanaud, Klaus Scheibenberger, Marcin Sieprawski,
Tilo Steiger, C.D. Tiwari, Alejandro Unger and Tom Wezepoel.

Work on this document has been partially funded over the years by
multiple projects and funding agencies:

- The [CS3MESH4EOSC][cs3mesh] project "Interactive and agile/responsive
sharing mesh of storage, data and applications for EOSC", whose key
result was [Science Mesh][sciencemesh], received funding from the
European Union's Horizon 2020 research and innovation programme under
Grant Agreement no. [863353][cordis-cs3mesh].
- [NLnet][nlnet] through the [NGI0 Core Fund][nlnet-core], with
financial support from the European Commission's
[Next Generation Internet][ngi] programme under grant agreement
No. [101092990][cordis-ocm].
- The [EOSC Data Commons][eoscdc] project "Services for inter- and
cross-disciplinary data discovery, access, sharing and reuse in the
EOSC Federation", received funding from the European Union under Grant
Agreement no. [101188179][cordis-eoscdc].
- [Sovereign Tech Agency][sta] through the [Tech Fund][sta-fund], with
a specific [project][sta-ocm].

[cs3mesh]: https://cs3mesh4eosc.eu/
[sciencemesh]: https://cs3mesh4eosc.eu/science-mesh
[nlnet]: https://www.nlnet.nl/
[nlnet-core]: https://www.nlnet.nl/core
[ngi]: https://ngi.eu/
[cordis-cs3mesh]: https://cordis.europa.eu/project/id/863353
[cordis-ocm]: https://cordis.europa.eu/project/id/101092990
[eoscdc]: https://www.eosc-data-commons.eu/
[cordis-eoscdc]: https://cordis.europa.eu/project/id/101188179
[sta]: https://www.sovereign.tech/
[sta-ocm]: https://www.sovereign.tech/tech/open-cloud-mesh
[sta-fund]: https://www.sovereign.tech/programs/fund

--- back
