# Interoperability examples

Run `python3 tools/staya.py check` after installing the pinned requirements. All records use synthetic data. The runner checks the following claims.

| File | Claim |
| --- | --- |
| `records.json` | One accepted record and a nearby schema refusal per application schema. References are illustrative and do not assert actual ownership. |
| `views.json` | Combined and isolated visibility, retention of selected subscriptions, independent source failure and explicit publishing targets. |
| `disclosures.json` | Direct holder-selected care and receiving details work without grants. A delegated read depends on a separate authority, scope and interval. |
| `organization.json` | Accepted parent paths, incomplete hierarchies, cycles, partnership boundaries and mutual membership. |
| `collars.json` | Exact public locator bytes for versions 1 and 2 and derived malformed controls. The actor and outpoint are synthetic. |
| `archive.json` | NIP-01 IDs and BIP-340 signatures on three example notes and two announcements. Check canonical bytes, descriptor and predecessor, both Merkle roots and SLSC payload bytes. |
| `streams.json` | Two public snapshots, a refresh and an empty response. Signed events exercise the scope and audience boundary. |

The projection runner receives prevalidated source observations. A scope listed as unavailable has no current items. Exclude a view-specific hidden copy before deduplication. A viewer block applies to all copies. The compact test stream uses lexicographic order for simultaneous events. The subscription list is durable input. Projection neither edits it nor grants posting permission. A partial publication returns one outcome per destination.

The disclosure examples summarize trusted input as booleans for readability. They exercise the application's decision after proof validation. They do not implement a live SealLink verifier. The dormant grant example and field tests establish distinct duties. For a direct snapshot, permission to receive an encrypted message comes from the sending holder. For automated access, the service separately verifies the request and authority.

The archive checker consumes the bounded examples in this directory. It uses canonical JSON restricted to their safe integer and ASCII-key subset and the complete NIP-01 seven-field event shape. It checks framing, not a mined anchor, independent retention or knowledge of the publisher's chain assignment.

## Stream runner

Read `directories` by the synthetic aliases `ge` and `am`. The fixture clock is fixed. Resolve each ordered page name under `pages` and partition by serving scope. Check IDs and signatures, verify scope tags, then omit locally hidden copies and blocked event IDs. The `expected` arrays are ordered original IDs. `copies` gives visible source aliases for selected duplicates. `missing` records unavailable sources. `excluded` is a signed synthetic restricted event used only for the rejection check. `retry` binds an original ID to each destination and records the initial and reconciled results.

Keep the first page unchanged after a bad continuation. Test an invalid signature after an eligible item without committing a partial page. Check expiry, policy and assignment changes, an unappointed mirror and audience mismatch independently. The checker validates fixture structure, local page decisions and signature bytes. Live operator appointment, server cursor storage, publication and reboot recovery require separate integration evidence.
