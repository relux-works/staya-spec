# Operator API and replay

The discovery surface for a deployment lives at `/staya/v1/` under an operator origin. A protocol site describes published versions independently of any live service. The application HTTP catalog lists minimum methods and paths for a reference deployment. Each supported operation is advertised by name in the operator's capabilities.

## Wire boundaries

**STY-API-001** A service MUST advertise its network, supported version, profile classes, implemented operations and proof source. A consuming client MUST negotiate the intended version and issuer before acting. A bootstrap hint cannot establish authority over an organization.

**STY-API-002** An operator MUST distinguish immutable reads by content address from candidate-envelope lookup by typed payload ID. A typed ID lookup can return more than one candidate. For a path parameter, encode the type as one URL segment. Preserve and verify original signed bytes at the owning protocol boundary.

**STY-API-003** Every mutating request MUST carry an idempotency identifier scoped to the calling subject, action and target. A repeat with identical committed parameters returns the original status. A different body at the same identifier returns a conflict. When the result is uncertain, reconcile with the original operation before retrying the effect.

**STY-API-004** On a protected operation the executor MUST durably reserve authorization and budget, recheck the live prerequisites, persist the resulting receipt and reconcile settlement across restarts. The external witness for journal recovery is outside the service's backup domain. A stale journal cannot authorize new effects.

**STY-API-005** Current state reads MUST identify their horizon and freshness. Lookup failures MUST distinguish an unsupported version, established refusal, unavailable evidence and a pending operation. Missing content at a single mirror MUST NOT produce a permanent revocation.

**STY-API-006** A list cursor MUST refer to the selected account, authorized audience, scope, origin, ordering and snapshot. A change of assignment or policy that invalidates the cursor requires a new authenticated resume point. Preserve unaffected cursors in combined views.

## API surface

See the machine-readable OpenAPI catalog in the version bundle. It specifies the discovery and routing surface. Service-specific authorization evidence and protected payloads follow the selected profile. Deployment code must also validate the selected profile's closed objects. A portable presentation is delivered in the protected request body. A general service has no requirement to store a holder's directly shared plaintext.

Clients interpret 202 as pending and 409 as revision or retry conflict. A failure to verify a required issuer or active status suspends the affected operation. For authorized callers the operation lookup can return an existing receipt after a grant has ended, subject to a separate read decision. Generic website navigation must never stand in for a missing API response.
