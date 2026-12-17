# Dependency boundary

The immutable inputs are recorded in [spec-config.json](spec-config.json). A normative Staya requirement describes the target for its implementation class. Its presence here does not claim an upstream implementation.

| Capability | Source and status |
| --- | --- |
| Wire, roles, epochs, history and scoped compromise breaks | [SealLink draft.29 controller revision](https://github.com/relux-works/seallink-spec/tree/9abfe735c417efbc908a0e4c7a40f26bf2eabf57). Use its explicitly selected wire version and chain binding. |
| Membership, statements and private sections | [Classic proof rules](https://github.com/relux-works/seallink-spec/blob/9abfe735c417efbc908a0e4c7a40f26bf2eabf57/spec/SPEC-03-identity-and-custody.md#L87-L119) inform these requirements. A production v2 binding must identify all supported types, authenticated paths and current-head rules. The pinned v2 manifest exposes auth, members, card and devices. A generic v2 statement root remains a dependency. |
| Credentials and professional evidence | [Classic subject credentials](https://github.com/relux-works/seallink-spec/blob/9abfe735c417efbc908a0e4c7a40f26bf2eabf57/spec/SPEC-05-contracts-and-credentials.md#L98-L110) motivate the application contract. Current v2 artifact acts and credential breaks cannot stand in for a portable subject credential. |
| Social anchoring | [SealLink Social](https://github.com/relux-works/seallink-spec/blob/9abfe735c417efbc908a0e4c7a40f26bf2eabf57/profiles/drafts/PROFILE-social-v1.md) proposes SLSC. The archive encoding in this repository is a Staya draft. |
| Relay transport and groups | [Nostr NIPs](https://github.com/nostr-protocol/nips/tree/adf7c72659a9b4e61231bbf042b9af31e66bd082). Each operator advertises implemented capabilities. |
| Private group delivery | [RFC 9420](https://www.rfc-editor.org/rfc/rfc9420.html) and [RFC 9750](https://www.rfc-editor.org/rfc/rfc9750.html). Client and operator obligations are in the messaging profile. |

A client that lacks a required proof path reports unsupported or unavailable as applicable. Implementers can exercise the application model with explicitly synthetic observations. Never promote a test source to live authority. The Staya API identifies the issuer, network, observation and trust mode before a client acts.

## Draft.2 stream integration

The live profile needs a selected SealLink statement and two operator transport bindings under current `sets.certs`. These are 4A integration requirements beyond the pinned controller baseline. Use the exact landed revision and qualification evidence in a future dependency update. The current examples verify Nostr signatures and exercise application policy using synthetic appointments. They grant no operator authority. Directory entries contain public metadata only. Keep the community list, chosen persona and cursor state local to the reader.
