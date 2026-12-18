"""Draft.3 portable checks. Authority observations are synthetic unless bytes are checked here."""

from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json
from coincurve import PublicKeyXOnly

from examples import check_event, compact, expect


def digest(value):
    return sha256(compact(value)).hexdigest()


def tag(domain, data):
    key = sha256(domain.encode("ascii")).digest()
    return sha256(key + key + data).digest()


def result(code, *writes, **facts):
    return {"code": code, "writes": list(writes), "facts": facts}


def check_charter(body, powers, catalog):
    """A collective claim must survive the weakest branch of every power."""
    if body["context"] != powers["context"] or body["authority_rules"] != powers["authority_rules"]:
        return result("WRONG_CONTEXT")
    collective = body["model"] != "owner"
    if not powers["valid_from"] <= body["activate_after"] < powers["valid_until"]:
        return result("BAD_WINDOW")
    used = set()
    domains = {}
    principals = {}
    for role in catalog["planes"]:
        paths = [row["policy_sha256"] for row in powers["powers"][role]]
        if paths != sorted(set(paths)):
            return result("DUPLICATE_SEAT")
        for path in powers["powers"][role]:
            seats = path["seats"]
            signers = {row["signer"]["actor_id"] for row in seats}
            keys = {row["key_sha256"] for row in seats}
            labels = [row["seat"] for row in seats]
            owners = {row["domain"] for row in seats}
            if (
                len(keys) != len(seats)
                or labels != sorted(set(labels))
                or len(signers) != len(seats)
                or used & keys
            ):
                return result("DUPLICATE_SEAT")
            if role == "name" and len(seats) > 15:
                return result("BAD_THRESHOLD")
            if path["threshold"] > len(seats):
                return result("BAD_THRESHOLD")
            if collective and (path["threshold"] < 2 or len(owners) != len(seats)):
                return result("CAPTURE_RISK")
            used.update(keys)
            domains.setdefault(role, set()).update(owners)
            principals.setdefault(role, set()).update(signers)
    if collective and (
        domains["control"] & domains["recovery"]
        or domains["registry_restore"] & domains["archive"]
        or principals["control"] & principals["recovery"]
        or principals["registry_restore"] & principals["archive"]
    ):
        return result("CAPTURE_RISK")
    model = body["model"]
    expected = "heads_weight_constituents" if model == "federated" else "heads_and_weight"
    for name, rule in body["decisions"].items():
        if model in ("direct", "cooperative", "federated") and name in PROTECTED:
            if rule["electors"] != expected:
                return result("MISSING_CHAMBER")
        if name in PROTECTED and not rule["delay_blocks"]:
            return result("NO_DELAY")
    return result("VALID")


PROTECTED = {"charter", "signer", "operator", "recover", "transfer"}


def adoption(x):
    if x["previous"] != x["active"] or x["revision"] != x["old_revision"] + 1:
        return result("DISPUTED")
    if x["voted_under"] != x["active"] or not x["prior_approvals"]:
        return result("UNAUTHORIZED")
    if x["mode"] == "contracts-v1":
        if not x["enabled"]:
            return result("UNSUPPORTED")
        parties = x["parties"]
        if not 2 <= len(parties) <= 32 or len(set(parties)) != len(parties):
            return result("PARTY_SET")
        if sorted(x["assents"]) != sorted(parties) or x["config"] != x["candidate"]:
            return result("ASSENT_INVALID")
        if not x["agreement_live"]:
            return result("AGREEMENT_CLOSED")
    elif x["mode"] != "core":
        return result("UNSUPPORTED")
    if x["now"] < x["activate_after"]:
        return result("PENDING_EXECUTION")
    if not x["selected"]:
        return result("EVIDENCE_UNAVAILABLE")
    return result("EFFECTIVE", "charter-head")


def rotation(x):
    """Compare control, spend, membership and continuing grant as separate outcomes."""
    if x["decision"] != "RATIFIED":
        return result("UNAUTHORIZED")
    if not x["activation"] <= x["height"] < x["deadline"]:
        return result("PENDING_EXECUTION" if x["height"] < x["activation"] else "NONEXECUTION")
    if x["actor"] != x["next_actor"] or x["registration"] != x["next_registration"]:
        return result("DIFFERENT_LINEAGE")
    if x["epoch"] != x["next_epoch"]:
        return result("EPOCH_TRANSITION_REQUIRED")
    if x["recovery"] != x["next_recovery"]:
        return result("RECOVERY_CHANGE_DENIED")
    for seats in (x["before"], x["after"]):
        if len(seats) != len(set(seats)) or not 1 <= x["threshold"] <= len(seats) <= 15:
            return result("BAD_THRESHOLD")
    if x["after"] != x["elected"] or x["script"] != x["voted_script"] or x["alternate_bypass"]:
        return result("DISPUTED")
    if x["script"] == x["previous_script"] or not x["immediate_predecessor"]:
        return result("INVALID_ROLL")
    if not x["confirmed"]:
        return result("PENDING_EXECUTION")
    voters = set(x["signers"])
    if (
        len(voters) != len(x["signers"])
        or len(voters) != x["threshold"]
        or not voters <= set(x["before"])
        or not x["sighash_all"]
    ):
        return result("BAD_NAME_QUORUM")
    if not x["controller_signature"] or not x["successor_acceptance"]:
        return result("CONTROL_UNVERIFIED")
    if not x["new_seat_acceptance"]:
        return result("MISSING_ACCEPTANCE")
    if x["manifest_role_changed"] and not x["fresh_manifest"]:
        return result("MANIFEST_UNAVAILABLE")
    membership_live = x["same_entry"] and x["bilateral"] and x["unspent"]
    reuse = membership_live and x["unchanged_grant_role"] and x["grant_live"] and not x["closed"]
    return result("EFFECTIVE", "authority-head", membership=membership_live, grant=reuse)


def roll_change(x):
    if x["side"] == "issuer" and not x["manifest_authority"]:
        return result("ISSUER_REQUIRED")
    if not x["statement"]:
        return result("NO_DECLARATION")
    if not x["entry_bound"]:
        return result("DECLARED")
    if not x["included"]:
        return result("PENDING")
    if not x["proof_available"]:
        return result("EVIDENCE_UNAVAILABLE")
    if x["spent"]:
        return result("ENDED")
    if not x["same_subject"] or not x["same_epoch"] or not x["same_entry"]:
        return result("AFFILIATION_INVALID")
    return result("CONFIRMED", roles=sorted(set(x["offered"]) & set(x["accepted"])))


def replacement(x):
    if not x["fresh_grant"] or not x["same_scope"] or not x["same_beneficiary"]:
        return result("UNAUTHORIZED")
    if x["residual_seal_power"] or x["old_plan_live"]:
        return result("RESIDUAL_AUTHORITY")
    if x["closed"] or x["old_entry_replaced"]:
        return result("NEW_ADMISSION_REQUIRED")
    if not x["fenced"] or not x["nonce_log"] or not x["verified_balance"]:
        return result("READ_ONLY")
    if x["already"]:
        return result("REPLAY" if x["already"] == x["grant_id"] else "CONFLICT")
    parts = (x["limit"], x["settled"], x["pending"], x["requested"])
    available = x["limit"] - x["settled"] - x["pending"]
    if any(type(v) is not int or v < 0 for v in parts) or x["requested"] > available:
        return result("EXCESS_BUDGET")
    return result("REPLACED", "fence-and-carry", available=available, held=x["pending"])


def member_root(entries, seed):
    """Reconstruct the public depth-34 root without relying on an issuer's claimed count."""

    def empty(level, index):
        return tag("seallink-set-mask/1", seed + bytes([level]) + index.to_bytes(8, "big"))

    prefix = "seallink-member-entry/2"
    hashes = [tag(prefix, compact(row)) for row in entries]
    if len(hashes) != len(set(hashes)):
        raise ValueError("duplicate leaf")
    layer = {}
    for value in sorted(hashes):
        counter = 0
        while True:
            slot = tag("seallink-set-slot/1", seed + value + counter.to_bytes(4, "big"))
            key = int.from_bytes(slot[:8], "big") & ((1 << 34) - 1)
            if key not in layer:
                break
            counter += 1
        layer[key] = tag("seallink-merkle-leaf/1", value)
    for level in range(34):
        parents = {}
        for index in {pos >> 1 for pos in layer}:
            pair = [2 * index, 2 * index + 1]
            nodes = b"".join(layer[i] if i in layer else empty(level, i) for i in pair)
            parents[index] = tag("seallink-merkle-node/1", nodes)
        layer = parents
    return layer.get(0, empty(34, 0)).hex()


def listing(x):
    if x["mode"] == "confidential" or not x["consent"]:
        return result("DISCLOSURE_DENIED")
    if x["mode"] == "listed":
        return result("DISCLOSURE_DENIED" if x["seed"] else "PARTIAL")
    if x["mode"] != "enumerable" or not x["seed"]:
        return result("INCOMPLETE_ROSTER")
    entries = x["entries"]
    ids = [digest(r) for r in entries]
    actors = {row["member_actor_id"] for row in entries}
    if (
        len(entries) != x["count"]
        or ids != sorted(set(ids))
        or len(actors) != len(ids)
        or x["head"]["set_kind"] != "members"
        or x["head"]["actor_id"] != x["issuer"]
        or x["head"]["controller_epoch"] != x["epoch"]
        or any(
            r["type"] != "seallink-member-entry/2"
            or (r["network"], r["genesis"]) != (x["head"]["network"], x["head"]["genesis"])
            or (r["org_actor_id"], r["org_controller_epoch"]) != (x["issuer"], x["epoch"])
            for r in entries
        )
    ):
        return result("INCOMPLETE_ROSTER")
    root = member_root(entries, bytes.fromhex(x["seed"]))
    head = {**x["head"], "merkle_root": root}
    if head != x["head"] or digest(head) != x["manifest_pin"]:
        return result("INCOMPLETE_ROSTER")
    return result("ENUMERATED", root=root, entries=len(ids))


def freeze(x):
    if not x["cadence"] or x["notice"] < x["lag"] + x["origin"]:
        return result("INVALID_FREEZE")
    cut = x["notice"] - x["lag"]
    snap = x["origin"] + ((cut - x["origin"]) // x["cadence"]) * x["cadence"]
    if x["snapshot"] != snap or x["snapshot"] >= x["notice"]:
        return result("INVALID_FREEZE")
    if not x["complete"] or not x["same_chain"] or not x["reviewed"] or x["challenge"]:
        return result("ELECTION_HELD")
    if x["joined"] > snap or x["ended"] and x["ended"] <= snap:
        return result("INELIGIBLE")
    if snap - x["joined"] < 12960:
        return result("TOO_NEW")
    return result("ELIGIBLE", snapshot=snap)


def person(x):
    if x["basis"] == "member":
        return result("ACTOR_ONLY")
    if x["basis"] != "person" or not x["supported"]:
        return result("UNSUPPORTED")
    if len(x["registrars"]) != 4 or len(set(x["registrars"])) != 4:
        return result("CAPTURE_RISK")
    approvals = x["approved_by"]
    if (
        not set(approvals) <= set(x["registrars"])
        or len(set(approvals)) < 3
        or len(approvals) != len(set(approvals))
        or x["conflicted"]
    ):
        return result("ISSUANCE_DENIED")
    if not x["common_register"] or not x["resolved"] or x["conflict"]:
        return result("ELECTION_HELD")
    previous = x["registered"]
    if previous:
        if previous != x["slot"]:
            return result("DUPLICATE_PERSON")
        return result("SAME_SEAT")
    return result("ISSUED", "slot-reserved")


def score(x):
    age = x["snapshot"] - x["joined"]
    if not x["continuous"] or age < 12960:
        return result("TOO_NEW")
    if not x["complete"]:
        return result("ELECTION_HELD")
    end = (x["snapshot"] + 1) // 4320
    accepted = {}
    for item in x["activity"]:
        period = item["height"] // 4320
        if not max(0, end - 12) <= period < end or item["height"] < x["joined"]:
            continue
        witnesses = set(item["domains"])
        if (
            len(witnesses) < 2
            or x["domain"] in witnesses
            or not item["receipt"]
            or item["kind"] not in x["allowed"]
        ):
            continue
        if item["source"] in accepted and accepted[item["source"]] != item:
            return result("CONFLICTING_CREDIT")
        accepted[item["source"]] = item
    periods = len({row["height"] // 4320 for row in accepted.values()})
    return result("ELIGIBLE", heads=1, weight=100 + 10 * min(6, age // 26280) + 5 * min(8, periods))


def vote(x):
    signed = x["signed"]
    ballot = signed["ballot"]
    poll = digest({k: ballot[k] for k in ("context", "motion_id", "roll_id", "round")})
    if (
        ballot["poll_id"] != poll
        or poll != x["poll"]
        or ballot["context"] != signed["context"]
        or ballot["proposal"] != x["proposal"]
        or ballot["chamber"] != x["chamber"]
    ):
        return result("WRONG_POLL")
    nullifier = digest({"poll_id": poll, "chamber": ballot["chamber"], "slot": x["slot"]})
    if (
        not x["eligible"]
        or x["key"] != ballot["key"]
        or x["eligibility"] != ballot["eligibility"]
        or nullifier != ballot["one_use"]
    ):
        return result("UNAUTHORIZED")
    try:
        valid = PublicKeyXOnly(bytes.fromhex(x["key"])).verify(
            bytes.fromhex(signed["signature"]), bytes.fromhex(digest(ballot))
        )
    except ValueError:
        valid = False
    if not valid:
        return result("BAD_SIGNATURE")
    if x["existing"]:
        return result("REPLAY" if digest(ballot) == x["existing"] else "BALLOT_CONFLICT")
    if not x["open"] <= x["height"] < x["close"]:
        return result("OUTSIDE_POLL")
    return result("ACCEPTED", "spent-and-receipt")


def concentration(x):
    # Multiple aliases with the same resolved slot cannot inflate either count.
    cutoff = max(10, (x["eligible"] + 19) // 20)
    if not x["complete"] or not x["independent"]:
        return result("ELECTION_HELD")
    if len(set(x["cohort"])) >= cutoff and not x["reviewed"]:
        return result("ELECTION_HELD")
    return result("REVIEWED", threshold=cutoff, excluded=0)


def chamber(rows, eligible, weighted):
    counts = Counter()
    weights = Counter()
    if not rows or eligible < 1:
        raise ValueError("incomplete electorate")
    for count, weight, choice in rows:
        if (
            choice not in ("yes", "no", "abstain", "absent")
            or type(count) is not int
            or type(weight) is not int
            or not 1 <= count <= eligible
            or not (100 <= weight <= 200 if weighted else weight == 1)
        ):
            raise ValueError("invalid partition")
        counts[choice] += count
        weights[choice] += count * weight
    if sum(counts.values()) != eligible:
        raise ValueError("roll size")
    return counts, weights


def tally(x):
    if x["round"] not in (1, 2) or (x["round"] == 2 and not x["protected"]):
        return result("ELECTION_HELD")
    if not all(x[k] for k in ("complete", "reviewed", "audited", "current", "ballots_bound")):
        return result("ELECTION_HELD")
    try:
        people, weights = chamber(x["rows"], x["eligible"], True)
        extra = None
        if x["federated"]:
            extra, _ = chamber(x["constituents"], x["organizations"], False)
            if not x["mandates"]:
                return result("ELECTION_HELD")
        if sum(weights.values()) != x["weight"]:
            return result("ELECTION_HELD")
    except ValueError:
        return result("ELECTION_HELD")
    groups = [people, weights] + ([extra] if extra is not None else [])
    facts = dict(heads=people["yes"], weight=weights["yes"])
    if any(2 * (sum(g.values()) - g["absent"]) < sum(g.values()) for g in groups):
        return result("NO_QUORUM", **facts)
    if not x["protected"]:
        accepted = all(2 * g["yes"] > sum(g.values()) - g["absent"] for g in groups)
    else:
        enough = [3 * g["yes"] >= 2 * sum(g.values()) for g in groups]
        accepted = all(enough)
        if x["round"] == 2:
            if (
                not x["reconfirmation"]
                or not x["same_roll"]
                or not x["same_proposal"]
                or not x["prior_reconfirm"]
                or x["delay"] < 4320
            ):
                return result("ELECTION_HELD")
            accepted = enough[0] and all(enough[2:])
        elif not accepted and enough[0] and all(enough[2:]) and x["reconfirmation"]:
            return result("RECONFIRM", **facts)
    return result("RATIFIED" if accepted else "REJECTED", **facts)


def enforcement(x):
    if not x["accepted"]:
        return result("DECLARATION_ONLY")
    if not x["grant"] or not x["scope"] or not x["active"] or x["affiliation_closed"]:
        return result("UNAUTHORIZED")
    if x["action"] == "reverse":
        if x["conflict"] or not x["reviewed"]:
            return result("INDEPENDENT_REVIEW_REQUIRED")
        if x["predecessor"] not in x["restrictions"]:
            return result("DISPUTED")
    if x["action"] == "sustained_hide" and len(set(x["approvers"])) < x["minimum"]:
        return result("APPROVAL_REQUIRED")
    if x["action"] == "temporary_hide" and x["height"] >= x["deadline"]:
        return result("EXPIRED")
    if x["committed"]:
        return result("REPLAY" if x["committed"] == x["request"] else "CONFLICT")
    if not x["receipt"]:
        return result("PENDING")
    remaining = set(x["restrictions"])
    if x["action"] == "reverse":
        remaining.remove(x["predecessor"])
    else:
        remaining.add(x["request"])
    return result("ENFORCED", "effect-and-receipt", active=sorted(remaining))


def report(x):
    event = x["event"]
    try:
        check_event(event)
    except ValueError:
        return result("BAD_SIGNATURE")
    if not x["public_consent"] or x["confidential"]:
        return result("PRIVATE_INTAKE")
    if event["kind"] == 1984:
        for k, target in (("p", x["author"]), ("e", x["target"])):
            tags = [tag for tag in event["tags"] if tag[0] == k]
            if len(tags) != 1 or len(tags[0]) < 3 or tags[0][1] != target or tags[0][2] != x["category"]:
                return result("BAD_REPORT_TARGET")
        return result("REPORTED", "case-receipt")
    if event["kind"] == 1985:
        return result("ADVISORY")
    return result("UNSUPPORTED")


def publication(x):
    if x["reply"] == "timeout":
        return result("RECONCILE")
    if x["reply"] == "refused":
        return result("OUTBOX_ONLY" if x["route"] == "none" else "ALTERNATE_AVAILABLE")
    if x["reply"] == "ok":
        return result("RELAY_ACK")
    if x["reply"] == "admission":
        return result("ADMISSION_ONLY")
    if x["reply"] != "promise" or not x["authenticated"] or not x["scope"]:
        return result("INVALID_PROMISE")
    if not x["archive_consent"]:
        return result("DISCLOSURE_DENIED")
    if x["height"] < x["deadline"]:
        return result("PENDING")
    if not x["closed"] or not x["covered"] or not x["complete"]:
        return result("EVIDENCE_UNAVAILABLE")
    if x["included"]:
        return result("RECOVERABLE" if x["bytes_available"] else "BYTES_MISSING")
    return result("AUTHORIZED_EXCEPTION" if x["exception"] else "OMISSION_PROVEN")


def restore(x):
    if not x["supported"]:
        return result("UNSUPPORTED")
    if not x["fenced"] or x["next_token"] <= x["token"]:
        return result("FENCED")
    domains = x["domains"]
    if (
        not 2 <= x["threshold"] <= len(set(x["custodians"])) <= 16
        or not set(domains) <= set(x["custodians"])
        or len(domains) != len(set(domains))
        or len(domains) < x["threshold"]
        or not x["authorized"]
    ):
        return result("RELEASE_DENIED")
    if not x["same_generation"] or not x["authentic"]:
        return result("BAD_BACKUP")
    if x["prior"] > x["witness"] or x["previous_digest"] != x["snapshot_digest"]:
        return result("ROLLBACK")
    position, commitment = x["prior"], x["snapshot_digest"]
    for row in x["deltas"]:
        if row["position"] != position + 1 or row["previous"] != commitment:
            return result("HISTORY_GAP")
        position, commitment = row["position"], digest(row)
    if position != x["witness"] or commitment != x["witness_digest"]:
        return result("HISTORY_GAP")
    if not x["rechecked"] or not x["independent_audit"] or not x["closures_preserved"]:
        return result("READ_ONLY")
    return result("RESTORED", "activate-writer", position=position, token=x["next_token"])


def fork(x):
    if x["source"] == x["target"] or not x["fresh_registration"] or not x["new_charter"]:
        return result("DIFFERENT_LINEAGE")
    if x["inherited"] or x["private_export"] or x["carried_tokens"]:
        return result("AUTHORITY_LEAK")
    if not x["audience"] or not x["provenance"]:
        return result("IMPORT_DENIED")
    if x["supporters"] > x["population"] and x["verified_roll"]:
        return result("BAD_DENOMINATOR")
    admitted = {key for key, consent, verified in x["applications"] if consent and verified}
    seen = {}
    for scope, event, content in x["public"]:
        if event in seen and seen[event][0] != content:
            return result("DISPUTED")
        seen.setdefault(event, (content, set()))[1].add(scope)
    return result(
        "PARTIAL" if x["gaps"] else "INDEPENDENT",
        "new-head",
        members=len(admitted),
        events=len(seen),
        origins=sum(len(row[1]) for row in seen.values()),
        mandate="verified" if x["verified_roll"] and x["endorsed"] else "unknown",
    )


def cutover(x):
    if x["conflict"]:
        return result("DISPUTED")
    if not x["appointment"] or x["next"] <= x["prior"] or x["scope"] != x["target"]:
        return result("INVALID_ASSIGNMENT")
    if not x["fence"] or not x["recover_pending"] or not x["witness"]:
        return result("READ_ONLY")
    if x["applied"]:
        return result("REPLAY" if x["applied"] == x["request"] else "CONFLICT")
    return result("ACTIVE", "assignment", new_events=sorted(set(x["received"]) - set(x["seen"])))


def negotiate(x):
    if (
        x["edition"] != "0.1.0-draft.3"
        or x["profile"] != "staya-community/1"
        or "community" not in x["classes"]
        or x["proof"] != "verified"
    ):
        return result("UNSUPPORTED")
    if len(set(x["ingress"])) < 2 or len(set(x["reviewers"])) < 2 or not x["offline_export"]:
        return result("EXIT_UNAVAILABLE")
    if not x["disclosed"] or not x["consent"]:
        return result("CONSENT_REQUIRED")
    return result("READY")


def founding(x):
    if x["now"] >= x["expires"] or not x["start"] < x["first_vote"] < x["expires"]:
        return result("MAINTENANCE_ONLY")
    if x["operation"] not in {"enroll", "services", "preserve", "appeal", "prepare_vote"}:
        return result("UNAUTHORIZED")
    if not x["setup_authority"]:
        return result("UNAUTHORIZED")
    return result("SETUP_ONLY")


def intersection(x):
    n, q, f = x["domains"], x["threshold"], x["dishonest"]
    if not (0 <= f < n and 1 <= q <= n):
        return result("BAD_THRESHOLD")
    if x["equivocation"]:
        return result("DISPUTED")
    if x["ordered_spend"]:
        return result("SPEND_ONLY" if x["confirmed"] else "PENDING_EXECUTION")
    if 2 * q - n <= f or not x["durable_choice"]:
        return result("UNSAFE_INTERSECTION")
    if q > n - f:
        return result("QUORUM_CAN_STALL")
    return result("INTERSECTION_OK")


def ratification(x):
    if x["candidate"] != x["signed_candidate"] or x["prior"] != x["authorized_under"]:
        return result("DISPUTED")
    if not x["policy_matches"] or not x["witness"] or not x["opened"]:
        return result("EVIDENCE_UNAVAILABLE")
    if not x["eligible_profile"] or not x["scope_matches"]:
        return result("UNAUTHORIZED")
    if not x["old_threshold"] <= len(x["previous_seats"]):
        return result("BAD_THRESHOLD")
    voters = set(x["approvers"])
    if (
        len(voters) != len(x["approvers"])
        or len(voters) < x["old_threshold"]
        or not voters <= set(x["previous_seats"])
        or voters & set(x["conflicted"])
    ):
        return result("APPROVAL_REQUIRED")
    if not x["start"] <= x["observed"] < x["end"]:
        return result("EXPIRED")
    return result("RATIFIED")


def refresh(x):
    if not x["issuer"] or not x["prior_entry"] or not x["audience"]:
        return result("UNAUTHORIZED")
    if x["withdrawn"]:
        return result("ENDED")
    if not x["current_head"]:
        return result("EVIDENCE_UNAVAILABLE")
    if not x["primary"] and not x["authorized_replica"]:
        return result("HISTORICAL_ONLY")
    return result("FRESH_PATH", "refresh-receipt")


def carry(x):
    if x["private"] or not x["consent"]:
        return result("DISCLOSURE_DENIED")
    if x["ambiguous"]:
        return result("RECONCILE")
    if x["new_scope"]:
        if not x["fresh_consent"] or x["event"] == x["original"]:
            return result("NEW_SIGNATURE_REQUIRED")
        return result("NEW_INTENT")
    if x["event"] != x["original"]:
        return result("CONTENT_MISMATCH")
    if x["official"] and not x["appointment"]:
        return result("UNAUTHORIZED")
    if x["alternative"] and x["verified_hint"]:
        return result("ALTERNATE_COPY", "outbox")
    return result("EXPORT_ONLY", "outbox")


def recall(x):
    if not x["entitled"] or not x["prior_rule"]:
        return result("UNAUTHORIZED")
    if x["reviewer"] in x["conflicted"] or not x["independent"]:
        return result("INDEPENDENT_REVIEW_REQUIRED")
    if x["now"] >= x["term_until"]:
        return result("MAINTENANCE_ONLY")
    return result("RECALL_OPEN", "notice")


def package(x, records):
    record = records["staya-continuity-package/1"]["body"]
    destination = records["staya-fork/1"]["body"]
    if x["target"] != destination["context"] or x["source"] != record["context"]:
        return result("WRONG_CONTEXT")
    if (
        destination["package"] != digest(record)
        or destination["source"] != record["context"]
        or destination["cutoff"] != record["cutoff"]
        or x["cutoff"] != record["cutoff"]
    ):
        return result("DISPUTED")
    files = x["files"]
    if not files:
        return result("HISTORY_GAP")
    if files != record["files"] or any(f["path"] != "objects/" + f["sha256"] for f in files):
        return result("BAD_PATH")
    paths = {f["sha256"] for f in files}
    if sorted(x["imported"] + x["excluded"]) != sorted(paths):
        return result("UNACCOUNTED_FILE")
    if not x["allowed"] or not x["retention"]:
        return result("DISCLOSURE_DENIED")
    body = compact(x["event"])
    if len(body) != files[0]["bytes"] or sha256(body).hexdigest() != files[0]["sha256"]:
        return result("CONTENT_MISMATCH")
    check_event(x["event"])
    ids = [bytes.fromhex(x["event"]["id"])]
    expect(sha256(b"".join(ids)).hexdigest(), record["streams"][0]["set_sha256"], "restored set")
    return result("VERIFIED", files=len(files))


def segments(x):
    """Verify the two ordered manifests before accepting any public archive selection."""
    parts, selections = x["parts"], x["selections"]
    total = len(parts)
    if not 1 <= total <= 4096 or len(selections) != total:
        return result("HISTORY_GAP")
    source, target = x["source"], x["target"]
    if source["actor_id"] == target["actor_id"] or source["registration"] == target["registration"]:
        return result("WRONG_CONTEXT")
    prior_part = prior_selection = None
    previous_path = ""
    imported = excluded = 0
    for i, (part, selection) in enumerate(zip(parts, selections, strict=True), 1):
        if part["context"] != source or selection["source"] != source or selection["context"] != target:
            return result("WRONG_CONTEXT")
        if any(row["total_parts"] != total or row["part"] != i for row in (part, selection)):
            return result("HISTORY_GAP")
        if (
            part.get("previous_part") != prior_part
            or selection.get("previous_part") != prior_selection
            or selection["package"] != x["package_id"]
            or any(selection[k] != part[k] for k in ("source_head", "cutoff"))
            or any(
                part[k] != parts[0][k]
                for k in ("source_charter", "source_head", "cutoff", "assignments", "streams")
            )
            or selection.get("support_record") != selections[0].get("support_record")
            or selection["successor_head"] != selections[0]["successor_head"]
        ):
            return result("DISPUTED")
        if not part["files"] and (total != 1 or part["streams"]):
            return result("HISTORY_GAP")
        names = []
        for item in part["files"]:
            if item["path"] != "objects/" + item["sha256"] or item["path"] <= previous_path:
                return result("BAD_PATH")
            previous_path = item["path"]
            names.append(item["sha256"])
        include, omit = selection["imported"], selection["excluded"]
        if include != sorted(include) or omit != sorted(omit) or sorted(include + omit) != names:
            return result("UNACCOUNTED_FILE")
        imported += len(include)
        excluded += len(omit)
        prior_part = digest(part)
        prior_selection = digest(selection)
    if prior_part != x["package_id"] or prior_selection != x["fork_id"]:
        return result("DISPUTED")
    return result("VERIFIED", parts=total, imported=imported, excluded=excluded)


def interval(x, records):
    promise = records["staya-publication-promise/1"]["body"]
    closing = records["staya-publication-interval/1"]["body"]
    disposition = records["staya-disposition/1"]["body"]
    if not x["signed"] or x["service"] != promise["service"] or x["event"] != promise["event_id"]:
        return result("INVALID_PROMISE")
    if (
        not x["current"]
        or x["previous_end"] + 1 != closing["first"]
        or x["positions"] != list(range(closing["first"], closing["last"] + 1))
    ):
        return result("EVIDENCE_UNAVAILABLE")
    if (
        closing["service"] != promise["service"]
        or closing["interval"] != promise["interval"]
        or closing["promises"] != digest([digest(promise)])
        or closing["dispositions"] != digest([digest(disposition)])
        or x["promise_id"] != disposition["promise_id"]
        or promise["position"] != disposition["position"]
    ):
        return result("DISPUTED")
    return result("COVERED")


def delivery(x, records):
    promise = records["staya-publication-promise/1"]["body"]
    note = x["event"]
    try:
        check_event(note)
    except ValueError:
        return result("BAD_SIGNATURE")
    tags = [t for t in note["tags"] if t[0] == "staya-request"]
    if (
        tags != [["staya-request", "1", x["request_id"]]]
        or promise["request_id"] != x["request_id"]
        or x["author"] != note["pubkey"]
        or promise["event_id"] != note["id"]
        or promise["event_sha256"] != digest(note)
        or promise["service"]["scope"] != x["scope"]
    ):
        return result("CONFLICT")
    if not x["read_authority"]:
        return result("UNAUTHORIZED")
    if not x["committed"]:
        return result("PENDING")
    return result("RECEIPT", promise_id=digest(promise))


def schedule(x, records):
    """Resolve both intervals from the prior charter. Later results can only shorten the execution period."""
    motion = records["staya-motion/1"]["body"]
    charter = records["staya-charter/1"]["body"]
    terms = charter["election"]
    review = motion["notice"]["height"] + terms["review_blocks"]
    first_open = review + 1
    first_close = first_open + terms["poll_blocks"]
    deadline = first_close + terms["execution_blocks"]
    if x["round"] not in (1, 2) or (
        x["round"] == 2 and not (terms["reconfirmation"] and x["second_allowed"] and x["prior_reconfirm"])
    ):
        return result("ELECTION_HELD")
    opening = first_open if x["round"] == 1 else first_close + 4320
    closing = opening + terms["poll_blocks"]
    activate = x["ratified"] + charter["decisions"][motion["operation"]]["delay_blocks"]
    if (
        not motion["snapshot"]["height"] <= x["horizon"] <= review
        or (x["challenge_end"], x["opens"], x["closes"], x["execute_before"])
        != (review, opening, closing, deadline)
        or x["ratified"] < closing
        or max(activate, deadline) > 2**53 - 1
    ):
        return result("BAD_WINDOW")
    if activate >= deadline:
        return result("NONEXECUTION")
    return result("SCHEDULED", activate_after=activate)


def electorate(x, records):
    motion = records["staya-motion/1"]["body"]
    roll = records["staya-electorate/1"]["body"]
    page = records["staya-electorate-page/1"]["body"]
    return audit_roll(x, motion, roll, [page])


def audit_roll(x, motion, roll, pages):
    """Rebuild the complete ordered electorate from its separately authenticated pages."""
    if (x["evidence"] == "public-only" and roll["check"] == "attested") or not x["completeness"]:
        return result("ELECTION_HELD")
    if (
        x["source"] != roll["source_head"]
        or x["motion"] != digest(motion)
        or motion["context"] != roll["context"]
    ):
        return result("WRONG_CONTEXT")
    if (
        x["pages"] != [digest(p) for p in pages]
        or digest(x["pages"]) != roll["roll_root"]
        or any(
            p["number"] != i or p["motion_id"] != x["motion"] or p["context"] != roll["context"]
            for i, p in enumerate(pages)
        )
        or roll["motion_id"] != digest(motion)
        or roll["snapshot"] != motion["snapshot"]
        or roll["horizon"] != motion["horizon"]
    ):
        return result("DISPUTED")
    seats = x["seats"]
    if any(len({row[k] for row in seats}) != len(seats) for k in ("slot", "credential", "key")):
        return result("DUPLICATE_SEAT")
    total = 0
    for row in seats:
        age = roll["snapshot"]["height"] - row["joined_height"]
        periods = row["credited_periods"]
        k = (roll["snapshot"]["height"] + 1) // 4320
        if (
            age < 12960
            or periods != sorted(set(periods))
            or any(not max(k - 12, 0) <= i < k or (i + 1) * 4320 <= row["joined_height"] for i in periods)
        ):
            return result("INELIGIBLE")
        w = 100 + 10 * min(6, age // 26280) + 5 * min(8, len(periods))
        if w != row["weight"]:
            return result("BAD_WEIGHT")
        total += w
    if (
        seats != [row for page in pages for row in page["seats"]]
        or any(a["slot"] >= b["slot"] for a, b in zip(seats, seats[1:]))
        or total != roll["total_weight"]
        or len(seats) != roll["eligible"]
    ):
        return result("DISPUTED")
    return result("VERIFIED", seats=len(seats), weight=total)


OPERATIONS = {
    "adoption": adoption,
    "rotation": rotation,
    "membership": roll_change,
    "replacement": replacement,
    "founding": founding,
    "intersection": intersection,
    "concentration": concentration,
    "negotiate": negotiate,
    "ratification": ratification,
    "refresh": refresh,
    "carry": carry,
    "recall": recall,
    "listing": listing,
    "freeze": freeze,
    "person": person,
    "score": score,
    "ballot": vote,
    "tally": tally,
    "report": report,
    "moderation": enforcement,
    "publication": publication,
    "restore": restore,
    "fork": fork,
    "segments": segments,
    "cutover": cutover,
}


def run(root, validator, rules):
    def unique(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise ValueError("duplicate governance field")
        return obj

    def exact(token):
        raise ValueError(f"invalid governance number {token}")

    def read(path):
        return json.loads(
            (root / path).read_text(encoding="utf-8"),
            object_pairs_hook=unique,
            parse_float=exact,
            parse_constant=exact,
        )

    catalog = read("registry/governance.json")
    cases = read("vectors/governance.json")
    expect(cases["profile"], catalog["profile"], "profile")
    records = cases["records"]
    expect(set(catalog["records"]), set(records), "governance body inventory")
    expect(
        {item["$ref"].split("/")[-1] for item in validator.schema["oneOf"]},
        {row["definition"] for row in catalog["records"].values()},
        "schema inventory",
    )
    for kind, meta in catalog["records"].items():
        example = records[kind]
        data = example["body"]
        expect(data["type"], kind, kind)
        validator.validate(data)
        expect(digest(data), example["id"], kind + " canonical ID")
        expect(validator.is_valid({**data, "extra": 1}), False, kind + " closed")
        for key in validator.schema["$defs"][meta["definition"]]["required"]:
            expect(
                validator.is_valid({k: v for k, v in data.items() if k != key}),
                False,
                kind + " missing " + key,
            )

    charter = records["staya-charter/1"]["body"]
    powers = records["staya-authority/1"]["body"]
    expect(check_charter(charter, powers, catalog), result("VALID"), "authority inventory")
    verify_linked_examples(records, cases["example_event"])
    for case in cases["structural"]:
        sample = deepcopy(records[case["type"]]["body"])
        sample.update(case["set"])
        expect(validator.is_valid(sample), False, case["id"])

    def authority(x):
        context = {"charter": deepcopy(charter), "powers": deepcopy(powers)}
        for path, replacement in x["changes"]:
            node = context
            for component in path[:-1]:
                node = node[component]
            key = path[-1]
            if node[key] == replacement:
                raise ValueError(f"ineffective change {path}")
            node[key] = replacement
        validator.validate(context["charter"])
        validator.validate(context["powers"])
        return check_charter(context["charter"], context["powers"], catalog)

    handlers = {
        **OPERATIONS,
        "authority": authority,
        "package": lambda x: package(x, records),
        "interval": lambda x: interval(x, records),
        "delivery": lambda x: delivery(x, records),
        "electorate": lambda x: electorate(x, records),
        "schedule": lambda x: schedule(x, records),
    }
    identifiers = set()
    coverage = set()
    rule_ids = {r["id"] for r in rules}
    mapped = set()
    for case in cases["cases"]:
        cid = case["id"]
        if cid in identifiers:
            raise ValueError(f"duplicate governance case {cid}")
        identifiers.add(cid)
        op = case["operation"]
        if not set(case["rules"]) <= rule_ids or not case["rules"]:
            raise ValueError(f"unknown rule in {cid}")
        mapped.update(case["rules"])
        base = cases["inputs"][case["base"]]
        data = {**deepcopy(base), **deepcopy(case.get("set", {}))}
        if set(data) != set(base):
            raise ValueError(f"unknown input in {cid}")
        original = compact(data)
        if op == "segments":
            for collection, kind in (("parts", "staya-continuity-package/1"), ("selections", "staya-fork/1")):
                for item in data[collection]:
                    expect(item["type"], kind, cid)
                    validator.validate(item)
        actual = handlers[op](data)
        expect(compact(actual), compact(case["expected"]), cid)
        expect(compact(data), original, cid + " mutated input")
        coverage.add((op, case["control"]))
    expect(coverage, {(op, kind) for op in handlers for kind in ("positive", "negative")}, "control coverage")
    governed = {key for key in rule_ids if key.split("-")[1] in ("GOV", "ROLL", "VOTE", "VOICE", "EXIT")}
    expect(governed - mapped, set(), "unmapped governance rule")
    print(
        f"Governance: {len(records)} record types, {len(cases['structural'])} structural refusals, "
        f"{len(cases['cases'])} decisions across {len(handlers)} operations."
    )


def verify_linked_examples(records, event):
    def body(name):
        return records[f"staya-{name}/1"]["body"]

    charter, powers, head = body("charter"), body("authority"), body("charter-head")
    policy = body("policy-index")
    expect(charter["policy_index"], digest(policy), "charter policy")
    for field in (policy.keys() & charter.keys()) - {"type", "previous"}:
        expect(policy[field], charter[field], field)
    expect(head["charter_id"], digest(charter), "current charter")
    expect(head["authority_id"], digest(powers), "current authority")
    founding = digest({k: head[k] for k in ("context", "charter_id", "authority_id")})
    expect(body("ratification")["candidate_id"], founding, "founding commitment")
    expect(head["ratification_id"], digest(body("ratification")), "founding approval")
    expect(body("approval")["candidate_id"], founding, "committed founding authority")
    candidate = body("candidate")
    motion = body("motion")
    expect(candidate["prior_head"], digest(head), "prior authority head")
    expect(motion["proposal"], digest(candidate), "proposed change")
    expect(motion["operation"], candidate["operation"], "action")
    expect(body("transition")["motion_id"], digest(motion), "motion")
    expect(body("transition")["result_id"], digest(body("result")), "result")
    expect(body("result")["roll_id"], digest(body("electorate")), "result electorate")
    expect(body("signed-ballot")["ballot"], body("ballot"), "ballot")
    expect(body("result")["poll_id"], body("ballot")["poll_id"], "poll binding")
    expect(body("member-directory")["pages"], [digest(body("member-page"))], "listed pages")
    expect(body("member-page")["rows"][0]["consent_id"], digest(body("acceptance")), "publication consent")
    expect(body("registry-restore")["backups"], [digest(body("registry-backup"))], "backup generation")
    expect(body("fork")["package"], digest(body("continuity-package")), "package")
    check_event(event)
    expect(body("publication-promise")["event_sha256"], digest(event), "publication bytes")
