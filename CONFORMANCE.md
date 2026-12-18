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
| community | The complete `staya-community/1` profile, including governance, voter protection, independent recourse, recoverable state, portable export and independent formation. |

## Evidence classes

1. **Document checks** verify identifiers, links, the graph, bundle contents and schemas.
2. **Application examples** evaluate normalized observations, multi-source filtering, scoped posting, direct disclosure versus delegated access, membership, tags and archival framing. These examples assume observations already obtained from the relevant proof services.
3. **Field qualification** uses independent implementations, physical clients and real test-network evidence. The [field scenarios](vectors/FIELD.md) define outcomes that remain to be demonstrated. A green build establishes the automated subset only.

Implementations report an outcome and its evidence for each applicable rule. Record an explicit reason for every unsupported capability. A conformance claim lists all omitted profiles. New capability declarations require fresh checks for that scope. A combined view must pass both single-source and cross-source checks.

## Repeatability

Publish the source revision, pinned dependency versions, class and network, observed heights, signed stream heads, test inputs and outcomes. Compare identical inputs. A local visibility policy may intentionally affect presentation. Independent clients must still agree on verified identities, signed evidence, raw public event IDs for the same declared scope, and the presence of gaps.

## Public stream implementation target

Clients and operators claiming `staya-public-stream/1` implement [chapter 11](spec/11-streams.md) alongside their class duties. A regular relay can deliver signed notes without providing the HTTP service. Declare supported routes, snapshot retention and the maximum permitted observation age. Run the [two-operator corpus](vectors/streams.json) and field exercises 1, 2 and 10. An isolated lab can use `fixture` observations. A live claim requires independent authority checks, native cursor isolation, explicit destination results and actual loss and recovery of an operator.

## Community qualification

For `staya-community/1` implement the transitive requirements of chapters 12–16 starting with the first participant. The deployment can combine independently supplied services. It must name the provider for each required function and demonstrate the whole chain. A wallet or relay can report a narrower tested component without asserting the full class.

1. **Record evidence.** Validate each typed body, canonical ID and direction of every reference. Verify negative shape controls and wrong-context examples. A digest match is insufficient for authority.
2. **Application evidence.** Replay the [governance corpus](vectors/governance.json) under the [runner contract](vectors/README.md). Record codes, facts and ordered effects. Verify the same decision with a second reader. The portable exercise supplies normalized observations for most custody, registry, identity, backup and audit inputs. It does not run the Namecoin consensus engine, attest biological uniqueness, demonstrate a production key ceremony or qualify an external election service.
3. **Field evidence.** Complete the applicable [field exercises](vectors/FIELD.md). Record issuer, actor, epoch, threshold verification, exact horizons, source and successor state, gaps, visibility, effects, independent operator ownership and recovery proof. Exercise both a fresh and a previously synchronized reader. Test the source refusing to cooperate. A local pair of processes is useful protocol evidence under one administrative domain.
4. **Deployment disclosure.** Name the charter model and revision, franchise, policy parameters, unsupported profiles, polls and key-release trust assumptions. State whether the count was publicly reproduced or independently attested. An actor roll cannot claim one vote per human. A threshold policy cannot certify independence of the people who hold the keys.

The reference profile's clocks, voting thresholds and recovery ceremony are design proposals. A different scoring or tally algorithm requires a distinct negotiated procedure, fresh vectors and a migration. Keep an existing charter on its prior rule until that rule has authorized the change. A product adapter is usable only after explicit negotiation. No fallback from contract ratification to a different method is allowed.
