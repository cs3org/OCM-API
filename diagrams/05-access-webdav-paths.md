# WebDAV Resource Access Paths

This example uses `protocol.webdav` and starts without a usable
access token. The Receiving Server checks the WebDAV URI and
token endpoint separately. See
[Resource Access](../IETF-OCM.md#resource-access).
Diagrams add no new normative rules.

```mermaid
flowchart TD
    START["Read sender discovery<br/>and WebDAV requirements"]
    START --> URI{"Absolute WebDAV URI?"}
    URI -- "Yes" --> ABS["Use the URI from the share"]
    URI -- "No" --> MATCH{"WebDAV prefix for the<br/>shared resource type?"}
    MATCH -- "No" --> STOP
    MATCH -- "Yes" --> REL["Resolve using that prefix"]
    ABS --> DAV{"WebDAV destination allowed<br/>by policy and HTTPS rules?"}
    REL --> DAV
    DAV -- "No" --> STOP
    DAV -- "Yes" --> EXW{"Exchange required or secret<br/>already sent for exchange?"}
    EXW -- "Yes" --> TOKEN{"Exchange available?"}
    EXW -- "No" --> ATT{"Exchange offered and selected?"}
    ATT -- "Yes" --> POLICY
    ATT -- "No" --> LEG["Use legacy sharedSecret"]
    TOKEN -- "No" --> STOP["Stop this access attempt"]
    TOKEN -- "Yes" --> POLICY{"tokenEndPoint allowed<br/>by policy and HTTPS rules?"}
    POLICY -- "No" --> STOP
    POLICY -- "Yes" --> POST["Signed POST to tokenEndPoint"]
    POST -- "Success" --> BEAR["Use the issued access token"]
    POST -- "Redirect or failure" --> STOP
    BEAR --> MFA["Enforce must-use-mfa if present"]
    LEG --> MFA
    MFA --> PROP["PROPFIND with selected credential"]
    PROP -- "Success" --> DONE["Resource access complete"]
    PROP -- "Redirect or failure" --> STOP

    classDef disc fill:#e8f0fe,stroke:#1a73e8,color:#174ea6
    classDef gate fill:#fef7e0,stroke:#b06000,color:#7a5900
    classDef ok fill:#e6f4ea,stroke:#188038,color:#0d652d
    classDef fail fill:#fce8e6,stroke:#d93025,color:#a50e0e
    classDef term fill:#f7d4d0,stroke:#d93025,color:#a50e0e
    classDef neutral fill:#f1f3f4,stroke:#5f6368,color:#3c4043
    classDef share fill:#fce4ec,stroke:#ad1457,color:#9c0066
    classDef sign fill:#e0f7fa,stroke:#00838f,color:#006064
    classDef verify fill:#e8eaf6,stroke:#3949ab,color:#1a237e

    class START,ABS,REL disc
    class EXW,ATT,TOKEN,POLICY,MFA,URI,MATCH,DAV gate
    class BEAR,PROP,DONE ok
    class POST sign
    class STOP fail
    class LEG neutral
```

- [Discovery](../IETF-OCM.md#ocm-api-discovery) supplies
  `tokenEndPoint` and the WebDAV prefix for the resource type.
  A relative URI and the deprecated `protocol.options` path both
  need that prefix. An absolute URI does not. Resolve the WebDAV
  destination before requesting a token.
  Both destinations may be on other origins.
  HTTP is limited to test setups with test credentials.
- Exchange needs the sender's `exchange-token` capability and
  `tokenEndPoint`. Every [Token Request](../IETF-OCM.md#token-request)
  is signed. A failed exchange ends the access attempt.
- For a WebDAV-only share without `must-exchange-token`, the receiver
  may choose legacy access before exchanging the secret. Once sent in
  a Token Request, the same secret cannot be used directly for WebDAV.
  See the [Decision Table](../IETF-OCM.md#decision-table).
- The receiver does not follow redirects on Token Requests or
  authenticated WebDAV requests. A failed WebDAV request never causes
  a retry with `sharedSecret` in place of a token.
