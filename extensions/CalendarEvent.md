# Calendar Event Invitations in Open Cloud Mesh

The decical project, contact via this repository's issue tracker.

## Abstract

This document specifies the `calendar-event` OCM Resource Type: one
calendar event, or one recurring series, offered to one attendee on another
OCM Server. The event is carried inline with the `embedded` protocol
[OCM-EMBEDDED] as an iTIP [RFC5546] scheduling message encoded as jCal
[RFC7265]. Attendee answers and cancellation use the share lifecycle
notifications of [OCM]. The result is meeting invitations between OCM
Servers that are authenticated by HTTP Message Signatures instead of being
parsed out of e-mail.

## 1. Introduction

Calendar invitations between organisations are today carried by e-mail
(iMIP, [RFC6047]). The receiving calendar cannot tell whether a message
really comes from the organizer's server, answers travel back the same
unauthenticated way, and every server needs a mail path.

OCM already connects servers that host calendars, discovers their
capabilities, and signs every request between them. Its registries
explicitly anticipate calendar events as a resource type. This document
fills that gap with the smallest possible definition:

* the payload is the existing iTIP message, so calendar servers process it
  with the same code that handles e-mailed invitations;
* it is carried with the existing `embedded` protocol, so no access
  protocol, URL or credential is involved;
* answers and cancellation are the existing `SHARE_ACCEPTED`,
  `SHARE_DECLINED` and `SHARE_UNSHARED` notifications.

## 2. Conventions and Terminology

The key words MUST, MUST NOT, REQUIRED, SHALL, SHALL NOT, SHOULD, SHOULD
NOT, RECOMMENDED, NOT RECOMMENDED, MAY and OPTIONAL are to be interpreted as
described in BCP 14 [RFC2119] [RFC8174] when, and only when, they appear in
all capitals.

The terminology of [OCM] applies. In addition:

* **Organizer** — the user who owns the event; their OCM Server is the
  Sending Server.
* **Attendee** — the user the event is offered to; their OCM Server is the
  Receiving Server.
* **Invitation** — one Share of a `calendar-event` Resource with one
  Attendee. An event with several remote Attendees is offered as one Share
  per Attendee.

## 3. The `calendar-event` Resource Type

A `calendar-event` Resource is one iCalendar `VEVENT` identified by its
`UID`, including any recurrence overrides with the same `UID` [RFC5545].

The Resource is versioned by the iCalendar `SEQUENCE` property, with the
semantics of [RFC5546] Section 2.1.4.

## 4. Share Payload: `calendar-event` / `user` / `embedded`

### 4.1. Share Creation Notification

A Sending Server invites an Attendee by sending a Share Creation
Notification [OCM] with:

* `resourceType`: `calendar-event`;
* `shareType`: `user`;
* `shareWith`: the Attendee's OCM Address;
* `owner` and `sender`: the Organizer's OCM Address;
* `providerId`: an identifier unique to this Invitation at the Sending
  Server;
* `name`: a display name for the Invitation. It SHOULD be the event's
  `SUMMARY`; it MAY be a neutral text such as "Invitation" when the event
  details are not to be disclosed to the Receiving Server (see Section 8 and Appendix A);
* `protocol`: the `multi` representation with an `embedded` member
  [OCM-EMBEDDED].

The value of `embedded` MUST be a JSON object with these members:

* `uid` (string, REQUIRED) — the event's `UID`;
* `sequence` (integer, REQUIRED) — the event's `SEQUENCE`;
* `itip` (array, REQUIRED unless another representation is agreed, see
  Appendix A) — an iTIP message in jCal, with `METHOD:REQUEST`.

`uid` and `sequence` repeat values of the iTIP message so that a Receiving
Server can order and de-duplicate Invitations without parsing it, and so
that they remain available when the event itself is end-to-end encrypted
(Appendix A). When `itip` is present they MUST equal the `UID` and
`SEQUENCE` of its `VEVENT`.

The iTIP message:

* MUST contain exactly one `UID`;
* MUST contain an `ORGANIZER` property identifying the Organizer and an
  `ATTENDEE` property identifying the Attendee (Section 4.4);
* SHOULD list the other Attendees of the event as well, as in any iTIP
  `REQUEST`;
* SHOULD include `VTIMEZONE` components for every `TZID` it references.

Example:

```json
{
  "shareWith": "bo@cloud.example.org",
  "name": "Design review",
  "description": "",
  "providerId": "7b2b1c3e-55d1-4c47-9a40-3f5e9c2f0b61",
  "owner": "anna@sender.example.org",
  "ownerDisplayName": "Anna",
  "sender": "anna@sender.example.org",
  "senderDisplayName": "Anna",
  "shareType": "user",
  "resourceType": "calendar-event",
  "protocol": {
    "name": "multi",
    "embedded": {
      "uid": "0e8f4a52-1d0c-4f7e-8a51-6f2b0d9e1a77",
      "sequence": 1796074000,
      "itip": ["vcalendar",
        [["version", {}, "text", "2.0"],
         ["prodid", {}, "text", "-//example//EN"],
         ["method", {}, "text", "REQUEST"]],
        [["vevent",
          [["uid", {}, "text", "0e8f4a52-1d0c-4f7e-8a51-6f2b0d9e1a77"],
           ["dtstamp", {}, "date-time", "2026-11-30T10:00:00Z"],
           ["dtstart", {"tzid": "Europe/Stockholm"}, "date-time", "2026-12-02T10:30:00"],
           ["duration", {}, "duration", "PT1H"],
           ["summary", {}, "text", "Design review"],
           ["sequence", {}, "integer", 1796074000],
           ["organizer", {"cn": "Anna"}, "cal-address", "ocm:anna@sender.example.org"],
           ["attendee", {"cn": "Bo", "partstat": "NEEDS-ACTION", "rsvp": "TRUE"},
             "cal-address", "ocm:bo@cloud.example.org"]],
          []]]]
    }
  }
}
```

### 4.2. Updates

To change an Invitation (new time, place, text, Attendees), the Sending
Server sends the Share Creation Notification again with the same
`providerId` and a higher `sequence`.

A Receiving Server:

* MUST treat a Share Creation Notification whose `providerId` and Organizer
  match an existing Invitation as an update of it;
* MUST ignore it if its `sequence` is lower than or equal to the stored
  one, or if its `uid` differs from the stored one;
* MUST ignore it if the Invitation was withdrawn (Section 4.6), as
  withdrawal is terminal [OCM].

[OCM] does not define how an existing Share is updated; re-sending the Share
Creation Notification is what existing implementations already do for
other resource types, and needs no new notification type.

### 4.3. Receiving Server processing

On receipt, after verifying the request signature as required by [OCM], the
Receiving Server:

1. MUST reject (HTTP 400) a payload that does not satisfy Section 4.1, or
   whose iTIP `ORGANIZER` is not the `sender`, or whose `ATTENDEE`
   properties do not include `shareWith`;
2. MUST NOT dereference any URI found in the event (e.g. `URL`, `ATTACH`)
   as part of processing the Share [OCM-EMBEDDED];
3. SHOULD present the Invitation to the Attendee the way it presents
   invitations received by other means — typically by applying the iTIP
   `REQUEST` to the Attendee's calendar with `PARTSTAT=NEEDS-ACTION`;
4. responds with HTTP 201 as for any Share [OCM].

### 4.4. Calendar user addresses

iTIP identifies calendar users by `cal-address` URIs. In a `calendar-event`
Invitation, OCM users are written as `ocm:` followed by their OCM Address,
e.g. `ocm:bo@cloud.example.org`. A Receiving Server SHOULD treat the
`ATTENDEE` equal to `ocm:<shareWith>` as the local Attendee and MAY rewrite
it to the user's local calendar user address before applying the message.
A server that sends replies or updates by other means (e.g. iMIP) MUST NOT
attempt to deliver to an `ocm:` address by e-mail.

(The `ocm` URI scheme is not registered. Registering it, or reusing an
existing scheme, is an open question for the OCM community.)

### 4.5. Answers

When the Attendee answers, the Receiving Server sends a Notification [OCM]
to the Sending Server with `resourceType` `calendar-event`:

| Answer | `notificationType` | iTIP `PARTSTAT` |
|---|---|---|
| Accept | `SHARE_ACCEPTED` | `ACCEPTED` |
| Tentative | `SHARE_ACCEPTED` | `TENTATIVE` |
| Decline | `SHARE_DECLINED` | `DECLINED` |

The `notification` object MUST contain `file.providerId` (the Invitation's
`providerId`, as for every share lifecycle notification [OCM]) and SHOULD
contain `itip`: an iTIP message in jCal with `METHOD:REPLY`, the event's
`UID` and the `SEQUENCE` answered, the `ORGANIZER`, and one `ATTENDEE` —
the answering user — with its `PARTSTAT`.

The Sending Server MUST select the Invitation by `file.providerId` and MUST
verify that the Notification comes from the Attendee's server, as [OCM]
requires for `SHARE_ACCEPTED` and `SHARE_DECLINED`. It MUST reject (HTTP
400) an `itip` that is not a `REPLY` or whose `PARTSTAT` contradicts the
notification type. Without `itip`, `SHARE_ACCEPTED` means `ACCEPTED` and
`SHARE_DECLINED` means `DECLINED`. The answer is then applied to the
Organizer's copy of the event as an iTIP `REPLY` would be.

An Attendee MAY change their answer; each change is a new Notification.

Example:

```json
{
  "notificationType": "SHARE_ACCEPTED",
  "resourceType": "calendar-event",
  "providerId": "7b2b1c3e-55d1-4c47-9a40-3f5e9c2f0b61",
  "notification": {
    "file": { "providerId": "7b2b1c3e-55d1-4c47-9a40-3f5e9c2f0b61" },
    "itip": ["vcalendar", [["method", {}, "text", "REPLY"]],
      [["vevent",
        [["uid", {}, "text", "0e8f4a52-1d0c-4f7e-8a51-6f2b0d9e1a77"],
         ["sequence", {}, "integer", 1796074000],
         ["organizer", {}, "cal-address", "ocm:anna@sender.example.org"],
         ["attendee", {"partstat": "TENTATIVE"}, "cal-address", "ocm:bo@cloud.example.org"]],
        []]]]
  }
}
```

### 4.6. Cancellation

To cancel the event for an Attendee, or to remove the Attendee from it, the
Sending Server sends `SHARE_UNSHARED` with `notification.file.providerId`.
The Receiving Server applies it as an iTIP `CANCEL` of that `UID` for the
Attendee. Withdrawal is terminal [OCM].

Cancelling a single occurrence of a series is an update (Section 4.2): an
iTIP `REQUEST` with that occurrence excluded or overridden with
`STATUS:CANCELLED`.

## 5. Discovery

A server supporting this specification advertises, in addition to the
requirements of [OCM-EMBEDDED]:

```json
{ "name": "calendar-event", "shareTypes": ["user"],
  "protocols": { "embedded": "", "embedded-receive": "" } }
```

A Sending Server MUST NOT send a `calendar-event` Share to a server that
does not advertise `embedded-receive` for this resource type. It MAY fall
back to other means (e.g. iMIP, or a read-only file share of an `.ics`
document) and SHOULD tell the Organizer that answers will not come back.

## 6. Implementation status (informative)

Two independent implementations exist and have been tested against each
other: decical (sender and receiver, including Appendix A) and an app for
Nextcloud 33–35 (receiver; sends answers), which applies Invitations with
Nextcloud's own iTIP processing so they appear in its Calendar like e-mailed
ones.

## 7. Interoperability notes

* Implementations that require a `sharedSecret` in every Share Creation
  Notification reject `embedded` Shares that carry no access credential. A Sending Server MAY add
  `protocol.options.sharedSecret` with a random value for such receivers;
  it grants nothing. Such a value also lets the Receiving Server resolve
  the Organizer of later Notifications from the secret.
* Some implementations cannot verify signed Notifications for resource
  types whose provider cannot name the sender. That is a defect of the
  receiver; Sending Servers SHOULD still sign.

## 8. Security and privacy considerations

* **Authenticity.** Every Share and Notification is signed [OCM]. The
  Receiving Server verifies that the iTIP `ORGANIZER` is the signing
  `sender`; the Sending Server verifies that an answer comes from the
  Attendee's server. Within one server, the server is trusted to assert
  which of its users is acting, as everywhere in [OCM].
* **Disclosure.** An Invitation discloses one event to the Attendee's
  server, including the list of Attendees. Organizers SHOULD be told before
  inviting someone on another server. Appendix A describes how to keep the
  event content end-to-end encrypted where both servers support it.
* **Replay and ordering.** `sequence` and the terminal withdrawal rule make
  re-sent or reordered Share Creation Notifications harmless.
* **Size.** Receivers SHOULD limit the size of the embedded value
  (64 KiB is ample for one event with overrides) and the number of
  recurrence instances they expand.
* **No server-side request forgery.** The embedded representation is never
  fetched from anywhere; URIs inside the event are data.

## 9. IANA considerations

Registration in the "OCM Resource Types" registry:

| Resource Type | Description | Reference |
|---|---|---|
| calendar-event | One calendar event (or recurring series) offered to an attendee | This document |

Registration in the "OCM Share Payloads" registry:

| Resource Type | Share Type | Protocols | Reference |
|---|---|---|---|
| calendar-event | user | embedded | This document |

The notification types used (`SHARE_ACCEPTED`, `SHARE_DECLINED`,
`SHARE_UNSHARED`) are already registered by [OCM]; this document extends
their use to the `calendar-event` resource type.

## Appendix A. End-to-end encrypted invitations (informative)

This appendix describes the scheme used between decical servers; it is
informative and not required by this document.

Between servers that both advertise the capability `decical-sealed-v1`,
the `embedded` value MAY carry the iTIP message encrypted to the
Attendee's public key instead of `itip`:

```json
{ "uid": "…", "sequence": 1796074000,
  "scheme": "decical-x25519-v1",
  "sealed": { "alg": "X25519-A256GCM", "epk": "…", "iv": "…", "ct": "…" } }
```

`sealed` is an ephemeral-static X25519 key agreement with the Attendee's
published key, HKDF-SHA-256, and AES-256-GCM over the jCal text, with the
associated data `decical/invite/v1|<organizer>|<attendee>|<uid>`. The
servers see only `uid`, `sequence` and ciphertext; the Attendee's client
decrypts and MUST check that the decrypted message's `UID` and `SEQUENCE`
equal the outer values. `name` is then a neutral "Invitation". Answers are
sent as in Section 4.5; the REPLY discloses no event content.

[OCM]'s own `encryption` field and "OCM Encryption Schemes" registry could
host this scheme in the future.

## References

* [OCM] Open Cloud Mesh, draft-ietf-ocm (`IETF-OCM.md` in this repository).
* [OCM-EMBEDDED] Lo Presti, Welander: Embedded JSON Resources in Open Cloud
  Mesh (`extensions/Embedded.md` in this repository).
* [RFC2119], [RFC8174] Key words.
* [RFC5545] Internet Calendaring and Scheduling Core Object Specification
  (iCalendar).
* [RFC5546] iCalendar Transport-Independent Interoperability Protocol
  (iTIP).
* [RFC6047] iCalendar Message-Based Interoperability Protocol (iMIP).
* [RFC7265] jCal: The JSON Format for iCalendar.
