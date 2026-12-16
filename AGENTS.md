# Working with Staya

Use [spec-config.json](spec-config.json) to find the ordered English source and the pinned SealLink dependency. Study [CONFORMANCE.md](CONFORMANCE.md) before interpreting a rule. A feature's implementation status is independent of its presence in a proposal.

## Consumer workflow

1. Select an explicit tag and manifest digest, or an explicit commit preview. A null stable channel means there is no stable release.
2. Read the manifest and verify the entries used by the task. Build from the selected revision when working offline.
3. Find stable rule IDs in `rules.ndjson`, then use `spec-graph.json` for document dependencies. Read the relevant definitions, schemas and examples alongside each requirement.
4. Use [the runner contract](vectors/README.md) to distinguish executable checks from field exercises. Never infer implementation approval from schema validation.

## Changes

Keep one source per normative assertion. Use a new ID for a changed obligation, retain a migration note and keep retired IDs reserved. Specify who checks the rule, when, the exact effect and the response if evidence is insufficient. Exercise one valid case and the nearest invalid case. Route common protocol changes to SealLink. Register Staya application concepts here.

Run `python3 tools/staya.py check` and build the reader using [the setup](README.md). Review generated output locally. Keep generated readers, PDFs, archives, operator credentials, real household data, private manuscripts and translations out of this repository. Use synthetic fixtures only. Follow the signed branch, review and landing process in [GOVERNANCE.md](GOVERNANCE.md).
