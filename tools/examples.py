"""Bounded checks for the public Staya application fixtures."""
import base64
import hashlib
import json
import re
from copy import deepcopy
from pathlib import Path

from coincurve import PublicKeyXOnly


def expect(actual, expected, label):
    if actual != expected:
        raise ValueError(f"{label}: expected {expected!r}, received {actual!r}")


def project(fixture, case):
    sources = fixture["sources"]
    if "destinations" in case:
        targets = case["destinations"]
        if not targets:
            return "CHOOSE_DESTINATION"
        return {k: "ACCEPT" if sources[k]["writable"] else "REFUSE" for k in targets}
    selected = fixture["subscriptions"]
    if case["view"] != "combined":
        selected = [case["view"]]
    visible, missing = {}, []
    for scope in selected:
        if scope in case.get("offline", []):
            missing.append(scope)
            continue
        source = sources[scope]
        for event in source["events"]:
            if event in fixture["blocked"] or event in source["hidden"]:
                continue
            visible.setdefault(event, []).append(scope)
    expect(missing, case.get("missing", []), case["id"])
    return visible


def disclosure(case):
    if case["mode"] == "direct":
        if not case["consent"]:
            return "CONSENT_REQUIRED"
        if not case["matches"]:
            return "PROOF_MISMATCH"
        if not case.get("current", True):
            return "RECONFIRM"
        return "PRESENT"
    if case["mode"] != "delegated":
        raise ValueError("unsupported disclosure mode")
    if case.get("grant") != "active":
        return "AUTHORITY_REQUIRED"
    if case["section"] != case["scope"]:
        return "SCOPE_MISMATCH"
    if not case["from"] <= case["now"] < case["until"]:
        return "OUTSIDE_INTERVAL"
    return "READ"


def path_to_root(parents, start):
    path = []
    while start is not None:
        if start in path or len(path) > 8:
            return "INVALID"
        if start not in parents:
            return "INCOMPLETE"
        path.append(start)
        start = parents[start]
    return path


def sha(data):
    return hashlib.sha256(data).digest()


def compact(obj, sort=True):
    # This fixture uses ASCII property names and interoperable integers.
    return json.dumps(obj, sort_keys=sort, ensure_ascii=False, separators=(",", ":")).encode()


def merkle(ids):
    layer = [sha(b"\x00" + bytes.fromhex(item)) for item in sorted(ids)]
    if not layer:
        raise ValueError("empty archive")
    while len(layer) > 1:
        parents = [sha(b"\x01" + layer[i] + layer[i+1]) for i in range(0, len(layer)-1, 2)]
        if len(layer) % 2:
            parents.append(layer[-1])
        layer = parents
    return layer[0].hex()


def check_event(event):
    fields = [0] + [event[k] for k in ("pubkey", "created_at", "kind", "tags", "content")]
    digest = sha(compact(fields, False))
    expect(digest.hex(), event["id"], "event ID")
    verifier = PublicKeyXOnly(bytes.fromhex(event["pubkey"]))
    expect(verifier.verify(bytes.fromhex(event["sig"]), digest), True, "Nostr signature")


def archives(batches, validator):
    previous = None
    for seq, batch in enumerate(batches, 1):
        desc = batch["descriptor"]
        validator.validate(desc)
        expect(desc["seq"], seq, "archive sequence")
        expect(desc.get("previous_announcement_id"), previous, "archive parent")
        events = batch["events"]
        ids = [event["id"] for event in events]
        expect(ids, sorted(set(ids)), "unique ordered IDs")
        expect(len(ids), desc["event_count"], "archive count")
        for event in events:
            check_event(event)
        payload = b"".join(compact(event) + b"\n" for event in events)
        expect(len(payload), desc["archive_bytes"], "archive length")
        expect(sha(payload).hex(), desc["archive_sha256"], "archive bytes")
        expect(merkle(ids), desc["data_root"], "data root")
        notice = batch["announcement"]
        check_event(notice)
        expect(notice["kind"], 1, "notice kind")
        tags = [t for t in notice["tags"] if t[0] == "staya-archive"]
        expect(tags, [["staya-archive", "1", sha(compact(desc)).hex()]], "descriptor tag")
        if notice["id"] in ids:
            raise ValueError("announcement in data")
        previous = notice["id"]
        expect("534c53430101" + merkle(ids + [previous]), batch["slsc_payload_hex"], "SLSC")


def decode_tag(path):
    match = re.fullmatch(r"/p/([12])/nmc-main/([A-Za-z0-9_-]{91})(?:/([A-Za-z0-9_-]{22}))?", path)
    if not match or (match[1] == "2") != bool(match[3]):
        raise ValueError("invalid locator shape")
    raw = base64.urlsafe_b64decode(match[2] + "=")
    expect(base64.urlsafe_b64encode(raw).decode().rstrip("="), match[2], "locator encoding")
    if match[3]:
        instance = base64.urlsafe_b64decode(match[3] + "==")
        expect(base64.urlsafe_b64encode(instance).decode().rstrip("="), match[3], "tag instance")
    return (raw[:32].hex(), int.from_bytes(raw[32:36], "big"), raw[36:].hex(), match[3])


def run(root: Path, validators):
    def fixture(stem):
        return json.loads((root / "vectors" / f"{stem}.json").read_bytes())

    records = fixture("records")
    expect(sorted(x["schema"] for x in records), sorted(validators), "schema examples")
    for record in records:
        validator = validators[record["schema"]]
        validator.validate(record["valid"])
        expect(validator.is_valid(record["invalid"]), False, record["schema"] + " control")
    views = fixture("views")
    before = compact(views["sources"])
    for case in views["cases"]:
        expect(project(views, case), case["expected"], case["id"])
    expect(compact(views["sources"]), before, "projection must preserve source cursors")
    expect(views["subscriptions"], ["vake", "arabkir"], "retained set")
    for case in fixture("disclosures"):
        expect(disclosure(case), case["expected"], case["id"])
    org = fixture("organization")
    for case in org["paths"]:
        result = path_to_root(org["parents"] | case.get("change", {}), case["start"])
        expect(result, case["expected"], case["id"])
    for case in org["membership"]:
        roles = [] if case.get("ended") else sorted(set(case["issued"]) & set(case["accepted"]))
        expect(roles, case["expected"], case["id"])
    for case in org["partnerships"]:
        expect(case["asked"] in case["allowed"], case["expected"], case["id"])
    tag = fixture("collars")
    expect(len(tag["paths"]), 2, "locator versions")
    for version, path in enumerate(tag["paths"], 1):
        expected = (tag["txid"], tag["vout"], tag["actor_id"], tag["tag_id"] if version == 2 else None)
        expect(decode_tag(path), expected, "collar locator")
        # A truncated token or an unknown network must fail before lookup.
        for invalid in (path[:-1], path.replace("/nmc-main/", "/other/"), path + "?route=other"):
            try:
                decode_tag(invalid)
            except ValueError as exc:
                expect(str(exc), "invalid locator shape", "invalid tag")
            else:
                raise ValueError("invalid locator accepted")
    packs = fixture("archive")
    expect(len(packs), 2, "archive fixture length")
    archives(packs, validators["archive"])
    # These controls exercise two different commitments and the predecessor link.
    for key, reason in (("content", "event ID"), ("sig", "Nostr signature"), ("parent", "archive parent")):
        altered = deepcopy(packs)
        if key == "parent":
            altered[1]["descriptor"]["previous_announcement_id"] = "0" * 64
        elif key == "sig":
            altered[0]["events"][0]["sig"] = "0" * 128
        else:
            altered[0]["events"][0]["content"] += "!"
        try:
            archives(altered, validators["archive"])
        except ValueError as exc:
            if not str(exc).startswith(reason + ":"):
                raise
        else:
            raise ValueError(f"{key} control unexpectedly passed")
