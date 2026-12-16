# WebApp Token Exchange Access

Informative: Receiving Server presents a shared WebApp to the user.
Diagrams add no new normative rules; see IETF-OCM.md.

```mermaid
sequenceDiagram
    autonumber
    actor RP as Receiving Party
    participant B as Receiving Party Browser
    box Receiving Server
        participant RS as Receiving Server
    end
    box Token service
        participant TE as Advertised tokenEndPoint
    end
    box Sending WebApp
        participant SWA as protocol.webapp.uri
    end

    RP->>B: Open shared WebApp in local UI
    B->>RS: Request WebApp presentation
    RS->>RS: Intersect webapp targets<br/>with webapp-receive.targets

    alt No common target
        RS-->>B: WebApp unusable for this share
    else Common target (iframe or blank)
        opt must-use-mfa in requirements
            RS->>B: Ensure MFA session
            B-->>RS: MFA session established
        end

        RS->>RS: Check tokenEndPoint against<br/>local policy and HTTPS rules
        break Destination refused
            RS-->>B: WebApp unavailable
        end

        Note over RS,TE: A redirect fails the exchange.<br/>No form is sent on failure.
        Note over RS,TE: sharedSecret stays<br/>server-side.
        Note over RS,TE: WebApp requirements carry<br/>must-exchange-token.

        Note over RS,TE: Signed POST to tokenEndPoint
        RS->>TE: grant_type=refresh_token<br/>client_id=receiver.example.org<br/>refresh_token=sharedSecret
        break Exchange failed
            RS-->>B: Stop without submitting a form
        end
        TE-->>RS: access_token (short-lived)

        RS->>B: Auto-submit HTML form<br/>(iframe, _blank, or _top)
        B->>SWA: POST<br/>access_token +<br/>expired_session_redirect_uri
        Note over B,SWA: Browser receives access_token only,<br/>never sharedSecret.
        SWA-->>B: Establish session and serve UI

        opt Session expires later
            SWA->>B: Navigate to<br/>expired_session_redirect_uri
            B->>RS: Receiver-controlled restart
            Note over RS,SWA: Receiver may repeat exchange<br/>and form POST.
        end
    end
```

- WebApp always requires `must-exchange-token`. The Receiving Server
  signs every [Token Request](../IETF-OCM.md#token-request).
  If the exchange fails, the browser receives no access form.
- The sender can delegate the endpoint to another origin. A redirect
  there ends the exchange. The browser navigation on session expiry
  is separate. See [Resource Access](../IETF-OCM.md#resource-access).
- Presentation targets come from intersecting `protocol.webapp.targets`
  with `webapp-receive.targets` in discovery.
- On session expiry the Sending WebApp navigates to
  `expired_session_redirect_uri` (normative field); the receiver may
  repeat exchange and form POST.
- See also [05-access-webdav-paths.md](05-access-webdav-paths.md) for
  WebDAV access and [07-signing-directions.md](07-signing-directions.md)
  for signing on `{tokenEndPoint}`.
