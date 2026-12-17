# Public streams across operators

A single phone follows the room `walks` in Vake and another room called `walks` in Arabkir. A Georgian event can also be served in Armenia. The event retains its original author and destination. The Armenian operator decides independently whether to serve that copy. A person switching tabs changes neither membership nor the next page of either feed.

## Negotiation and trust

This chapter defines the opt-in `staya-public-stream/1` profile of the operator API in chapter 10. It uses the client rules in chapter 03 and Nostr delivery rules in chapter 06. This edition handles public kind 1 notes. Private conversations use the messaging profile in chapter 09.

**STY-STREAM-001** A consumer MUST select the expected network, genesis and operator origin before accepting a directory. Read `GET /staya/v1/capabilities` and require the negotiated version and operations `bootstrap` and `streams_scope`. A draft.1 implementation that lacks these response contracts MUST report this profile as unsupported. It MAY continue to offer independent draft.1 functionality.

**STY-STREAM-002** For a community actor ID and a case-sensitive ASCII room slug, compute `scope = hex(SHA256(UTF8(JCS({"community": community, "room": room}))))`. The client MUST recompute the scope. The same display label or slug in two communities never joins their permissions, subscriptions or cursor state. The scope survives an operator change. The current assignment binds the controlling epochs.

**STY-STREAM-003** A successful `GET /staya/v1/bootstrap` MUST return one closed directory for this origin as defined by the bootstrap schema. Each assignment carries the community actor and epoch, room and scope, appointed operator actor and epoch, monotonic revision, policy digest, service base, relay URL, permitted public mirror origins and posting policy. Each scope occurs at most once. Reject a duplicate scope, conflicting equal revision, lower accepted revision or a route outside the authenticated appointment. An empty directory publishes zero appointments. Omission alone proves no revocation.

## Signed appointments

The negotiation for this edition uses `version="0.1.0-draft.2"`. The directory lists up to 64 public assignments for the responding origin. The operator exposes a separate directory origin when it needs another partition. The reader can add a community using another independent origin at any time.

The entry's `assignment` is the complete canonical body. Its `proof` names the community's signed statement by payload ID and full signed address. The two binding addresses identify the operator's service and relay records. A proof provider supplies the controller, manifest and inclusion evidence needed to check those references. The directory is replaceable. Each appointment can be independently recovered.

**STY-STREAM-004** Live consumers MUST verify the community's current SealLink `profile-section` under its manifest authority, with explicit public visibility, section kind `org.staya.stream/<scope>`, sequence equal to the assignment revision and `body_sha256 = SHA256(UTF8(JCS(assignment)))`. Require the referenced statement, matching domain, actor and epoch, current selection, validity and unbroken authority. Verify the current operator's `https-tls-spki` binding for the service base and `nostr` signing binding for the relay, including its NIP-11 identity. Cross-check the exact endpoints before access. Never forward local credentials to a discovered origin.

**STY-STREAM-005** For each directory and page the verifier MUST check the observation's chain height and block hash against the selected view. Check `observed_at <= now < valid_until` in Unix seconds and apply the local freshness limit. The operator cannot extend that limit. A reorganization requires revalidation. A `fixture` observation is valid only in an explicitly isolated example. A reader without the required live SealLink proof profile MUST suspend dependent operations. It MAY retain dated public history with a visible source and time.

## Reading a stable page

Example request for the next page, with braces denoting substitution. Send the request to the selected operator over HTTPS.

```http
GET /staya/v1/streams/{scope}?revision=3&policy_sha256={digest}&audience=public&limit=1&cursor={next_cursor}
```

The page carries the same scope, revision, operator and policy digest. The snapshot identifies a fixed list within that serving context. The continuation is opaque even when it happens to look like a digest.

Use the same operator base as the verified assignment. A path component is one lowercase hexadecimal scope. Supply `revision`, `policy_sha256` and `audience=public`. An optional `limit` is 1–100 and defaults to 25. The first request omits `cursor`. For another page pass the previous `next_cursor` unchanged. Query parameters occur at most once. Positive decimal integers have no leading zeroes.

**STY-STREAM-006** The operator MUST authenticate any presented account and evaluate the effective audience and current assignment on every read. Bind the opaque cursor to the authenticated principal or anonymous context, network, genesis, community, scope, serving operator and origin, assignment revision, audience, policy digest, ordering, immutable snapshot and page position. A client MUST also partition saved state by local account. A cursor never grants read permission. Keep private account identifiers out of URLs. Prevent shared caching of personalized responses.

**STY-STREAM-007** The operator MUST freeze the eligible ordered set for a snapshot and order it by descending `created_at` then ascending event ID. Retries with the same cursor and limit yield the same eligible slice while valid. No repeated or skipped item is permitted across that snapshot's page boundaries. A continuation preserves `snapshot` and advances the position. If revalidation would change its contents, invalidate the cursor. A late arrival appears in a fresh snapshot even when its author time is old. Refresh from the first page and merge by ID.

**STY-STREAM-008** A client MUST validate the page shape, observation, network, genesis, scope, policy, assignment revision, serving operator and snapshot before committing any part of the page. Check every signature and item. Reject excess or out-of-order items and non-advancing cursors. The page, accepted IDs and next cursor commit together. Rejection leaves the last accepted page and cursor unchanged. A successful final page omits `next_cursor`. An empty page is final. An operator unable to supply a complete slice MUST report unavailability.

## Visibility before merging

**STY-STREAM-009** An item MUST carry the original NIP-01 kind 1 event, exactly one `["staya-scope","1",origin_scope]` and exactly one `["staya-audience","1","public"]`. Check event ID, BIP-340 signature, applicable author eligibility and original public scope. A different serving scope MUST be explicitly appointed to mirror that origin by its own `mirror_origins` policy and have permission from the origin to redistribute. Verify the origin independently. Only the serving scope applies the cursor. A copy retains the original signature and tags. Exclude protected content from this profile.

**STY-STREAM-010** The reader MUST apply the local account's access and moderation decisions to each serving copy before merging. Coalesce eligible copies by original event ID. Preserve the original scope and all visible serving scopes. Remove a hidden serving copy only from that scope. Apply a viewer block to all copies. A source failure marks its projection incomplete. A successful empty page, a hidden copy and a failed source have distinct meanings. A combined result MUST preserve each other source's cursor, pending drafts and read position.

## Failure and recovery

**STY-STREAM-011** Return one typed error for the first applicable request failure in the order below. Clients MUST treat transport loss like an unavailable source. Never merge HTML fallback pages or a success body for the wrong profile. On a conflict discard only the affected continuation after authenticating a fresh resume point. Preserve the last accepted content separately from new reliance.

| HTTP | Code | Condition and recovery |
|---|---|---|
| 400 | `INVALID_REQUEST` | Malformed or repeated query, unsupported field or invalid limit. Correct the request. |
| 403 | `ACCESS_DENIED` | The requested audience or current account is unauthorized. Suppress the dependent projection. |
| 404 | `SCOPE_UNKNOWN` | Unknown public scope. Resolve the directory again. |
| 503 | `SOURCE_UNAVAILABLE` | Required observation, proof or complete slice is unavailable. Preserve other sources and retry. |
| 409 | `ASSIGNMENT_CHANGED` | Appointment or serving revision changed. Resolve the current operator. |
| 409 | `POLICY_CHANGED` | The current policy differs. Re-evaluate authority and visibility. |
| 409 | `CURSOR_STALE` | Expired, malformed as an opaque reference, or bound to another context. Restart this scope. |

An unavailable bootstrap uses the same 503 body. A service that has no assignment for a given community can return an empty directory. Scope lookup never substitutes one community for another.

## Publishing and cutover

**STY-STREAM-012** Resolve the chosen destination independently of the current view. The writer MUST obtain explicit consent for each scope, recheck its posting policy, sign a separate event for each destination and submit it through the assigned Nostr relay. `read-only` accepts no direct publication. `registered` requires current actor and key proofs. `members` additionally requires confirmed membership or an explicitly recognized partner. A successful read never selects a posting destination. Keep one outcome per destination. Never map one relay's acknowledgment to delivery by another.

**STY-STREAM-013** After an ambiguous result the writer MUST reconcile the same event ID and exact signed bytes at that destination before retransmission. Repeating an accepted write returns the existing outcome without consuming a second allowance. A destination or account change invalidates pending consent. A replacement assignment requires the authenticated cutover in STY-NET-005. Suspend conflicting writes, start a new reading snapshot at the new origin and deduplicate overlap by event ID. Preserve the unaffected operator's continuation.

The portable examples in the version bundle include two Georgian pages of signed notes, a public mirror, an Armenian original and negative controls. Operator authority and chain observations in those examples are synthetic. A successful example run establishes no live assignment.
