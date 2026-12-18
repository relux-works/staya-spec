"""Check and compile the public Staya corpus. Run from an immutable checkout."""
import argparse
import hashlib
import html
import json
import re
import shutil
import subprocess
import zipfile
from pathlib import Path

from jsonschema import Draft202012Validator
from markdown_it import MarkdownIt

import examples
import governance
import streams


ROOT = Path(__file__).resolve().parents[1]
MD = MarkdownIt("commonmark", {"html": False}).enable("table")
RULE = re.compile(r"^\*\*(STY-[A-Z]+-[0-9]{3})\*\* (.+)$", re.M)
PUBLISH = ("spec", "schemas", "vectors", "registry", "api")
EXTRA = ("spec-config.json", "CONFORMANCE.md", "CHANGELOG.md", "DEPENDENCIES.md", "GOVERNANCE.md",
         "UNRESOLVED_QUESTIONS.md", "LICENSE.md")
STYLE = """
body{max-width:48rem;margin:3rem auto;padding:0 1.2rem;font:18px/1.62 Georgia,serif;color:#17353b}
h1,h2,h3,nav,th{font-family:system-ui,sans-serif;line-height:1.18}
h1{font-size:2rem;margin-top:2em;border-top:2px solid #087366;padding-top:.65em}
h2{font-size:1.4rem;margin-top:1.7em}a,code{color:#02635d}code{font-size:.85em;overflow-wrap:anywhere}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#eef5f2;padding:.75em}
td,th{overflow-wrap:anywhere}
table{width:100%;border-collapse:collapse;font:15px/1.45 system-ui,sans-serif}
td,th{text-align:left;vertical-align:top;padding:.6em;border:1px solid #becfcb}tr{break-inside:avoid}
th{background:#eaf3ed}nav{line-height:1.65}p strong:first-child{color:#00645b}
header>strong{display:block;font:700 1.85rem/1.2 system-ui,sans-serif;letter-spacing:-.04em}
header>p{color:#00645b;font:600 1rem system-ui,sans-serif}
nav ol{list-style:none;padding:0}
nav a{display:flex;align-items:baseline;gap:1em;padding:.33em 0;border-bottom:1px solid #e2ebe6;text-decoration:none}
nav a span{color:#566f69;font-variant-numeric:tabular-nums}
nav a:hover,nav a:focus-visible{text-decoration:underline}
@page{size:A4;margin:18mm 19mm 17mm;
  @top-left{content:"Staya   /   Protocol";font:600 8pt system-ui,sans-serif;color:#087366}
  @bottom-right{content:counter(page) "   /   " counter(pages);font:9pt system-ui,sans-serif;color:#00645b}}
@media print{body{font-size:10.6pt;margin:0;line-height:1.35}
header>strong{margin:9mm 0 3mm}nav{font-size:11pt;line-height:1.5}
nav a{display:block}nav a span{padding-right:1em}
nav a::after{content:target-counter(attr(href),page);float:right;font-variant-numeric:tabular-nums}
h1{break-before:page;margin:0 0 .65em;font-size:20pt}h2,h3{break-after:avoid;margin:1em 0 .46em}
h2{font-size:14pt}h3{font-size:12pt}p{orphans:3;widows:3}section p:last-child{break-inside:avoid}table{font-size:9pt}
td:first-child,th:first-child{min-width:24mm}a{text-decoration:none}footer{display:none}}
"""


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def json_bytes(data):
    return (json.dumps(data, ensure_ascii=True, indent=2, sort_keys=True) + "\n").encode()


def check():
    cfg = read("spec-config.json")
    if not re.fullmatch(r"\d+\.\d+\.\d+(?:-(?:draft|rc)\.\d+)?", cfg["version"]):
        raise ValueError("unsupported version")
    status = cfg["version"].split("-")[1].split(".")[0] if "-" in cfg["version"] else "stable"
    examples.expect(cfg["status"], status, "version channel")
    examples.expect(cfg["language"], "en", "edition")
    chapters, rules, seen = [], [], set()
    for chapter in cfg["chapters"]:
        ident = chapter["id"]
        if ident in seen or not set(chapter["requires"]) <= seen:
            raise ValueError(f"duplicate, cyclic or missing chapter dependency: {ident}")
        seen.add(ident)
        path = ROOT / chapter["file"]
        text = path.read_text(encoding="utf-8")
        if not text.startswith("# ") or not RULE.findall(text):
            raise ValueError(f"empty chapter: {path.name}")
        title = text.splitlines()[0][2:]
        chapters.append({**chapter, "title": title})
        for key, clause in RULE.findall(text):
            if not re.search(r"\b(MUST|SHOULD|MAY)\b", clause):
                raise ValueError(f"normative term missing: {key}")
            rules.append({"id": key, "chapter": ident, "text": clause})
    examples.expect(sorted(c["file"] for c in chapters),
                    sorted("spec/" + p.name for p in (ROOT / "spec").glob("*.md")), "chapter inventory")
    examples.expect(len(set(r["id"] for r in rules)), len(rules), "unique rule IDs")
    for role, members in cfg["classes"].items():
        if not members or not set(members) <= seen:
            raise ValueError(f"unknown chapter in class {role}")

    validators = {}
    for path in sorted((ROOT / "schemas").glob("*.schema.json")):
        doc = read(path)
        Draft202012Validator.check_schema(doc)
        validators[path.name.removesuffix(".schema.json")] = Draft202012Validator(doc)
    examples.run(ROOT, validators)
    governance.run(ROOT, validators["governance"], rules)
    api = read("api/openapi.json")
    examples.expect(api["info"]["version"], cfg["version"], "API version")
    methods = [{"method": verb.upper(), "path": route}
               for route, handlers in api["paths"].items() for verb in handlers]
    examples.expect(methods, read("registry/operations.json"), "operation registry")
    examples.expect(len(methods), 16, "operator surface")
    streams.run(ROOT, validators, api)
    for name in ("README.md", "AGENTS.md", *EXTRA, *(c["file"] for c in chapters), "vectors/README.md", "vectors/FIELD.md"):
        file = ROOT / name
        for url in re.findall(r"\]\(([^)]+)\)", file.read_text()):
            if not url.startswith(("https://", "#")) and not (file.parent / url.split("#")[0]).is_file():
                raise ValueError(f"missing local target in {name}: {url}")
    for directory in PUBLISH:
        for path in (ROOT / directory).rglob("*"):
            if path.is_symlink() or (path.is_file() and path.suffix not in {".md", ".json"}):
                raise ValueError(f"unsupported source path {path}")
    print(f'{cfg["version"]}: {len(chapters)} chapters, {len(rules)} rules, '
          f'{len(validators)} schemas, {len(methods)} operations. Application fixtures passed.')
    return cfg, chapters, rules


def build(out, revision, pdf):
    cfg, chapters, rules = check()
    if not re.fullmatch("[a-f0-9]{40}", revision):
        raise ValueError("provide the 40-hex input revision")
    out.mkdir(parents=True, exist_ok=True)
    if any(out.iterdir()):
        raise ValueError("use a fresh output directory")
    tag = "v" + cfg["version"]
    for name in EXTRA:
        shutil.copyfile(ROOT / name, out / name.lower())
    for directory in PUBLISH:
        shutil.copytree(ROOT / directory, out / directory)
    nav = "".join(f'<li><a href="#{c["id"]}"><span>{i:02}</span>{html.escape(c["title"])}</a></li>'
                  for i, c in enumerate(chapters))
    header = f'Staya Protocol · {tag}'
    rendered = [f'<header><strong>{header}</strong><p>English · {cfg["status"]}</p><nav><ol>{nav}</ol></nav></header>']
    parts = [f"# {header}\n\nEnglish · {cfg['status']}"]
    for chapter in chapters:
        raw = (out / chapter["file"]).read_text().strip()
        parts.append(raw)
        body = re.sub(r'<p><strong>(STY-[A-Z]+-[0-9]{3})</strong>',
                      r'<p id="\1"><strong>\1</strong>', MD.render(raw))
        rendered.append(f'<section id="{chapter["id"]}">{body}</section>')
    rendered.append('<footer><a href="conformance.md">Conformance</a> · '
                    '<a href="dependencies.md">Dependencies</a> · <a href="license.md">License</a></footer>')
    source = f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{header}</title><style>{STYLE}</style><body>{"".join(rendered)}</body></html>'
    (out / "spec.html").write_text(source, encoding="utf-8")
    (out / "spec.md").write_text("\n\n".join(parts) + "\n", encoding="utf-8")
    (out / "rules.ndjson").write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in rules))
    graph = {"version": cfg["version"], "chapters": chapters, "classes": cfg["classes"]}
    (out / "spec-graph.json").write_bytes(json_bytes(graph))
    shutil.copyfile(out / "api/openapi.json", out / "openapi.json")
    if pdf:
        subprocess.run(["weasyprint", str(out / "spec.html"), str(out / "spec.pdf")], check=True)
        if (out / "spec.pdf").stat().st_size < 10000:
            raise ValueError("unexpectedly small PDF")
    files = sorted(p for p in out.rglob("*") if p.is_file())
    bundle = out / f"staya-spec-{tag}.zip"
    with zipfile.ZipFile(bundle, "w") as z:
        for p in files:
            entry = zipfile.ZipInfo(p.relative_to(out).as_posix(), (1980, 1, 1, 0, 0, 0))
            entry.external_attr = 0o100644 << 16
            z.writestr(entry, p.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)
    types = {".md":"text/markdown", ".json":"application/json", ".html":"text/html",
             ".pdf":"application/pdf", ".zip":"application/zip", ".ndjson":"application/x-ndjson"}
    entries = []
    for p in files + [bundle]:
        mime = "application/schema+json" if p.name.endswith(".schema.json") else types[p.suffix]
        entries.append({"path": p.relative_to(out).as_posix(), "bytes": p.stat().st_size, "type": mime,
                        "sha256": hashlib.sha256(p.read_bytes()).hexdigest()})
    manifest = {"format": "staya-release/1", "version": cfg["version"], "status": cfg["status"],
                "language": cfg["language"], "revision": revision, "dependencies": cfg["dependencies"],
                "files": entries, "classes": cfg["classes"]}
    (out / "manifest.json").write_bytes(json_bytes(manifest))
    digest = hashlib.sha256((out / "manifest.json").read_bytes()).hexdigest()
    lines = [f'{e["sha256"]}  {e["path"]}\n' for e in entries] + [f"{digest}  manifest.json\n"]
    (out / "SHA256SUMS").write_text("".join(lines))
    print(f"manifest {digest}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["check", "build"])
    parser.add_argument("--out", type=Path)
    parser.add_argument("--revision", help="commit for a source export without .git")
    parser.add_argument("--pdf", action="store_true")
    args = parser.parse_args()
    if args.command == "check":
        check()
    else:
        if not args.out:
            parser.error("build requires --out")
        revision = args.revision or subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
        build(args.out.resolve(), revision, args.pdf)


if __name__ == "__main__":
    main()
