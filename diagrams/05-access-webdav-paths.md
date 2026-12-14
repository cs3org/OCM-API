# WebDAV Resource Access Paths

This example starts without a usable WebDAV access token.
Diagrams add no new normative rules; see IETF-OCM.md.

```mermaid
flowchart TD
    START["Read sender discovery<br/>and WebDAV requirements"]
    START --> EXW{"Exchange required or secret<br/>already sent for exchange?"}
    EXW -- "Yes" --> TOKEN{"Exchange available?"}
    EXW -- "No" --> ATT{"Choose available exchange?"}
    ATT -- "Yes" --> TOKEN
    ATT -- "No" --> LEG["Use legacy sharedSecret"]
    TOKEN -- "No" --> STOP["Stop this access attempt"]
    TOKEN -- "Yes" --> POST["Signed POST to tokenEndPoint"]
    POST -- "Success" --> BEAR["Use the issued access token"]
    POST -- "Failure" --> STOP
    BEAR --> MFA["Enforce must-use-mfa if present"]
    LEG --> MFA
    MFA --> URI["Use the absolute URI or resolve<br/>against the WebDAV prefix"]
    URI --> PROP["PROPFIND with selected credential"]

    classDef disc fill:#e8f0fe,stroke:#1a73e8,color:#174ea6
    classDef gate fill:#fef7e0,stroke:#b06000,color:#7a5900
    classDef ok fill:#e6f4ea,stroke:#188038,color:#0d652d
    classDef fail fill:#fce8e6,stroke:#d93025,color:#a50e0e
    classDef term fill:#f7d4d0,stroke:#d93025,color:#a50e0e
    classDef neutral fill:#f1f3f4,stroke:#5f6368,color:#3c4043
    classDef share fill:#fce4ec,stroke:#ad1457,color:#9c0066
    classDef sign fill:#e0f7fa,stroke:#00838f,color:#006064
    classDef verify fill:#e8eaf6,stroke:#3949ab,color:#1a237e

    class START,URI disc
    class EXW,ATT,TOKEN,MFA gate
    class BEAR,PROP ok
    class POST sign
    class STOP fail
    class LEG neutral
```

- For a WebDAV-only share without `must-exchange-token`, the receiver
  may choose legacy access before exchanging the secret. Once sent
  in a [Token Request](../IETF-OCM.md#token-request), the same secret
  cannot be used directly for WebDAV.
- Exchange needs the sender's `exchange-token` capability and
  `tokenEndPoint`. Every Token Request is signed. A failed exchange
  ends this access attempt.
- The [Discovery](../IETF-OCM.md#ocm-api-discovery) response supplies
  the WebDAV prefix for a relative URI. See
  [Resource Access](../IETF-OCM.md#resource-access).
