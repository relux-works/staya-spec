# Staya Protocol

Staya lets local pet communities recognize each other's members, serve the same public pet identity and check who can act for it. A visitor can scan a collar without an account. One client can watch several communities together or switch to a single feed.

**English specification · 0.1.0-draft.2 · proposal.** This repository defines the application protocol and its conformance examples. It is the source for the [technical portal](https://github.com/relux-works/staya-landing). The [reference project](https://github.com/relux-works/staya) and independent clients consume the same published contracts.

## Read in this order

Start with [scope and conventions](spec/00-model.md). Follow the roles you implement in [conformance](CONFORMANCE.md).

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

The pinned [SealLink revision](https://github.com/relux-works/seallink-spec/tree/9abfe735c417efbc908a0e4c7a40f26bf2eabf57) supplies the reference wire and controller rules. [Dependency status](DEPENDENCIES.md) records which integrations require further agreement. The Staya examples model application decisions, including identity and status observations supplied by the caller. They do not certify production deployments.

## Tools

Use Python 3.12 or 3.13 from the repository root.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --require-hashes -r tools/requirements.txt
.venv/bin/python tools/staya.py check
.venv/bin/python tools/staya.py build --out build/preview
```

`check` verifies rule IDs, schema instances, the OpenAPI operation inventory, local links and behavioral controls. `build` writes the static reader, Markdown, registries, graph, rule index, evidence and digests under the destination. With WeasyPrint available, pass `--pdf` to test the print layout locally. Release CI publishes the PDF from a verified signed version tag. Generated output stays outside Git.

[Agent navigation](AGENTS.md) · [Changes](CHANGELOG.md) · [Governance](GOVERNANCE.md) · [License](LICENSE.md)
