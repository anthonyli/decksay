#!/usr/bin/env python3
"""Exercise build integrity and PPTX extraction without opening a browser or office app."""
import json
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from urllib.parse import unquote, urlsplit
from build_html import build
from convert_keynote import validate_export
from init_project import init_project
from inspect_pptx import inspect
from test_keynote import KeynoteChecks


class SkillChecks(unittest.TestCase):
    def test_local_links_and_reachable_guides(self):
        root = Path(__file__).resolve().parents[1]
        entry = root / "SKILL.md"
        packaged = [root / name for name in ("references", "assets", "scripts")]
        pending, visited = {entry}, set()
        while pending:
            doc = pending.pop()
            visited.add(doc)
            # Inline Markdown links outside fenced examples and code spans.
            prose = re.sub(r"^```.*?^```[^\n]*|`[^`\n]+`", "", doc.read_text(), flags=re.M | re.S)
            for href in re.findall(r"\]\(([^\s)]+)", prose):
                link = urlsplit(href)
                if link.scheme or link.netloc or not link.path:
                    continue
                path = Path(unquote(link.path))
                target = (doc.parent / path).resolve()
                where = f"{doc.relative_to(root)} -> {href}"
                self.assertFalse(path.is_absolute(), where)
                self.assertTrue(target == entry or any(target.is_relative_to(d) for d in packaged), where)
                self.assertTrue(target.is_file(), where)
                if target.suffix == ".md" and target not in visited:
                    pending.add(target)
        missing = set((root / "references").rglob("*.md")) - visited
        self.assertFalse(missing, f"Unreachable from SKILL.md: {missing}")


class WorkflowChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.project = init_project(self.root / "deck", "中文 & 模板")
        self.manifest = self.project / "source/deck.json"

    def tearDown(self):
        self.temp.cleanup()

    def edit(self, callback):
        deck = json.loads(self.manifest.read_text())
        callback(deck)
        self.manifest.write_text(json.dumps(deck, ensure_ascii=False))

    def test_build_and_stale_output(self):
        script = str(Path(__file__).with_name("build_html.py"))
        subprocess.run([sys.executable, script, str(self.project)], check=True, capture_output=True)
        output = self.project / "dist/index.html"
        self.assertIn("中文 &amp; 模板", output.read_text())
        self.assertIn('href="#slide-opening"', output.read_text())
        subprocess.run([sys.executable, script, str(self.project), "--check"], check=True, capture_output=True)
        self.edit(lambda d: d["slides"].reverse())
        changed, _ = build(self.project)
        self.assertLess(changed.index('id="slide-closing"'), changed.index('id="slide-opening"'))
        self.assertNotEqual(output.read_text(), changed)
        self.assertNotEqual(subprocess.run([sys.executable, script, str(self.project), "--check"],
                                          capture_output=True).returncode, 0)

    def test_viewport_modes(self):
        def manifest():
            result, _ = build(self.project)
            return json.loads(re.search(r'<script id="deck-manifest"[^>]*>(.*?)</script>', result, re.S)[1])
        self.assertEqual(manifest()["viewport"], "responsive")
        self.edit(lambda d: d.pop("viewport"))
        self.assertEqual(manifest()["viewport"], "contain")
        self.edit(lambda d: d.update(viewport="stretch"))
        with self.assertRaisesRegex(ValueError, "viewport"):
            build(self.project)

    def test_missing_target_and_duplicate_ids(self):
        self.edit(lambda d: d["slides"].pop(0))
        with self.assertRaisesRegex(ValueError, "Unknown jump"):
            build(self.project)
        self.edit(lambda d: d["slides"].append(dict(d["slides"][0])))
        with self.assertRaisesRegex(ValueError, "duplicate"):
            build(self.project)

    def test_toolbar_free_generated_shell(self):
        result, warnings = build(self.project)
        self.assertEqual(warnings, [])
        # Validate the actual initialized + built DOM, including keyboard startup.
        output = self.root / "check.html"
        output.write_text(result)
        subprocess.run(["node", str(Path(__file__).with_name("test_runtime.cjs")), str(output)],
                       check=True, capture_output=True, text=True)
        # The DOM harness has no CSS layout engine: check the viewport and background contract here.
        viewport = re.search(r"#viewport\{([^}]+)\}", result)[1]
        self.assertRegex(viewport, r"(?:^|;)inset:0(?:;|$)")
        self.assertIn("background:var(--surround-background,var(--paper,#fff))", result)
        self.assertNotIn("#toolbar", result)
        self.assertNotIn("bottom:84px", result)

    def test_assets_notes_and_containment(self):
        image = self.project / "assets/example.svg"
        image.write_text('<svg xmlns="http://www.w3.org/2000/svg"/>')
        slide = self.project / "source/slides/opening.html"
        slide.write_text('<h1>中文</h1><img src="{{asset:assets/example.svg}}">')
        special = '备注 </script><script>alert("x")</script> & 中文'
        self.edit(lambda d: d["slides"][0].update(notes=special))
        result, warnings = build(self.project)
        self.assertIn("data:image/svg+xml;base64,", result)
        self.assertIn("\\u003c/script>", result)
        self.assertNotIn(special, result)
        self.assertEqual(warnings, [])
        slide.write_text('<img src="{{asset:../outside.png}}">')
        with self.assertRaisesRegex(ValueError, "leaves project"):
            build(self.project)
        slide.write_text('<img src="{{asset:assets/missing.png}}">')
        with self.assertRaises(FileNotFoundError):
            build(self.project)

    def test_invalid_shape_and_no_overwrite(self):
        with self.assertRaises(FileExistsError):
            init_project(self.project, "other")
        self.edit(lambda d: d.update(width=0))
        with self.assertRaisesRegex(ValueError, "positive"):
            build(self.project)

    def pptx_with_notes(self, note, decorated=False):
        pptx = self.root / "example.pptx"
        p = "http://schemas.openxmlformats.org/presentationml/2006/main"
        a = "http://schemas.openxmlformats.org/drawingml/2006/main"
        r = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
        relns = "http://schemas.openxmlformats.org/package/2006/relationships"
        def rels(items):
            return f'<Relationships xmlns="{relns}">' + "".join(
                f'<Relationship Id="{rid}" Type="{r}/{kind}" Target="{target}"/>'
                for rid, kind, target in items) + "</Relationships>"
        def shape(text, ph=""):
            run = f'<a:r><a:t>{text}</a:t></a:r>' if text else ""
            return f'<p:sp><p:nvSpPr><p:nvPr>{ph}</p:nvPr></p:nvSpPr><p:txBody><a:p>{run}</a:p></p:txBody></p:sp>'
        with zipfile.ZipFile(pptx, "w") as z:
            z.writestr("ppt/presentation.xml", f'<p:presentation xmlns:p="{p}" xmlns:r="{r}"><p:sldIdLst><p:sldId id="22" r:id="second"/><p:sldId id="11" r:id="first"/></p:sldIdLst><p:sldSz cx="12192000" cy="6858000"/></p:presentation>')
            z.writestr("ppt/_rels/presentation.xml.rels", rels([
                ("first", "slide", "slides/slide1.xml"), ("second", "slide", "/ppt/slides/slide2.xml")]))
            for i in (1, 2):
                z.writestr(f"ppt/slides/slide{i}.xml", f'<p:sld xmlns:p="{p}" xmlns:a="{a}" show="{i-1}"><p:cSld><p:spTree>{shape(f"Page {i}")}</p:spTree></p:cSld></p:sld>')
            z.writestr("ppt/slides/_rels/slide2.xml.rels", rels([("note", "notesSlide", "../notesSlides/notesSlide2.xml")]))
            body = shape(note, '<p:ph type="body"/>') if note is not None else ""
            label = shape("Workshop handout") if decorated else ""
            number = shape("99", '<p:ph type="sldNum"/>')
            z.writestr("ppt/notesSlides/notesSlide2.xml", f'<p:notes xmlns:p="{p}" xmlns:a="{a}"><p:cSld><p:spTree>{body}{label}{number}</p:spTree></p:cSld></p:notes>')
        return pptx

    def test_pptx_order_notes_and_hidden_slides(self):
        audit = inspect(self.pptx_with_notes("讲述备注"))
        self.assertEqual(audit["slide_count"], 2)
        self.assertEqual(audit["slides"][0]["texts"], ["Page 2"])
        self.assertEqual(audit["slides"][0]["notes"], ["讲述备注"])
        self.assertFalse(audit["slides"][0]["hidden"])
        self.assertTrue(audit["slides"][1]["hidden"])

    def test_decorative_text_does_not_count_as_speaker_notes(self):
        for body, expected in (("Speaker cue", ["Speaker cue"]), ("", []), (None, [])):
            with self.subTest(body=body):
                pptx = self.pptx_with_notes(body, decorated=True)
                _, audit, warnings = validate_export(pptx, "2\t1\t1")
                self.assertEqual(audit["slides"][0]["notes"], expected)
                if expected:
                    self.assertEqual(warnings, [])
                else:
                    self.assertEqual(len(warnings), 1)
                    self.assertRegex(warnings[0], r"Notes need review: .*PPTX has 0")


if __name__ == "__main__":
    unittest.main(verbosity=2)
