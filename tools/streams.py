"""Portable examples over signed public notes and synthetic operator observations."""
import json
from copy import deepcopy
from hashlib import sha256

from examples import check_event, compact, expect


def scope_id(assignment):
    pair = {k: assignment[k] for k in ("community", "room")}
    return sha256(compact(pair)).hexdigest()


def order(item):
    event = item["event"]
    return -event["created_at"], event["id"]


def check_directory(directory, validator, now, fixture_mode):
    if not validator.is_valid(directory):
        return "BAD_DIRECTORY"
    if not fixture_mode or directory["observation"]["assurance"] != "fixture":
        # This runner has no live SealLink trust input.
        return "UNSUPPORTED"
    if not current(directory, now):
        return "SOURCE_UNAVAILABLE"
    seen = set()
    for entry in directory["entries"]:
        a = entry["assignment"]
        if scope_id(a) != a["scope"] or a["scope"] in seen:
            return "BAD_SCOPE"
        seen.add(a["scope"])
    return "OK"


def current(doc, now):
    obs = doc["observation"]
    return obs["observed_at"] <= now < obs["valid_until"]


def resume(saved, request):
    """Model the operator's lookup after matching a known opaque cursor."""
    for field, code in (("revision", "ASSIGNMENT_CHANGED"), ("policy_sha256", "POLICY_CHANGED")):
        if request[field] != saved[field]:
            return code
    return "OK" if saved == request else "CURSOR_STALE"


def accept(page, directory, state, validator, now, limit=100):
    """Only the final update mutates the accepted page history."""
    if not validator.is_valid(page) or len(page["items"]) > limit:
        return "BAD_PAGE"
    a = directory["entries"][0]["assignment"]
    if any(page[k] != directory[k] for k in ("genesis", "network")):
        return "WRONG_CHAIN"
    if page["observation"] != directory["observation"] or not current(page, now):
        return "SOURCE_UNAVAILABLE"
    if any(page[k] != a[k] for k in ("scope", "operator", "revision")):
        return "ASSIGNMENT_CHANGED"
    if page["policy_sha256"] != a["policy_sha256"]:
        return "POLICY_CHANGED"
    if state and (page["snapshot"] != state["snapshot"] or not state["cursor"]):
        return "CURSOR_STALE"
    cursor = page.get("next_cursor")
    if cursor and (not page["items"] or cursor in state.get("seen", [])):
        return "BAD_CURSOR"
    prior = state.get("last")
    ids = list(state.get("ids", []))
    for item in page["items"]:
        event, origin = item["event"], item["origin_scope"]
        if origin not in [a["scope"], *a["mirror_origins"]]:
            return "MIRROR_DENIED"
        if [t for t in event["tags"] if t[0] == "staya-scope"] != [["staya-scope", "1", origin]]:
            return "BAD_ORIGIN"
        if [t for t in event["tags"] if t[0] == "staya-audience"] != [["staya-audience", "1", "public"]]:
            return "ACCESS_DENIED"
        try:
            check_event(event)
        except ValueError:
            return "BAD_EVENT"
        if event["id"] in ids or (prior and order(item) <= prior):
            return "BAD_ORDER"
        ids.append(event["id"])
        prior = order(item)
    state.update(snapshot=page["snapshot"], cursor=cursor, last=prior, ids=ids,
                 seen=state.get("seen", []) + ([cursor] if cursor else []))
    return "OK"


def run(root, validators, api):
    fixture = json.loads((root / "vectors/streams.json").read_bytes())
    directories, pages, now = fixture["directories"], fixture["pages"], fixture["clock"]
    expect(fixture["profile"], "staya-public-stream/1", "profile")
    # The standalone and embedded schemas must describe exactly the same bytes.
    for name in ("bootstrap", "stream-page", "stream-error"):
        shape = json.loads((root / f"schemas/{name}.schema.json").read_bytes())
        shape.pop("$schema")
        shape.pop("$id")
        expect(api["components"]["schemas"][name], shape, "embedded " + name)
    for path, name in [("/bootstrap", "bootstrap"), ("/streams/{scope}", "stream-page")]:
        route = api["paths"][path]["get"]
        resp = route["responses"]
        schema = lambda code: resp[code]["content"]["application/json"]["schema"]
        expect(schema("200")["$ref"], "#/components/schemas/" + name, path)
        for code in set(resp) - {"200"}:
            expect(schema(code)["$ref"], "#/components/schemas/stream-error", code)
        if name == "stream-page":
            expect({p["name"] for p in route["parameters"] if p["required"]},
                   {"scope", "revision", "policy_sha256", "audience"}, "required selectors")
            expect(set(resp), {"200", "400", "403", "404", "409", "503"}, "page responses")
            expect(set(schema("409")["properties"]["code"]["enum"]),
                   {"CURSOR_STALE", "ASSIGNMENT_CHANGED", "POLICY_CHANGED"}, "resume reasons")

    assignment = lambda key: directories[key]["entries"][0]["assignment"]
    directory = lambda d, mode=True: check_directory(d, validators["bootstrap"], now, mode)
    for doc in directories.values():
        expect(directory(doc), "OK", "fixture directory")
        expect(directory(doc, False), "UNSUPPORTED", "never promote fixture trust")
        expect(directory({**doc, "entries": doc["entries"] * 2}), "BAD_SCOPE", "duplicate")
    expect(assignment("am")["room"], assignment("ge")["room"], "same local slug")
    expect(assignment("am")["scope"] != assignment("ge")["scope"], True, "independent rooms")
    # A continuation belongs to one authenticated context. A caller cannot
    # reuse it after changing account, audience, assignment or snapshot.
    binding = {**assignment("ge"), "account": "reader-a", "audience": "public",
               "network": directories["ge"]["network"], "genesis": directories["ge"]["genesis"],
               "order": "time-id", "snapshot": pages["ge_first"]["snapshot"], "offset": 1}
    expect(resume(binding, binding.copy()), "OK", "same cursor context")
    for field, replacement in [("account", "reader-b"), ("audience", "members"),
                               ("operator", assignment("am")["operator"]), ("offset", 2),
                               ("scope", assignment("am")["scope"]), ("order", "rank"),
                               ("snapshot", pages["ge_refresh"]["snapshot"])]:
        expect(resume(binding, {**binding, field: replacement}), "CURSOR_STALE", field)
    expect(resume(binding, {**binding, "revision": 4}), "ASSIGNMENT_CHANGED", "cutover")
    expect(resume(binding, {**binding, "policy_sha256": "0"*64}), "POLICY_CHANGED", "new policy")
    changed = deepcopy(directories["am"])
    changed["entries"][0]["assignment"]["community"] = assignment("ge")["community"]
    expect(directory(changed), "BAD_SCOPE", "actor substitution")

    sources = {assignment(k)["scope"]: k for k in directories}
    page_schema = validators["stream-page"]
    # Projection filters individual copies before collapsing IDs. Neither hidden
    # copies nor a failed source may erase a visible copy from a second operator.
    for case in fixture["cases"]:
        visible, copies, states = {}, {}, {}
        for name in case["pages"]:
            page = pages[name]
            key = sources[page["scope"]]
            result = accept(page, directories[key], states.setdefault(key, {}), page_schema, now)
            expect(result, "OK", name)
            for item in page["items"]:
                ident = item["event"]["id"]
                if ident in case.get("blocked", []) or ident in case.get("hide", {}).get(key, []):
                    continue
                visible[ident] = item
                copies.setdefault(ident, set()).add(key)
        expect(sorted(visible, key=lambda ident: order(visible[ident])), case["expected"], case["id"])
        for ident, wanted in case.get("copies", {}).items():
            expect(sorted(copies[ident]), wanted, case["id"])
        if case["id"] == "offline":
            expect(sorted(set(directories) - set(states)), case["missing"], "reported gap")

    # Reject incorrect continuations without advancing a valid first page.
    ge, am = directories["ge"], directories["am"]
    first, second = pages["ge_first"], pages["ge_next"]
    state = {}
    expect(accept(first, ge, state, page_schema, now, 1), "OK", "first")
    before = deepcopy(state)
    for field, value, code in [
        ("snapshot", "0" * 64, "CURSOR_STALE"), ("genesis", "0" * 64, "WRONG_CHAIN"),
        ("operator", assignment("am")["operator"], "ASSIGNMENT_CHANGED"),
        ("revision", 99, "ASSIGNMENT_CHANGED"), ("policy_sha256", "0" * 64, "POLICY_CHANGED"),
        ("next_cursor", first["next_cursor"], "BAD_CURSOR"), ("items", first["items"], "BAD_ORDER")
    ]:
        expect(accept({**second, field: value}, ge, state, page_schema, now), code, field)
        expect(state, before, "preserve cursor")
    expect(accept(second, ge, state, page_schema, ge["observation"]["valid_until"]),
           "SOURCE_UNAVAILABLE", "exclusive expiry")
    expect(state, before, "expiry preserves state")
    expect(accept(second, ge, state, page_schema, now), "OK", "resume")
    # A signed restricted event remains ineligible for a public page.
    check_event(fixture["excluded"]["event"])
    bad = deepcopy(pages["am_first"])
    bad["items"][-1]["event"]["sig"] = "0" * 128
    hidden = {**pages["am_first"], "items": [fixture["excluded"]]}
    foreign = {**first, "items": [fixture["excluded"]]}
    for page, doc, code in [(bad, am, "BAD_EVENT"), (hidden, am, "ACCESS_DENIED"),
                            (foreign, ge, "MIRROR_DENIED")]:
        empty = {}
        expect(accept(page, doc, empty, page_schema, now), code, "atomic page refusal")
        expect(empty, {}, "partial page never committed")

    # Only a reconciled absence permits another delivery of the same signed ID.
    retry = fixture["retry"]
    for key in retry["destinations"]:
        expect(retry["events"][key] in {i["event"]["id"] for i in pages[key+"_first"]["items"]
                                       if i["origin_scope"] == assignment(key)["scope"]}, True, key)
    expect([k for k in retry["destinations"] if retry["first"][k] == "unknown"
            and retry["reconciled"][k] == "absent"], retry["expected_retry"], "per-destination retry")
