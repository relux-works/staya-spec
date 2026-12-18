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

## Community runner

[governance.json](governance.json) exercises the `staya-community/1` application profile. All identities and observations are synthetic. Check [the catalog](../registry/governance.json) and [closed grammar](../schemas/governance.schema.json) first. `records` contains one example per type with its canonical digest. It illustrates linked records, alternate outcomes and separate contexts, not one simultaneously active history. References to external receipts, registrations and authorities are deliberately synthetic.

### Portable algorithm

1. Parse using the exact JSON and integer rules of STY-MODEL-004. The case files use ASCII keys. Sort object keys by their canonical order, emit no optional spaces or escaped slashes and hash exact UTF-8 JCS. Array order is significant. Require exactly the catalog's record types. Reject each missing required member and every injected unknown member. For each `structural` case replace the indicated top-level fields and require schema refusal.
2. For a case in `cases` deep-copy `inputs[base]`, then replace only top-level members listed in `set`. No array or recursive merge is implied. Each `authority` change is a pair of a field/index path and its replacement in a copy of the catalog's charter and authority examples. Numeric path steps are zero-based array indices. Earlier changes in a case remain in force. A case cannot modify another case.
3. Dispatch `operation` using the table below. Compare every `expected` field for exact type and value, including missing facts and ordered `writes`. The code is a Staya model outcome. The write labels are durable application effects in the decision model. Empty writes mean no new effect. They are not additional SealLink refusal codes, journal kinds or a measurement of witness traffic. Verify inputs are unchanged. Cases are independent, including when `existing` models a previously committed request.
4. Run both control types for each operation. `positive` includes normal intermediate or repeat outcomes. `negative` checks a specified refusal, hold or assurance limit. Every case names the stable rules whose relevant conditions it exercises. A rule reference indicates partial coverage, not evidence that all obligations of that rule have been proven.

| Operations | Verified here | Already supplied as observations |
|---|---|---|
| `negotiate`, `founding`, `authority`, `adoption`, `ratification`, `intersection` | Capability, consent, branch threshold and overlap, prior approvals, parties, signed-body selection and time gates | Underlying signature, common-control and policy evidence |
| `rotation`, `replacement` | Old and new seat sets, required authorization, preserved eligibility, grant changes and bounded carry | Actual transaction validation, cryptographic approvals and prior ledger status |
| `membership`, `listing`, `refresh` | Bilateral acceptance, role intersection, precise leaf and set-head hashes, full reconstruction, disclosure and stale-path decisions | Envelopes, confirmations and consent authorization |
| `freeze`, `person`, `concentration`, `recall` | Checkpoint choice, registrars, seat reuse, cohort review, interested parties and term | Real human uniqueness, adjudication, custody independence and chain data |
| `score`, `electorate` | Credited periods, tenure, bounded score, unique roll keys, page hashes and sums | Completed activity and authorized independent audit |
| `ballot`, `tally`, `schedule` | Fixed first and second poll windows, cooldown, signed BIP-340 ballot, exact poll, one-use binding, repeated or conflicting votes, turnout, two counts, federation and reconfirmation | Verified roll admission, closing ledger and protected ballot access |
| `report`, `moderation` | Nostr event IDs and signatures, report target, label separation, action, mandate, independent appeal and reversal | Real service approvals and receipt durability |
| `publication`, `delivery`, `interval`, `carry` | Due promise, contiguous signed interval projection, omission classification, audience and retry limits | Actual operator attestations, received content and reach |
| `restore`, `cutover` | Distinct approved release domains, witness and delta chain, conflicts and idempotence | Real key release, authenticated decryption, chain recheck and writer isolation |
| `package`, `segments`, `fork` | Original signed note, byte and path hashes, linked parts, coverage, source, duplicates, voluntary entry and forbidden transfer | Distribution grants and verified historical claims |

Member tree reconstruction uses the first eight bytes of the tagged slot hash as a big-endian integer, masked to 34 bits, with a big-endian uint32 collision counter starting at zero. Sort the tagged real digests before slot assignment. The fixture root and complete set-head pin were produced independently with the pinned SealLink reference. The Staya runner reconstructs them from the raw entries. Other external proof inputs are explicitly outside this step.

For `tally` each row is `[seat_count, weight_per_seat, choice]`. The optional constituent rows use unit weight. The input is a run-length representation of previously authenticated distinct seats. Reconcile both full denominators before quorum. Never derive a smaller denominator from cast votes. For `restore` a delta's following commitment is the SHA-256 of the JCS row including its preceding commitment. This is a normalized exercise log. A real SealLink journal uses its own tagged commitment functions.

For `segments` supply the ordered package bodies in `parts`, the corresponding fork bodies in `selections`, the two trusted contexts and the two authenticated terminal IDs. Validate each body before checking sequence, header, predecessor, path and exact partition, then compare the computed terminal IDs to the expected values. This operation checks the manifests. The `package` operation separately checks the bytes of an original post. Deployment testing also requires verified source checkpoints, a successor signature, permission for every transferred file and an independent recovery report.

### Change controls

An earlier-epoch receipt cannot approve a new action. Swapping the elected spend script must fail. Removing a public leaf while changing the stated count must still fail. Mutating a ballot choice must fail signature verification. A branch with no source approval may publish independently permitted history. The paired negative cases must refuse provenance loss, unauthorized replication and inherited rights. Run the field scenarios separately before making any deployment claim.

### Offline community drill

Run `python3 tools/community_drill.py` from the pinned source revision with the dependencies in the root README. The drill uses the example community and its `general` room. It checks 40 electorate pages, 10,000 distinct BIP-340 signatures per poll, a repeated ballot, a signed conflicting choice, a missing receipt, a duplicate substituted for another vote and separate one-use scopes. Compute each receipt digest over the JCS map from one-use ID to ballot ID. The first protected result needs reconfirmation. The second can ratify the motion. Neither moves the name.

For archive recovery combine two synthetic sources with 1,000 shared originals. Check the signatures and bytes of 10,000 notes and the STY-ARC-006 digest. The example successor explicitly excludes the last file in each of 20 parts. Verify 9,980 selected and 20 excluded, refuse a missing part, an incorrect predecessor and inherited delegation. The resulting membership count is zero. The code pins the four deterministic digests. Its test scalars are public and unsuitable for real keys. Human eligibility, evidence of administrative independence, publication consent and issuer appointments are modeled inputs. Live checks remain in the field exercises.
