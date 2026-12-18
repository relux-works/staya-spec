"""Synthetic 10,000-seat election and public history import, offline and without long-lived keys.

Enrollment, independent reviewers, application authorizations and the chain are observations.
Only the election ballots and the Nostr notes use real signatures here.
"""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from coincurve import PrivateKey
from jsonschema import Draft202012Validator

import governance as gov
from examples import check_event, compact, expect
from streams import scope_id

ROOT = Path(__file__).resolve().parents[1]
N = 10_000
SUPPORT = 7_000
ROLL_ROOT = "6596b98ef776fe0e8d1e5bc0b7be5ddc99bee08e8cfdbeda432d788bd123cb33"
EVENT_SET = "ba4441b310b0fd72f6ca010e09094e023f59631e6b29b932f7ead34383f0148e"
POLL_RECEIPTS = {
    1: "e4af8fb0890ad822ec9ba2061d8eac1294035a247f797e5eb35c97ed309f908d",
    2: "e6b304480cc2fa3791e651fbdf7b80b418faeb18d800b60aeb6013da7b3b7279",
}


def fixture_key(index):
    # Public deterministic test scalars. Never use these for any real account.
    return PrivateKey.from_int(index + 1)


def sign(key, hex_id):
    return key.sign_schnorr(bytes.fromhex(hex_id), aux_randomness=bytes(32)).hex()


def public(key):
    return key.public_key.format()[1:].hex()


def roll_for(records, validator):
    motion = records["staya-motion/1"]
    template = records["staya-electorate/1"]["body"]
    snapshot = motion["body"]["snapshot"]["height"]
    seats, indices = [], {}
    end_period = (snapshot + 1) // 4320
    for i in range(N):
        slot = gov.digest(["example-local-slot", i])
        indices[slot] = i
        seats.append(
            {
                "slot": slot,
                "key": public(fixture_key(i)),
                "credential": gov.digest(["enrollment", i]),
                "joined_height": snapshot - (12960 if i < SUPPORT else 157680),
                "credited_periods": [] if i < SUPPORT else list(range(end_period - 8, end_period)),
                "weight": 100 if i < SUPPORT else 200,
                "source": gov.digest(["admission", i]),
            }
        )
    seats.sort(key=lambda row: row["slot"])
    pages = []
    for start in range(0, N, 256):
        page = {
            **records["staya-electorate-page/1"]["body"],
            "number": len(pages),
            "seats": seats[start : start + 256],
        }
        validator.validate(page)
        pages.append(page)
    ids = [gov.digest(p) for p in pages]
    roll = {
        **template,
        "roll_root": gov.digest(ids),
        "eligible": N,
        "total_weight": 1_300_000,
        "audit": gov.digest(["example-roll-audit", ids]),
        "key_registry": gov.digest([r["key"] for r in seats]),
    }
    validator.validate(roll)
    expect(roll["roll_root"], ROLL_ROOT, "pinned electorate")
    check = dict(
        evidence="auditor",
        completeness=True,
        seats=seats,
        pages=ids,
        source=roll["source_head"],
        motion=motion["id"],
    )
    expect(
        gov.audit_roll(check, motion["body"], roll, pages),
        gov.result("VERIFIED", seats=N, weight=1_300_000),
        "roll",
    )
    # Removing a page or repeating a slot across a page boundary cannot lower the denominator.
    expect(gov.audit_roll(check, motion["body"], roll, pages[1:]), gov.result("DISPUTED"), "missing page")
    aliases = seats[:-1] + [{**seats[-1], "slot": seats[0]["slot"]}]
    expect(
        gov.audit_roll({**check, "seats": aliases}, motion["body"], roll, pages),
        gov.result("DUPLICATE_SEAT"),
        "alias",
    )
    print(f"Electorate: {len(seats)} seats, {len(pages)} pages, root {roll['roll_root']}")
    return roll, seats, indices


def poll(records, data, roll, seats, indices, number, prior):
    motion = records["staya-motion/1"]["body"]
    timing = data["inputs"]["schedule"]
    opening = motion["opens"] if number == 1 else motion["closes"] + 4320
    closing = opening + motion["closes"] - motion["opens"]
    schedule = dict(
        timing,
        round=number,
        opens=opening,
        closes=closing,
        ratified=closing,
        prior_reconfirm=prior == "RECONFIRM",
    )
    expect(
        gov.schedule(schedule, records), gov.result("SCHEDULED", activate_after=closing + 4320), "cooldown"
    )
    domain = dict(
        context=roll["context"], motion_id=roll["motion_id"], roll_id=gov.digest(roll), round=number
    )
    poll_id = gov.digest(domain)
    signed = data["inputs"]["ballot"]["signed"]
    receipts, counted, closing_rows = {}, Counter(), []
    for seat in seats:
        i = indices[seat["slot"]]
        one_use = gov.digest(dict(poll_id=poll_id, chamber="members", slot=seat["slot"]))
        ballot = dict(
            signed["ballot"],
            **domain,
            poll_id=poll_id,
            one_use=one_use,
            eligibility=seat["credential"],
            key=seat["key"],
            choice="yes" if i < SUPPORT else "no",
        )
        ballot_id = gov.digest(ballot)
        envelope = dict(signed, ballot=ballot, signature=sign(fixture_key(i), ballot_id))
        request = dict(
            data["inputs"]["ballot"],
            signed=envelope,
            key=seat["key"],
            eligibility=seat["credential"],
            poll=poll_id,
            slot=seat["slot"],
            existing=receipts.get(one_use, ""),
            open=opening,
            close=closing,
            height=opening,
            proposal=motion["proposal"],
        )
        expect(gov.vote(request), gov.result("ACCEPTED", "spent-and-receipt"), "admission")
        receipts[one_use] = ballot_id
        closing_rows.append((one_use, ballot_id))
        counted[(seat["weight"], ballot["choice"])] += 1

    # Re-delivery after closure is idempotent. A signed competing choice cannot consume the slot again.
    retry = dict(request, height=closing, existing=receipts[one_use])
    expect(gov.vote(retry), gov.result("REPLAY"), "repeat through another relay")
    other = dict(ballot, choice="no" if ballot["choice"] == "yes" else "yes")
    alternate = dict(envelope, ballot=other, signature=sign(fixture_key(i), gov.digest(other)))
    expect(gov.vote(dict(retry, signed=alternate)), gov.result("BALLOT_CONFLICT"), "second signature")
    expect(len(receipts), N, "distinct spent slots")
    expect(gov.digest(receipts), POLL_RECEIPTS[number], "pinned receipts")

    def reconciled(rows):
        return len(rows) == len(receipts) and dict(rows) == receipts

    projection = dict(
        data["inputs"]["tally"],
        rows=[[count, w, v] for (w, v), count in sorted(counted.items())],
        round=number,
        prior_reconfirm=prior == "RECONFIRM",
        eligible=roll["eligible"],
        weight=roll["total_weight"],
        ballots_bound=reconciled(closing_rows),
    )
    expected = "RECONFIRM" if number == 1 else "RATIFIED"
    expect(gov.tally(projection), gov.result(expected, heads=SUPPORT, weight=700000), "two counts")
    # The promised closing log includes all accepted ballots. A withheld receipt suspends a result.
    for rows in (closing_rows[1:], [closing_rows[-1], *closing_rows[1:]]):
        incomplete = dict(projection, ballots_bound=reconciled(rows))
        expect(gov.tally(incomplete), gov.result("ELECTION_HELD"), "missing or substituted ballot")
    print(f"Poll {number}: {len(receipts)} verified ballots, {expected}, receipts {gov.digest(receipts)}")
    return expected, receipts.keys()


def history(data, validator):
    # Original author keys are separate from election keys. A second public copy may carry the same event.
    records = data["records"]
    template = records["staya-continuity-package/1"]["body"]
    successor = records["staya-fork/1"]["body"]
    scope = scope_id({"community": template["context"]["actor_id"], "room": "general"})
    expect(scope, template["streams"][0]["scope"], "original public assignment")
    copies = [{}, {}]
    for i in range(N):
        key = fixture_key(N + i)
        tags = [
            ["staya-scope", "1", scope],
            ["staya-audience", "1", "public"],
            ["staya-retain", "1", "archive"],
        ]
        note = dict(content=f"Example {i}", pubkey=public(key), kind=1, created_at=1760000000 + i, tags=tags)
        preimage = [0, note["pubkey"], note["created_at"], 1, tags, note["content"]]
        note["id"] = sha256(compact(preimage, False)).hexdigest()
        note["sig"] = sign(key, note["id"])
        blob = compact(note)
        address = sha256(blob).hexdigest()
        copies[i % 2][address] = blob
        if i % 10 == 0:
            copies[1][address] = blob
    files = copies[0] | copies[1]
    expect(len(files), N, "distinct signed originals")
    expect(sum(map(len, copies)), 11_000, "overlapping archive sources")
    expect(copies[1] | copies[0], files, "independent import order")
    ids, descriptors = [], []
    for address in sorted(files):
        raw = files[address]
        note = json.loads(raw)
        check_event(note)
        expect(gov.digest(note), address, "envelope hash")
        ids.append(note["id"])
        descriptors.append(
            dict(template["files"][0], sha256=address, path="objects/" + address, bytes=len(raw))
        )
    expect(len(set(ids)), N, "unique event IDs")
    fingerprint = sha256(b"".join(bytes.fromhex(i) for i in sorted(ids))).hexdigest()
    expect(fingerprint, EVENT_SET, "pinned public history")
    ranges = [dict(template["streams"][0], count=N, last=N, set_sha256=fingerprint)]
    parts, selections = [], []
    count = (N + 511) // 512
    for start in range(0, N, 512):
        page = dict(
            template,
            streams=ranges,
            files=descriptors[start : start + 512],
            part=len(parts) + 1,
            total_parts=count,
        )
        if parts:
            page["previous_part"] = gov.digest(parts[-1])
        validator.validate(page)
        parts.append(page)
    terminal = gov.digest(parts[-1])
    for part in parts:
        # Independent admission is separate from preservation. Omit one file per part by local choice.
        include = [item["sha256"] for item in part["files"]]
        summary = dict(
            successor,
            imported=include[:-1],
            excluded=include[-1:],
            package=terminal,
            part=part["part"],
            total_parts=count,
        )
        if selections:
            summary["previous_part"] = gov.digest(selections[-1])
        validator.validate(summary)
        selections.append(summary)
    check = dict(
        source=template["context"],
        target=successor["context"],
        parts=parts,
        selections=selections,
        package_id=terminal,
        fork_id=gov.digest(selections[-1]),
    )
    expect(
        gov.segments(check), gov.result("VERIFIED", parts=20, imported=9980, excluded=20), "file accounting"
    )
    expect(gov.segments(dict(check, parts=parts[:9] + parts[10:])), gov.result("HISTORY_GAP"), "lost middle")
    swapped = [*selections[:-1], dict(selections[-1], previous_part=gov.digest(selections[0]))]
    expect(gov.segments(dict(check, selections=swapped)), gov.result("DISPUTED"), "wrong parent")
    # A supporter is never an automatic member, even with the source electorate already authenticated.
    excluded = {page["excluded"][0] for page in selections}
    restored = [
        [scope, event, item["sha256"]]
        for event, item in zip(ids, descriptors, strict=True)
        if item["sha256"] not in excluded
    ]
    new = dict(data["inputs"]["fork"], public=restored, applications=[])
    expect(
        gov.fork(new),
        gov.result("INDEPENDENT", "new-head", members=0, events=9980, origins=9980, mandate="verified"),
        "independent formation",
    )
    expect(gov.fork(dict(new, inherited=["grant"])), gov.result("AUTHORITY_LEAK"), "inherited authority")
    print(
        f"History: {len(files)} verified notes, {count} parts, 9980 included, 20 excluded, zero members, set {fingerprint}"
    )


def main():
    data = json.loads((ROOT / "vectors/governance.json").read_text())
    validator = Draft202012Validator(json.loads((ROOT / "schemas/governance.schema.json").read_text()))
    records = data["records"]
    roll, seats, indices = roll_for(records, validator)
    first, spent = poll(records, data, roll, seats, indices, 1, None)
    _, second = poll(records, data, roll, seats, indices, 2, first)
    expect(len(spent & second), 0, "new one-use scope")
    history(data, validator)


if __name__ == "__main__":
    main()
