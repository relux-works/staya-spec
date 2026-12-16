# Nostr, archives and public recovery

## Relay discovery and posting

**STY-NET-001** An operator MUST publish its actor, appointed scopes, current service bindings and policies. Match the relay's [NIP-11](https://github.com/nostr-protocol/nips/blob/master/11.md) service key to verified authority. Administrative contact and service identity have different purposes. An optional Nostr discovery hint is insufficient for a SealLink authorization.

**STY-NET-002** A relay offering public rescue reads and restricted direct posts MUST disclose that policy. The direct posting path authenticates the connection key via [NIP-42](https://github.com/nostr-protocol/nips/blob/master/42.md), validates the original event signature, current actor binding, applicable quota and destination scope. Connection authentication events MUST stay out of public history. A refusal returns an explicit reason.

**STY-NET-003** A mirror MUST preserve the original event ID and author. Verify the importing peer's transport role separately from the author's eligibility at the applicable horizon. Retries for the same publication at one operator MUST NOT debit the original posting allowance again. Ordinary public posts, delegated actions, authorized archive imports and private delivery are distinct operations.

Use ordinary [NIP-01](https://github.com/nostr-protocol/nips/blob/master/01.md) events for public text. A scope tag contains `["staya-scope","1",scope_id]`. A pet tag takes `["staya-pet","1",actor_id,"about"]` or `["staya-pet","1",actor_id,"for"]`. The last element describes whether a post concerns the pet or is published on its behalf.

**STY-NET-004** Clients MUST verify explicit publication authority over the event ID and pet scope before attributing a post to the pet profile. A reader MAY render ordinary authored text separately. A human claim about a pet never supplies editing rights.

**STY-NET-005** A room migration MUST bind the room ID to a new authenticated assignment revision, cutover cursor and operator. Stop new actions against the old assignment at cutover. Reconcile duplicate deliveries by original ID. Conflicting active assignments suspend dependent writes until resolved. [NIP-29](https://github.com/nostr-protocol/nips/blob/master/29.md) relay-scoped groups retain their native identifiers.

## Public archive version 1

A publisher defines the public scope and retention period. The following profile uses the exploratory SealLink Social prefix. The archive data file holds ordinary events. A signed announcement binds its descriptor. A receipt outside the file supplies the later transaction and block position.

**STY-ARC-001** An archivist MUST validate NIP-01 IDs and signatures, accept only explicitly public archival data and sort the distinct 32-byte event IDs in ascending byte order. For multiple valid signatures for one ID, choose the lexicographically smallest among the supplied variants. Each canonical seven-field event is encoded as UTF-8 JCS with one LF after every event, including the last. Both counts and digests use the uncompressed bytes. Limit a data batch to 4,096 events and 8 MiB. Do not publish an empty batch.

**STY-ARC-002** The data tree MUST use the [RFC 9162 tree construction](https://www.rfc-editor.org/rfc/rfc9162.html#section-2.1) with SHA-256, raw ID bytes as inputs, leaf prefix 0x00 and internal prefix 0x01. For more than one leaf split at the largest power of two strictly below the count. All digests in the descriptor are lowercase hex.

**STY-ARC-003** A descriptor MUST match the archive schema. Sequence 1 omits its predecessor. Each later descriptor links the previous announcement ID in the same publisher, scope and network stream. Hash the JCS descriptor bytes and publish a signed kind 1 event with exactly one `["staya-archive","1",descriptor_sha256]` tag. The event is outside the data file. The descriptor checksum commits the exact signed data bytes, while NIP-01 IDs alone omit signatures.

**STY-ARC-004** Compute the final tree over the sorted distinct data IDs plus the announcement ID. The proposed payload MUST contain the six bytes `53 4c 53 43 01 01` and the 32-byte final root in a standalone Namecoin transaction. This 38-byte payload is distinct from its transaction script. A verifier MUST separately authenticate the publisher assignment, announcement signature, parent, content hashes, counts, roots and confirmed inclusion.

## Restoration

**STY-ARC-005** A serving archivist MUST make a root lookup available with the signed announcement, exact descriptor, typed content locators and receipt. Publish a signed directory of stream heads, propagate it through independent sources and retain historic descriptors. A file SHA-256, Nostr event ID, torrent infohash and Merkle root have distinct meanings. A short locator cannot recreate lost bytes.

**STY-ARC-006** Restorers MUST report missing or conflicting segments by scope and sequence. Compare operators at the same genesis, height, block hash, profile, scope and signed stream heads. Compute the set digest over the sorted unique concatenated binary data IDs. Keep the unanchored live tail and local ranking separate. A public replay excludes private contacts, medical data, exact sightings and private payment instructions.

**STY-ARC-007** An operator promising independent replication MUST identify retention terms and verify retrievability at two separately administered stores before showing that status. A relay write acknowledgement alone is insufficient. On a reorganization, affected confirmations require revalidation against the selected active chain.
