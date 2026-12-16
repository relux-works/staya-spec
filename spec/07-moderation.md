# Accountable moderation

A community can classify a public event, apply its own rule and choose how to treat a decision received from another community. Anyone can check the disclosed evidence to the extent the named streams and history are available.

## Decisions and evidence

**STY-MOD-001** A moderator acting for a community MUST have a current actor and key binding, accepted membership and an explicit grant for the action and scope. A parent moderator's role in the parent feed grants no implied power in a child room. A relay serving two organizations MUST resolve the authority over the actual target.

**STY-MOD-002** Public classification uses [NIP-32](https://github.com/nostr-protocol/nips/blob/master/32.md) kind 1985 with an indexed namespace, label and target. An official decision MUST bind the signed label ID, subject event, scope, action, public reason, versioned policy digest, case ID and validity. A follow-up decision MUST name its predecessor. Bind the decision arguments to an authorized invocation after the label is signed.

**STY-MOD-003** A service MUST record its committed effect and recoverable receipt delivery together. Its signed receipt binds the decision, outcome, affected scope and observation. An interface MUST distinguish a moderator's decision from confirmed enforcement. A label alone cannot serve as a receipt.

For example a district can hide a street address from a neighborhood feed and show the rule and appeal link. A partner can choose a warning for the same label. A [NIP-56](https://github.com/nostr-protocol/nips/blob/master/56.md) public report is optional. Confidential complaints have a separate intake. An author's deletion request under [NIP-09](https://github.com/nostr-protocol/nips/blob/master/09.md) and a community's visibility decision have separate issuers.

## Appeals and replay

**STY-MOD-004** A client MUST show a publishable explanation, responsible scope and appeal route. A participant MUST have a way to present existing evidence outside the original relay. The public record MUST exclude private complainant identity and sensitive case material. Use an authorized alternate reviewer for a conflict of interest.

**STY-MOD-005** Reversal MUST create a new signed decision and a corresponding service outcome. Remove only the reversed restriction. Other valid restrictions remain effective in their own scopes. A consumer MUST identify which foreign labels it follows and how those labels affect the local view.

**STY-MOD-006** An audited stream MUST identify its signed interval and predecessor and retain public receipts independently. A missing item can be substantiated against a specific accepted publication, promised coverage and deadline. A relay that never acknowledged receipt may leave no externally provable record. An audit MUST state that coverage boundary.
