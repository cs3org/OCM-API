# Consuming a Peer Discovery Document

Informative: Sending Server preflight before Share Creation.
Diagrams add no new normative rules; see IETF-OCM.md.

```mermaid
flowchart TD
    START["Sending Server<br/>about to create share"]
    START --> FETCH["Read receiver discovery"]
    FETCH --> WA{"Offer WebApp?"}
    WA -- "Yes" --> WAY{"Sender offers exchange-token<br/>and tokenEndPoint?"}
    WAY -- "Yes" --> CAN{"Receiver advertises<br/>exchange-token?"}
    CAN -- "Yes" --> BIND["Include must-exchange-token<br/>for each offered protocol"]
    CAN -- "No" --> WOMIT
    WAY -- "No" --> WOMIT["Omit WebApp"]
    WOMIT --> LEFT{"WebDAV still offered?"}
    LEFT -- "No" --> STOP["No share"]
    LEFT -- "Yes" --> STRICT{"Receiver requires exchange?"}
    WA -- "No, WebDAV only" --> STRICT
    STRICT -- "Yes" --> SENDCHK{"Sender offers exchange-token<br/>and tokenEndPoint?"}
    SENDCHK -- "Yes" --> BIND
    SENDCHK -- "No" --> STOP
    STRICT -- "No" --> VOL{"Require exchange voluntarily?"}
    VOL -- "Yes" --> PEER{"Receiver offers exchange-token?"}
    PEER -- "Yes" --> SENDCHK
    PEER -- "No" --> OMIT["Normally omit<br/>must-exchange-token"]
    VOL -- "No" --> OMIT
    BIND --> RT["Check advertised resource type,<br/>share type and protocols"]
    OMIT --> RT
    RT --> OKAY{"Supported combination or<br/>file, user, WebDAV exception?"}
    OKAY -- "Yes" --> BUILD["Create share"]
    OKAY -- "No" --> STOPRT["SHOULD NOT create share"]
    BUILD --> SEND["POST /shares<br/>(sign if http-sig)"]

    classDef disc fill:#e8f0fe,stroke:#1a73e8,color:#174ea6
    classDef gate fill:#fef7e0,stroke:#b06000,color:#7a5900
    classDef ok fill:#e6f4ea,stroke:#188038,color:#0d652d
    classDef fail fill:#fce8e6,stroke:#d93025,color:#a50e0e
    classDef term fill:#f7d4d0,stroke:#d93025,color:#a50e0e
    classDef neutral fill:#f1f3f4,stroke:#5f6368,color:#3c4043
    classDef share fill:#fce4ec,stroke:#ad1457,color:#9c0066
    classDef sign fill:#e0f7fa,stroke:#00838f,color:#006064
    classDef verify fill:#e8eaf6,stroke:#3949ab,color:#1a237e

    class START,FETCH,RT disc
    class WA,WAY,CAN,LEFT,STRICT,VOL,PEER,SENDCHK,OKAY gate
    class BIND,BUILD,SEND share
    class STOP,STOPRT fail
    class WOMIT,OMIT neutral
```

- This example covers WebDAV and WebApp. If the sender keeps WebApp
  in the offer, it includes `must-exchange-token` for both protocols
  when both are offered. This example omits WebApp if the receiver
  does not advertise `exchange-token`.
- Check the receiver's `criteria` even after omitting WebApp. See
  [Share Creation](../IETF-OCM.md#share-creation) for the conditions
  on voluntary exchange and the `file`, `user`, `webdav` exception.
- See [Discovery](../IETF-OCM.md#ocm-api-discovery) for the roles of
  `capabilities` and `criteria`.
