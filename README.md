# Staya Protocol

Staya lets local pet communities recognize each other's members, serve the same public pet identity and check who can act for it. A visitor can scan a collar without an account. One client can watch several communities together or switch to a single feed.

**English specification · 0.1.0-draft.3 · proposal.** This repository defines the application protocol and its conformance examples. It is the source for the [technical portal](https://github.com/relux-works/staya-landing). The [reference project](https://github.com/relux-works/staya) and independent clients consume the same published contracts.

## Read in this order

Start with [scope and conventions](spec/00-model.md). Follow the roles you implement in [conformance](CONFORMANCE.md).

**New in draft.3** · A community can define its charter, elect a replacement council, qualify voters, demand accountable publication and leave a disputed service with portable history. This is a specification preview. Existing lab features do not constitute a qualified governance deployment.

Consider a five-seat council with three required signatures. Four seats stay and one changes. The prior signers spend the name to the elected script. Their control policy authorizes the successor, who must accept. A stable actor, epoch, roster and independent grant policy can keep valid relationships and grants usable. A ballot on its own cannot transfer the name.

| Question | Contract |
| --- | --- |
| Who controls this identity? | [Registration, custody and recovery](spec/01-identity.md) |
| Who can manage or sponsor a community? | [Organizations, admission and federation](spec/02-communities.md) |
| What does the user see and where does a post go? | [Multi-community clients and streams](spec/03-clients.md) |
| Who should receive a found-pet report? | [Pets, shared control and public tags](spec/04-pets.md) |
| How does a family share a care sheet or payee details? | [Private disclosure and care](spec/05-disclosure.md) |
| How does a post survive a relay change? | [Nostr, retention and independent recovery](spec/06-network.md) |
| How does a community explain a decision? | [Accountable moderation](spec/07-moderation.md) |
| How are professional claims checked? | [Practitioner status](spec/08-credentials.md) |
| How do private conversations work? | [Messaging and translation](spec/09-messaging.md) |
| How can another implementation participate? | [Operator API](spec/10-api.md) and [OpenAPI](api/openapi.json) |
| How do two operators serve one reader? | [Public streams](spec/11-streams.md) and [signed fixtures](vectors/streams.json) |
| Who can change the charter or replace a signer? | [Charters and authority](spec/12-charters-and-authority.md) |
| Can a roster be public or recovered without a founder? | [Consent, enumeration and recovery](spec/13-membership-and-recovery.md) |
| How do we slow fabricated accounts without giving incumbents unlimited power? | [Elections](spec/14-elections.md) |
| What if every popular relay rejects a post? | [Publication and recourse](spec/15-publication-and-recourse.md) |
| Can a community split while keeping its public history? | [Exit and forks](spec/16-exit-and-forks.md) |

Implementers can start with the [record grammar](schemas/governance.schema.json), [role catalog](registry/governance.json), [portable decisions](vectors/governance.json), [replay contract](vectors/README.md) and [field exercises](vectors/FIELD.md). The [open choices](UNRESOLVED_QUESTIONS.md) distinguish reference parameters from deployment policy.

The pinned [SealLink revision](https://github.com/relux-works/seallink-spec/tree/7af01e2070c80dcd2feb7f4f96972f3d6ebf960d) supplies the reference wire and controller rules. [Dependency status](DEPENDENCIES.md) records which integrations require further agreement. The Staya examples model application decisions, including identity and status observations supplied by the caller. They do not certify production deployments.

## Tools

Use Python 3.12 or 3.13 from the repository root.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --require-hashes -r tools/requirements.txt
.venv/bin/python tools/staya.py check
.venv/bin/python tools/community_drill.py
.venv/bin/python tools/staya.py build --out build/preview
```

`check` verifies rule IDs, schema instances, the OpenAPI operation inventory, local links and behavioral controls. `build` writes the static reader, Markdown, registries, graph, rule index, evidence and digests under the destination. With WeasyPrint available, pass `--pdf` to test the print layout locally. Release CI publishes the PDF from a verified signed version tag. Generated output stays outside Git.

The checker includes `tools/governance.py` with the pinned Python dependencies. It verifies canonical body IDs, signed example events and ballots, the public member tree and normalized transition decisions. The separate community drill validates two rounds of 10,000 signed synthetic ballots and reconstructs a collection of 10,000 public notes in memory. It prints the roll, receipt and event digests. Both tools work offline and require no wallet. See [qualification limits](CONFORMANCE.md) before reusing the results.

[Agent navigation](AGENTS.md) · [Changes](CHANGELOG.md) · [Governance](GOVERNANCE.md) · [License](LICENSE.md)
