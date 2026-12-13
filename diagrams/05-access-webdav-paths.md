# WebDAV Resource Access Paths

The Receiving Server checks the token endpoint from discovery and
the WebDAV URI from the share separately. This diagram illustrates
[Resource Access](../IETF-OCM.md#resource-access) for `protocol.webdav`.

```mermaid
flowchart TD
    START["Read sender discovery<br/>and WebDAV requirements"]
    START --> EXW{"must-exchange-token?"}
    EXW -- "Yes" --> TOKEN{"tokenEndPoint allowed<br/>by policy and HTTPS rules?"}
    EXW -- "No" --> ATT{"Exchange offered<br/>and attempted?"}
    ATT -- "Yes" --> TOKEN
    ATT -- "No" --> LEG["Use sharedSecret"]
    TOKEN -- "Yes" --> POST["Signed POST to tokenEndPoint"]
    TOKEN -- "No" --> REQUIRED{"Exchange required?"}
    POST -- "Success" --> BEAR["Use short-lived token"]
    POST -- "Redirect or failure" --> REQUIRED
    REQUIRED -- "Yes" --> STOP["Stop access"]
    REQUIRED -- "No" --> LEG
    BEAR --> MFA["Enforce must-use-mfa if present"]
    LEG --> MFA
    MFA --> URI{"Absolute WebDAV URI?"}
    URI -- "Yes" --> ABS["Use the URI from the share"]
    URI -- "No" --> REL["Resolve using the sender's<br/>discovered WebDAV prefix"]
    ABS --> DAV{"WebDAV destination allowed<br/>by policy and HTTPS rules?"}
    REL --> DAV
    DAV -- "No" --> STOP
    DAV -- "Yes" --> PROP["PROPFIND with selected credential"]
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
    class EXW,ATT,TOKEN,REQUIRED,MFA,URI,DAV gate
    class BEAR,PROP,DONE ok
    class POST sign
    class STOP fail
    class LEG neutral
```

- [Discovery](../IETF-OCM.md#ocm-api-discovery) supplies
  `tokenEndPoint` and the WebDAV prefix for a relative URI.
  Either destination can have a different origin from discovery.
  HTTP is limited to test setups with test credentials.
- A redirect fails the request. The receiver never follows it.
  If the [token request](../IETF-OCM.md#token-request) fails, only
  optional exchange falls back to `sharedSecret`. The receiver still
  checks the WebDAV destination before sending that credential.
- A failed WebDAV request never triggers a retry with `sharedSecret`
  in place of a token. See
  [Resource Access](../IETF-OCM.md#resource-access).
- `must-use-mfa` in requirements triggers MFA enforcement before access.
- Signed POST to `{tokenEndPoint}` applies when the sender advertises
  `http-sig`; see [Code Flow](../IETF-OCM.md#code-flow).
