#!/usr/bin/env python3
"""Keynote adapter tests with a simulated native exporter; never launch Keynote."""
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

import convert_keynote as adapter


def pptx_fixture(path, hidden=False):
    p = "http://schemas.openxmlformats.org/presentationml/2006/main"
    a = "http://schemas.openxmlformats.org/drawingml/2006/main"
    r = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("ppt/presentation.xml", f'<p:presentation xmlns:p="{p}" xmlns:r="{r}">'
                   '<p:sldIdLst><p:sldId id="1" r:id="s1"/></p:sldIdLst>'
                   '<p:sldSz cx="12192000" cy="6858000"/></p:presentation>')
        z.writestr("ppt/_rels/presentation.xml.rels",
                   f'<Relationships><Relationship Id="s1" Type="{r}/slide" Target="slides/slide1.xml"/></Relationships>')
        z.writestr("ppt/slides/slide1.xml", f'<p:sld xmlns:p="{p}" xmlns:a="{a}" show="{0 if hidden else 1}">'
                   '<p:cSld><p:spTree><p:sp><p:txBody><a:p><a:r><a:t>原稿文字</a:t></a:r></a:p>'
                   '</p:txBody></p:sp></p:spTree></p:cSld></p:sld>')


class KeynoteChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.source = self.root / '中文 "\' $literal.key'
        self.source.write_bytes(b"simulated native file")
        self.output = self.root / "converted.pptx"

    def tearDown(self):
        self.temp.cleanup()

    def prepared(self):
        return patch.object(adapter, "preflight", return_value=(self.source, self.output, "/usr/bin/osascript"))

    def exporter(self, args, **kwargs):
        self.assertEqual(args[0], "/usr/bin/osascript")
        self.assertEqual(args[1], str(adapter.SCRIPT))
        self.assertNotIn("shell", kwargs)
        copied = Path(args[2])
        self.assertNotEqual(copied, self.source)
        self.assertEqual(copied.read_bytes(), self.source.read_bytes())
        pptx_fixture(args[3])
        return subprocess.CompletedProcess(args, 0, "1\t0\t0\n", "")

    def test_copy_export_inspect_and_cleanup(self):
        with self.prepared(), patch.object(adapter.subprocess, "run", side_effect=self.exporter):
            report = adapter.convert(self.source, self.output)
        self.assertEqual(self.source.read_bytes(), b"simulated native file")
        self.assertTrue(self.output.is_file())
        self.assertEqual(report["pptx_inspection"]["slides"][0]["texts"], ["原稿文字"])
        self.assertEqual(report["pptx_inspection"]["source"], str(self.output))
        self.assertEqual(report["warnings"], [])
        self.assertEqual(list(self.root.glob(".keynote-export-*")), [])

    def test_package_is_copied_without_touching_source(self):
        self.source.unlink()
        (self.source / "Index").mkdir(parents=True)
        (self.source / "Index/Document.iwa").write_bytes(b"package-data")
        def export(args, **kwargs):
            copied = Path(args[2])
            self.assertTrue(copied.is_dir())
            self.assertEqual((copied / "Index/Document.iwa").read_bytes(), b"package-data")
            (copied / "Index/Document.iwa").write_bytes(b"Keynote modified its copy")
            pptx_fixture(args[3])
            return subprocess.CompletedProcess(args, 0, "1\t0\t0", "")
        with self.prepared(), patch.object(adapter.subprocess, "run", side_effect=export):
            adapter.convert(self.source, self.output)
        self.assertEqual((self.source / "Index/Document.iwa").read_bytes(), b"package-data")

    def test_invalid_exports_never_publish(self):
        for mode in ("missing", "corrupt", "mismatch", "bad-summary"):
            with self.subTest(mode=mode):
                def export(args, **kwargs):
                    if mode == "corrupt":
                        Path(args[3]).write_text("not a PPTX")
                    elif mode != "missing":
                        pptx_fixture(args[3])
                    summary = "2\t0\t0" if mode == "mismatch" else "bad" if mode == "bad-summary" else "1\t0\t0"
                    return subprocess.CompletedProcess(args, 0, summary, "")
                with self.prepared(), patch.object(adapter.subprocess, "run", side_effect=export):
                    with self.assertRaisesRegex(RuntimeError, "retained"):
                        adapter.convert(self.source, self.output)
                self.assertFalse(self.output.exists())

    def test_permissions_timeout_and_recovery_files(self):
        for failure in ("denied", "timeout"):
            with self.subTest(failure=failure):
                def export(args, **kwargs):
                    if failure == "timeout":
                        raise subprocess.TimeoutExpired(args, kwargs["timeout"])
                    return subprocess.CompletedProcess(args, 1, "", "Not authorized (-1743)")
                with self.prepared(), patch.object(adapter.subprocess, "run", side_effect=export):
                    with self.assertRaisesRegex(RuntimeError, "timed out|Automation"):
                        adapter.convert(self.source, self.output)
                self.assertFalse(self.output.exists())
        self.assertEqual(len(list(self.root.glob(".keynote-export-*/source.key"))), 2)

    def test_destination_race_does_not_overwrite(self):
        def export(args, **kwargs):
            result = self.exporter(args, **kwargs)
            self.output.write_text("another user's result")
            return result
        with self.prepared(), patch.object(adapter.subprocess, "run", side_effect=export):
            with self.assertRaises(RuntimeError):
                adapter.convert(self.source, self.output)
        self.assertEqual(self.output.read_text(), "another user's result")

    def test_notes_and_skipped_discrepancies_are_reported(self):
        pptx_fixture(self.output)
        _, _, warnings = adapter.validate_export(self.output, "1\t1\t1")
        self.assertEqual(len(warnings), 2)
        self.assertIn("Notes", warnings[0])
        self.assertIn("Skipped", warnings[1])

    def test_preflight_guards_do_not_start_keynote(self):
        with patch.object(adapter.subprocess, "run") as run:
            with self.assertRaisesRegex(ValueError, "existing .key"):
                adapter.preflight(self.root / "missing.key", self.output)
            with self.assertRaisesRegex(ValueError, ".pptx extension"):
                adapter.preflight(self.source, self.root / "out.key")
            self.output.write_text("keep")
            with self.assertRaises(FileExistsError):
                adapter.preflight(self.source, self.output)
            self.output.unlink()
            self.source.unlink()
            self.source.mkdir()
            with self.assertRaisesRegex(ValueError, "inside"):
                adapter.preflight(self.source, self.source / "out.pptx")
            with patch.object(adapter.platform, "system", return_value="Linux"):
                with self.assertRaisesRegex(RuntimeError, "macOS"):
                    adapter.preflight(self.source, self.output)
            with self.assertRaisesRegex(ValueError, "timeout"):
                adapter.convert(self.source, self.output, timeout=0)
            run.assert_not_called()


if __name__ == "__main__":
    unittest.main(verbosity=2)
