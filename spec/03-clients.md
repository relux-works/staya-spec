# Multi-community clients and streams

A person may follow a neighborhood in Georgia, a city in Armenia and a professional community at once. A client maintains a selected set of subscriptions and a separate viewing mode. Each account has its own subscriptions, consent and drafts.

Example. A person observes Vake and Arabkir in one feed. Switching to Vake hides Arabkir's projection until the person returns to the combined view. Removing a subscription is a separate operation. Incoming messages retain their original account and room. A post hidden in Vake may be visible through Arabkir only if accessible and permitted there.

## One community or many

**STY-VIEW-001** A full client MUST support concurrent observation of at least two independent communities and an isolated view of any one of them. Entering a single view MUST preserve the prior selected set, per-source cursors, reading position and pending drafts. Returning to the combined view restores the selected set.

**STY-VIEW-002** A subscription MUST bind the active local account, community actor, resource scope, service assignment revision and the operator's cursor. Changing the displayed community MUST NOT change the active identity or create membership, partner rights or a new subscription.

**STY-VIEW-003** Combined views MUST validate each source under its own trust, membership, moderation and freshness rules before combining results. Omit unauthorized material. An unavailable source MUST be identified without making the other sources unavailable. Distinguish no new items from an incomplete page.

**STY-VIEW-004** A client MUST deduplicate eligible public copies by original Nostr event ID and retain the permitted origin and serving scopes. A room-local hide affects only that projection. A viewer-wide block applies across all selected scopes. A restricted item MUST NOT become public through cross-posting, search, notifications, a digest or a share sheet.

For a fixed set of available public items the reference ordering is descending author timestamp with ascending event ID as the tie breaker. Other ranking policies can be explicitly selected. Time fields affect presentation only. A page across several relays contains one cursor per source, buffered items and deduplication state. A late source can insert items without resetting an unrelated cursor. A change of assignment invalidates only the affected source cursor and triggers resumption at an authenticated checkpoint.

**STY-VIEW-005** Publication MUST declare the author, destination scope and audience independently of the reading filter. A combined view MUST NOT default to all communities. Multi-destination publishing requires explicit confirmation of each destination, an independent authorization decision and a per-destination outcome. Retrying one destination MUST NOT create a second accepted post elsewhere.

**STY-VIEW-006** An operation on a community resource MUST display its controlling scope before consent. A change of account or destination MUST invalidate pending consent for another subject or scope. Preserve local text as an account-scoped draft when possible.

## Client surfaces

**STY-VIEW-007** A full client MUST offer a list-based route to communities and meetings without location permission. Users can limit location by audience, precision and expiry. A domestic walk shortcut opens an explicit confirmation before sharing. The collar reader opens public information.

**STY-VIEW-008** At expiry or explicit stop, the source MUST cease sending new location samples. Public displays MUST expire the activity independently of final message delivery. A public archive MUST exclude exact live tracks and selected-recipient contacts.

Clients SHOULD make reading position, mute state and notification preferences independently configurable per community. A low-resource client may reduce background polling if it shows last synchronization per source.
