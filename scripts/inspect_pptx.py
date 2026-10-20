#!/usr/bin/env python3
"""Read PPTX order, text, notes, layouts and media relationships without rendering."""
import argparse
import hashlib
import json
import posixpath
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

NS = {"p": "http://schemas.openxmlformats.org/presentationml/2006/main",
      "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}


def relationships(z, part):
    relpath = posixpath.join(posixpath.dirname(part), "_rels", posixpath.basename(part) + ".rels")
    if relpath not in z.namelist():
        return {}
    result = {}
    for rel in ET.fromstring(z.read(relpath)):
        external = rel.get("TargetMode") == "External"
        target = rel.get("Target", "")
        resolved = target if external else (
            target.lstrip("/") if target.startswith("/") else
            posixpath.normpath(posixpath.join(posixpath.dirname(part), target)))
        result[rel.get("Id")] = {"type": rel.get("Type", "").rsplit("/", 1)[-1],
                                 "target": resolved, "external": external}
    return result


def paragraphs(node):
    return [] if node is None else [
        "".join(t.text or "" for t in p.findall(".//a:t", NS))
        for p in node.findall(".//a:p", NS) if p.findall(".//a:t", NS)]


def inspect(path):
    path = Path(path).resolve()
    if path.suffix.lower() != ".pptx":
        raise ValueError("This inspector accepts .pptx only; convert .key with convert_keynote.py or export legacy .ppt first")
    with zipfile.ZipFile(path) as z:
        pres = ET.fromstring(z.read("ppt/presentation.xml"))
        if pres.tag != "{" + NS["p"] + "}presentation":
            raise ValueError("Unsupported OOXML namespace; convert to standard transitional PPTX first")
        size = pres.find("p:sldSz", NS)
        rels = relationships(z, "ppt/presentation.xml")
        pages = []
        for index, entry in enumerate(pres.findall("p:sldIdLst/p:sldId", NS), 1):
            part = rels[entry.get("{" + NS["r"] + "}id")]["target"]
            root = ET.fromstring(z.read(part))
            links = relationships(z, part)
            note_text = []
            for rel in links.values():
                if rel["type"] == "notesSlide" and not rel["external"]:
                    note = ET.fromstring(z.read(rel["target"]))
                    for shape in note.findall(".//p:sp", NS):
                        ph = shape.find("p:nvSpPr/p:nvPr/p:ph", NS)
                        if ph is None or ph.get("type") not in ("sldImg", "sldNum", "dt", "hdr", "ftr"):
                            note_text.extend(paragraphs(shape))
            pages.append({
                "order": index, "part": part, "hidden": root.get("show") in ("0", "false"),
                "texts": paragraphs(root), "notes": note_text,
                "native_text_shapes": sum(bool(s.findall(".//a:t", NS)) for s in root.findall(".//p:sp", NS)),
                "pictures": len(root.findall(".//p:pic", NS)),
                "connectors": len(root.findall(".//p:cxnSp", NS)),
                "relationships": list(links.values()),
            })
        themes = []
        for part in z.namelist():
            if part.startswith("ppt/theme/") and part.endswith(".xml"):
                theme = ET.fromstring(z.read(part))
                themes.append({"part": part, "fonts": sorted({n.get("typeface") for n in theme.iter()
                                                             if n.get("typeface")})})
        return {"source": str(path), "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                "width_emu": int(size.get("cx")) if size is not None else None,
                "height_emu": int(size.get("cy")) if size is not None else None,
                "slide_count": len(pages), "slides": pages, "themes": themes,
                "limitations": "No rendering, inherited layout resolution, complete chart/SmartArt semantics or playback validation."}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pptx")
    parser.add_argument("--output")
    args = parser.parse_args()
    try:
        result = inspect(args.pptx)
        text = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
        if args.output:
            dest = Path(args.output).resolve()
            if dest == Path(args.pptx).resolve():
                raise ValueError("Output cannot overwrite input PPTX")
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(text)
            print(f"{result['slide_count']} slides inspected: {dest}")
        else:
            print(text, end="")
    except (OSError, ValueError, KeyError, ET.ParseError, zipfile.BadZipFile) as error:
        parser.exit(1, f"{error}\n")
