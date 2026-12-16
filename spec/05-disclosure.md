# Private disclosure and delegated access

A family can send the walker a snapshot of allergies and emergency contacts. A specialist can share current receiving instructions with a client. Both examples use holder-selected disclosure. A separate service may also be authorized to answer future requests while a booking is active. Implementers distinguish these paths at the point of consent.

## Direct presentation

**STY-SHARE-001** When a holder selects the recipient and transmits a selected snapshot directly, a conforming recipient MUST support verification without requiring a grant. A direct presentation MUST identify its subject, section, version and purpose. The sending client MUST show the selected fields and delivery audience before release. The holder may choose to transmit at booking time or later.

The Merkle tree commits to a section or statement. The readable body is delivered separately. In the classic private profile-section model the commitment is a tagged hash over a fresh secret 32-byte salt and canonical body bytes. The wallet presents the body, salt, signed statement, entry and inclusion path to the confirmed set head and the actor's manifest. A role key called `link.grant` in a classic signature policy does not imply that the user issued a grant object.

**STY-SHARE-002** When claiming a verified section, the reader MUST check canonical body and salt against the signed commitment, the issuer's applicable signing authority, the path to the authenticated head and the intended subject. A current claim also requires the active revision and fresh status. Private bodies and salts MUST travel only to the intended audience over a confidential channel. Public locators for a private body are forbidden.

**STY-SHARE-003** Selective transmission MUST match the granularity of the commitment. A proof over an entire medical file does not verify an edited excerpt. Use independently committed sections or a new holder-signed extract for a smaller disclosure. The recipient MUST distinguish a holder assertion from an independent professional credential.

**STY-SHARE-004** A client MUST explain that a received snapshot can be retained. Closing a slot or withdrawing a section affects future retrieval and the current-status claim. A UI MUST NOT promise erasure of a recipient's previously disclosed copy.

## Delegated retrieval

**STY-SHARE-005** If an executor independently answers a new protected request on behalf of the holder, it MUST verify a live, bounded authority for the action. For the SealLink delegated path this is a grant bound to the issuer, current recipient, resource, action, field set, validity interval and any booking or membership condition. A stored proof of a previous disclosure MUST NOT authorize another read.

**STY-SHARE-006** An executor MUST recheck the relevant state before each protected effect. A cancelled slot, expired interval, superseded subject or withdrawn authority stops new use. An authenticated stop or reconciliation path remains available. For a fully client-encrypted body, the service can deliver only the material and decryption capability deliberately provisioned for this scope. A grant cannot reconstruct a missing key.

## Bookings, reputation and payment

**STY-CARE-001** A booking service MUST compare the expected revision and confirm at most one provider per slot. A changed interval requires fresh consent for dependent access. Each calendar projection uses the same booking identifier. A provider's response alone is insufficient to release a private care sheet.

**STY-CARE-002** A verified walk count MUST refer to a distinct completed slot, a specific report and a confirmation by an eligible holder. Personal step counts are separate. A disputed result MUST carry its dispute state. Public projections exclude raw GPS, sensor readings and private photos.

**STY-PAY-001** A payment presentation MUST identify the intended recipient of funds, method, currency, applicable revision and audience. The reader MUST check the current instructions again before a user acts on them and obtain new confirmation on change. Missing current evidence cannot be presented as confirmed payee details.

**STY-PAY-002** A signed receiving instruction establishes who supplied it. A client MUST distinguish that claim from bank verification of the beneficiary, the user's own assertion of payment and provider-confirmed settlement. Payment is arranged directly between participants. The recipient of the instruction acquires no authority to move funds.
