# Model and conventions

Staya connects independently operated local communities. An operator can host a room, sponsor a profile or preserve an archive for another community. An account holder may use one client to observe several communities at once. A pet keeps its identity when its managers or serving operators change.

## Normative language

The capitalized requirement terms defined by [BCP 14](https://www.rfc-editor.org/info/bcp14/) have their [RFC 2119](https://www.rfc-editor.org/rfc/rfc2119.html) meanings subject to the uppercase convention in [RFC 8174](https://www.rfc-editor.org/rfc/rfc8174.html#section-2). This edition normally uses MUST, MUST NOT, SHOULD, SHOULD NOT and MAY. Clauses apply to the named actor within the selected class. Definitions, formulas, schemas and transition tables in these chapters and the conformance contract are normative in their declared scope. Examples, diagrams, site copy and status reports are informative.

## Identity and observation

An actor is a cryptographic subject. A principal is the person or organization controlling an operation. A community is an actor with a published policy and resource namespace. A room has a scope within that namespace. A pet is a managed profile. A relay distributes events. An archivist retains bytes. A verifier establishes facts at a chain horizon. An executor makes a protected change. One deployment can perform several of these functions with separate authority.

A chain reference identifies the network, genesis, registered name and original transaction output. An authority reference adds the actor ID and controller epoch. A scope identifies a community actor and a local resource. An ID in a particular system retains that system's original hash and serialization rules.

**STY-MODEL-001** A verifier MUST bind decisions to the expected network and genesis, exact subject, applicable scope, observation height and block hash. A client MUST identify the source of chain freshness. A user can replace an operator without changing the underlying subject.

**STY-MODEL-002** A consumer MUST distinguish a verified fact, an established refusal and unavailable evidence. Missing mandatory evidence suspends new reliance. It MUST NOT erase an earlier proven closure. A reader MAY show dated public history when current reliance is unavailable.

**STY-MODEL-003** A producer MUST identify its profile and the version of each critical object. An unsupported critical version MUST stop the dependent action. A generic client MAY render independently readable public text without the associated badge or authority claim.

## Canonical bytes

**STY-MODEL-004** Application JSON used for signatures or hashes MUST be UTF-8 restricted [JCS](https://www.rfc-editor.org/rfc/rfc8785.html) with unique keys, integers in the interoperable safe range and no floating point values. Optional fields are omitted when absent. Unless an owning profile specifies otherwise, SHA-256 digests use 64 lowercase hexadecimal characters. Nostr event IDs, SealLink payload IDs and signed content addresses follow their respective protocols.

An application proof can include a reference to one or more immutable typed records. Presentation by a party, receipt from a relay and inclusion in a mirror are delivery methods. Each relying party checks the issuer, content, current status, validity interval and audience required by the operation.

**STY-MODEL-005** Applications MUST distinguish public, community-restricted, selected-recipient and holder-only data. Publishing a field to an archive requires an explicit public audience for that field. A signed relationship or an index entry alone MUST NOT widen the audience.

## Reading the draft

The schema package defines interchange for selected application records. A valid shape alone grants no authority. Conformance declarations state which evidence is supplied, which checks are performed locally and which capabilities remain unavailable. The HTTP and relay profiles can be implemented independently.
