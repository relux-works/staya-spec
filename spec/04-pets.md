# Pets, shared management and rescue

## Stable subjects

A pet may start as a local profile. An interoperable collar identifies a registered profile with its own stable actor. Display names, species, avatar, community and current human managers can change independently. Species-specific extensions may describe dogs, cats, turtles and other animals.

**STY-PET-001** The holder MUST complete a verified binding to a portable actor before issuing a portable collar. A display label or an application-local ID alone is insufficient. The digital control proof makes a claim about the profile. Evidence about the physical animal, such as a clinic's witnessed check, is a separate claim.

**STY-PET-002** A profile MAY have multiple human managers. A client MUST verify each current accepted managed-by relationship independently. A public manager listing requires publication consent. Permission to edit, read medical information, transfer control and exercise recovery MUST be evaluated separately.

**STY-PET-003** Ending a helper's grant MUST stop new dependent access without advancing the pet's control epoch. For joint control the wallet MUST enforce the agreed threshold. When a full handover replaces recovery, verify the previous controller's authorization, previous recovery consent and the distinct successor's acceptance of the same record. Advance the pet epoch exactly once on confirmation. Preserve the pet ID. Reevaluate private routes and reissue the necessary rights.

A pending transfer leaves the last verified control effective. The local operator may moderate the page within its scope. A dispute between humans cannot supply a missing signature.

## Collar encoding

The first NFC NDEF URI and a printed QR encode HTTPS URLs. Replace the viewer origin without altering the path identity. The two viewer origins should be independently operated. A phone can use the browser without a Staya account.

**STY-TAG-001** The version 1 path MUST be `/p/1/nmc-main/{token}`. Encode 68 bytes as canonical unpadded base64url. Concatenate the registration TXID as 32 bytes decoded from the displayed RPC hex, a four-byte unsigned big-endian output index and the 32-byte actor ID in that order. The network code denotes the Namecoin mainnet genesis in the pinned ledger binding.

**STY-TAG-002** A version 2 instance path MUST be `/p/2/nmc-main/{token}/{tag_id}`. The additional ID is canonical unpadded base64url of 16 random bytes. The viewer MUST verify current instance status before presenting an instance as active. Retiring one instance leaves unrelated active instances unchanged. A version 1 path has no instance assurance.

**STY-TAG-003** A reader MUST reject unsupported versions, network aliases, extra segments, malformed encodings and ambiguous routing parameters. A copied tag remains a public reference. Possession cannot authorize management, account recovery or privileged access.

**STY-TAG-004** A viewer MUST compare the pinned pet ID and registration with the verified actor lineage. If a name is re-registered to another actor, the viewer MUST NOT route a report to the replacement actor. If the current contact proof is unavailable, show a dated state and withhold new private delivery until confirmed.

**STY-TAG-005** Reading a tag MUST NOT publish a sighting or send the finder's coordinates. A finder MAY initiate a private, rate-limited contact without registering. Show the intended recipients and request affirmative consent before attaching a location or image. A signed current return state supersedes earlier lost notices.

A public rescue card contains explicitly published instructions and safe contact routes. Exact chip numbers, private records, bank details, home addresses and private track data are excluded from this projection.
