# Conformance

## Declaring support

Claim a version, class, deployment origin, network and implemented operations. The model and API obligations common to the claimed role apply alongside its chapters. A reader can support the collar class without running a relay. A multi-community client must implement the complete view and destination semantics in chapter 03. The machine-readable class list and chapter dependencies are in `spec-config.json`.

| Class | Required behavior |
| --- | --- |
| viewer | Parse both versions of the public tag, check the original subject, resolve the rescue card and handle stale proof and explicit contact consent. |
| client | Identity, single and multiple community selection, scoped publication, pets, disclosures, private messaging, qualification display and appeals. |
| operator | Community administration, authority-bound registration and admission, sponsored services, journal, moderation and the advertised API. |
| relay | Signed authorship, restricted writes, public reads, partner imports, status and accountable service actions. |
| archive | Exact public bytes, publisher assignment, authenticated catalog, root lookup and cold recovery. |
| issuer | Subject and evidence binding, validity, review, reissue and withdrawal. |

## Evidence classes

1. **Document checks** verify identifiers, links, the graph, bundle contents and schemas.
2. **Application examples** evaluate normalized observations, multi-source filtering, scoped posting, direct disclosure versus delegated access, membership, tags and archival framing. These examples assume observations already obtained from the relevant proof services.
3. **Field qualification** uses independent implementations, physical clients and real test-network evidence. The [field scenarios](vectors/FIELD.md) define outcomes that remain to be demonstrated. A green build establishes the automated subset only.

Implementations report an outcome and its evidence for each applicable rule. Record an explicit reason for every unsupported capability. A conformance claim lists all omitted profiles. New capability declarations require fresh checks for that scope. A combined view must pass both single-source and cross-source checks.

## Repeatability

Publish the source revision, pinned dependency versions, class and network, observed heights, signed stream heads, test inputs and outcomes. Compare identical inputs. A local visibility policy may intentionally affect presentation. Independent clients must still agree on verified identities, signed evidence, raw public event IDs for the same declared scope, and the presence of gaps.

## Public stream implementation target

Clients and operators claiming `staya-public-stream/1` implement [chapter 11](spec/11-streams.md) alongside their class duties. A regular relay can deliver signed notes without providing the HTTP service. Declare supported routes, snapshot retention and the maximum permitted observation age. Run the [two-operator corpus](vectors/streams.json) and field exercises 1, 2 and 10. An isolated lab can use `fixture` observations. A live claim requires independent authority checks, native cursor isolation, explicit destination results and actual loss and recovery of an operator.
