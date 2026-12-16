# Governance and distribution

Relux Works maintains this public specification. Submit protocol changes by pull request. A proposal describes its affected roles, migration behavior, costs for small operators, privacy boundaries, normative rule changes and acceptance evidence. A community's authority over its own participants is independent of editorial control of this repository.

Review the complete candidate commit, its published checks and any changes to dependencies or preserved examples. Maintain signed commits and land reviewed history by fast-forward. Record a comment review when the platform prevents self-approval. Require actual external approval wherever branch rules require it.

## Versions

A draft is an implementation target under review. A release candidate requires an independent reader and producer that agree on the nominated corpus and demonstrate two-operator recovery. A stable publication additionally needs recorded cross-implementation evidence for each advertised class, version migration, issuer governance and a published operational scope. The signed tag identifies the exact release source.

An incompatible interpretation of a signed object requires a new discriminator or explicitly negotiated profile. Document the previous and successor behavior before publication. Never silently renumber requirements. Breaking changes after a stable release require a new major version.

## Publication

Use a signed annotated tag matching `v` plus the version in [spec-config.json](spec-config.json). The release workflow checks tag identity, accepted signers, ancestry and version agreement. It packages the verified revision and publishes release assets. The manifest hashes content files and the portable bundle. A separate checksum file covers those entries and the manifest. A generated digest alone does not identify the source signer. Verify the signed tag against a separately trusted signer list and the build provenance before relying on an automated download.

The public portal can distribute an explicitly labeled commit preview before a tagged release exists. Draft and stable channels remain separate. This edition publishes English protocol sources and synthetic conformance material only.
