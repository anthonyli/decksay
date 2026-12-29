#!/usr/bin/env python3
"""Build standalone presentation HTML from an explicit manifest and local sources."""
import argparse
import base64
import html
import json
import math
import mimetypes
import re
from pathlib import Path

TOKEN = re.compile(r"\{\{(asset|jump):([^{}]+)\}\}")


def contained(root, name):
    path = (root / name).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError(f"Path leaves project: {name}")
    return path


def build(project):
    project = Path(project).resolve()
    source = project / "source"
    deck = json.loads((source / "deck.json").read_text(encoding="utf-8"))
    slides = deck.get("slides")
    if not isinstance(slides, list) or not slides:
        raise ValueError("slides must be a non-empty list")
    if not isinstance(deck.get("title"), str):
        raise ValueError("title must be a string")
    for dimension in ("width", "height"):
        value = deck.get(dimension)
        if type(value) not in (int, float) or not math.isfinite(value) or value <= 0:
            raise ValueError(f"{dimension} must be a finite positive number")
    viewport = deck.get("viewport", "contain")
    if viewport not in ("contain", "responsive"):
        raise ValueError("viewport must be contain or responsive")
    ids = []
    for slide in slides:
        sid = slide.get("id", "")
        if not isinstance(sid, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", sid) or sid in ids:
            raise ValueError(f"Invalid or duplicate slide ID: {sid}")
        ids.append(sid)
        if not isinstance(slide.get("title"), str) or not isinstance(slide.get("file"), str):
            raise ValueError(f"{sid}: title and file must be strings")
        if not isinstance(slide.get("notes", ""), str):
            raise ValueError(f"{sid}: notes must be a string")
        cues = slide.get("cues", [])
        if not isinstance(cues, list) or not all(isinstance(c, str) and c.strip() for c in cues):
            raise ValueError(f"{sid}: cues must be an array of non-empty strings")

    def substitute(match):
        kind, value = match.groups()
        if kind == "jump":
            if value not in ids:
                raise ValueError(f"Unknown jump target: {value}")
            return f"#slide-{value}"
        path = contained(project, value)
        data = base64.b64encode(path.read_bytes()).decode("ascii")
        mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        return f"data:{mime};base64,{data}"

    sections, manifest = [], []
    for i, slide in enumerate(slides):
        body = TOKEN.sub(substitute, contained(source, slide["file"]).read_text(encoding="utf-8"))
        active = "" if i == 0 else ' hidden inert aria-hidden="true"'
        sections.append(
            f'<section class="slide" id="slide-{slide["id"]}" data-slide-id="{slide["id"]}"{active}>'
            + body + "</section>")
        manifest.append({k: slide.get(k, [] if k == "cues" else "") for k in ("id", "title", "notes", "cues")})
    theme = TOKEN.sub(substitute, (source / "theme.css").read_text(encoding="utf-8"))
    runtime = (source / "runtime.js").read_text(encoding="utf-8")
    if re.search(r"</script", runtime, re.I):
        raise ValueError("runtime.js contains a closing script tag")
    if re.search(r"</style", theme, re.I):
        raise ValueError("theme.css contains a closing style tag")
    payload = json.dumps({"title": deck["title"], "width": deck["width"], "height": deck["height"],
                          "viewport": viewport, "slides": manifest}, ensure_ascii=False).replace("<", "\\u003c")
    replacements = {
        "TITLE": html.escape(deck["title"]), "WIDTH": str(deck["width"]),
        "HEIGHT": str(deck["height"]), "SLIDES": "\n".join(sections),
        "THEME": theme, "MANIFEST": payload, "RUNTIME": runtime,
    }
    shell = (source / "shell.html").read_text(encoding="utf-8")
    for token in replacements:
        if f"{{{{{token}}}}}" not in shell:
            raise ValueError(f"shell.html missing token: {token}")
    result = re.sub(r"\{\{([A-Z]+)\}\}", lambda m: replacements[m[1]], shell)
    if re.search(r"\{\{(?:asset|jump):", result):
        raise ValueError("Unresolved asset/jump token")
    references = re.findall(r'(?:src|poster)\s*=\s*["\']([^"\']+)', result, re.I)
    references += re.findall(r'url\(\s*["\']?([^)"\']+)', theme, re.I)
    warnings = sorted({s for s in references if not s.startswith(("data:", "#"))})
    return result, warnings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project")
    parser.add_argument("--output", help="Default: PROJECT/dist/index.html")
    parser.add_argument("--check", action="store_true", help="Compare without writing")
    args = parser.parse_args()
    try:
        result, warnings = build(args.project)
        output = Path(args.output).resolve() if args.output else Path(args.project).resolve() / "dist/index.html"
        if args.check:
            if not output.exists() or output.read_text(encoding="utf-8") != result:
                raise ValueError(f"Output is missing or stale: {output}")
            print(f"PASS: source and output match: {output}")
        else:
            project = Path(args.project).resolve()
            if output.is_relative_to(project / "source") or output.is_relative_to(project / "assets"):
                raise ValueError("Output must not overwrite source or assets")
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(result, encoding="utf-8")
            print(f"Built: {output}")
        if warnings:
            print("Review non-inlined resources: " + ", ".join(warnings))
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
