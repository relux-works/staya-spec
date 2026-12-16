# Organizations, membership and federation

## The organizational graph

A community has a stable actor ID, an operator roster and independently versioned policies. The roster identifies which scopes and services the community appoints. Multiple communities may serve the same geographical region. The navigation tree and service partnerships are separate graphs.

**STY-ORG-001** A primary parent edge MUST bind distinct child and parent actors, their current epochs, one child sequence and the same terms on both sides. Both parties MUST accept those terms. The child's current head selects at most one primary parent. A valid exit by either end terminates reliance on that edge.

**STY-ORG-002** A reader MUST reject self-parenting, cycles, ambiguous equal revisions and paths longer than eight edges in this profile. An incomplete path MUST be marked incomplete. A broken ancestor relationship does not invalidate an independently verified local group.

**STY-ORG-003** Resource owners MUST authorize each service scope explicitly. A parent relationship MAY drive discovery. It MUST NOT by itself confer a moderator role, control of a child, access to a closed room or membership in an ancestor. Policies recognizing a branch specify its root and maximum depth.

Example. A regional organization accepts a city, and the city accepts a district. A service can sponsor users two levels below a specified root. If the district leaves the city, that route to sponsorship ends. A separate partner agreement naming the district directly can remain active.

## Admission lifecycle

| State | Evidence | Eligible use |
| --- | --- | --- |
| Guest | Public access | Public reads, sighting intake and open invitations |
| Registered | Bound author key and active actor | Local guest publication allowance where offered |
| Declared | Member's current signed statement | Participation under the published guest policy |
| Pending | Accepted request awaiting confirmation | Application status and existing guest rights |
| Confirmed | Both current statements and issuer proof | Sponsored services within the receiving policy |
| Ended | Withdrawal or confirmed removal | Historical review and fresh application |

**STY-ORG-004** A member proof MUST show the same subject, organization and applicable epochs in the member acceptance and authenticated roster. Only roles mutually confirmed by the two sides count. A verifier MUST distinguish declared and pending states from confirmed membership. Public display requires separate consent.

**STY-ORG-005** An automatic enrollment service MUST check affirmative acceptance and the published evidence rule, for example a single-use invitation or an organizer-confirmed event. It MUST restrict automation to the approved role and avoid duplicate admissions on retry. Joining an open activity MUST be possible before the membership awarded for that activity.

**STY-ORG-006** A roster publisher MAY combine changes in one confirmed head. It MUST preserve per-entry status, return fresh inclusion evidence after unrelated changes and keep unchanged entry IDs stable. The classic seal-backed model requires an individual revocation output per entry. The archive commitment cannot discharge that obligation.

**STY-ORG-007** A delegated directory MUST present an active appointment covering the issuer, role, limits and expiry. A verifier MUST name the actual directory issuer. A grant requiring direct membership in another organization MUST reject a different directory unless its signed conditions authorize that exact relationship.

**STY-ORG-008** A membership-dependent grant MUST bind the current recipient, organization epoch, exact entry and reciprocal statement IDs and required roles. Check it on opening, extension and every protected use. Rejoining under a new entry MUST NOT revive an old grant. Preserve authenticated close and reconciliation.

## Policy combinations

An operator can mirror a partner's public data, fund guest posts, host a room or consume moderation labels in any combination. A grant to act on a room is issued by the party with authority over that resource.

**STY-ORG-009** Recognition MUST be directional, bounded to a declared scope and evaluated per operation. A partner's partner receives no implicit rights. Membership in more than one accepted community MUST NOT multiply a shared operator allowance for the same actor. Limits from independent operators have independent accounting.

**STY-ORG-010** A client MUST distinguish a local nickname, a reciprocal same-controller assertion and a membership. It MUST NOT migrate credentials, grants or visibility solely because two accounts assert common control. The user chooses the audience of each link.
