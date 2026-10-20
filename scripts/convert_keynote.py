#!/usr/bin/env python3
"""Export an Apple Keynote .key file/package to PPTX using local macOS Keynote.

--check validates paths/dependencies without starting Keynote.
Conversion opens a private copy, never the source. No network services are used.
"""
import argparse
import json
import os
import platform
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from inspect_pptx import inspect

SCRIPT = Path(__file__).resolve().parents[1] / "assets/export_keynote.applescript"


def preflight(source, output):
    source = Path(source).expanduser().resolve()
    output = Path(output).expanduser().absolute()
    if source.suffix.lower() != ".key" or not source.exists():
        raise ValueError("Input must be an existing .key file or package directory")
    if not source.is_file() and not source.is_dir():
        raise ValueError("Input must be a regular file or package directory")
    if output.suffix.lower() != ".pptx":
        raise ValueError("Output must have the .pptx extension")
    if output.exists() or output.is_symlink():
        raise FileExistsError(f"Refusing to overwrite output: {output}")
    if source.is_dir() and output.resolve().is_relative_to(source):
        raise ValueError("Output cannot be inside the source .key package")
    if platform.system() != "Darwin":
        raise RuntimeError("Automatic .key conversion requires macOS with Keynote; export a PPTX in Keynote first")
    app = next((p for p in (Path("/Applications/Keynote.app"),
                            Path.home() / "Applications/Keynote.app") if p.is_dir()), None)
    if app is None:
        raise RuntimeError("Keynote is not installed in /Applications or ~/Applications; export a PPTX manually")
    executable = shutil.which("osascript")
    if not executable:
        raise RuntimeError("osascript is unavailable; automatic Keynote export cannot run")
    if not SCRIPT.is_file():
        raise RuntimeError(f"Missing bundled AppleScript: {SCRIPT}")
    return source, output, executable


def validate_export(path, stdout):
    try:
        slide_count, note_count, skipped_count = map(int, stdout.strip().split("\t"))
    except ValueError as error:
        raise ValueError("Keynote returned an invalid export summary") from error
    if slide_count <= 0 or not 0 <= note_count <= slide_count or not 0 <= skipped_count <= slide_count:
        raise ValueError("Keynote returned invalid slide/notes/skipped counts")
    audit = inspect(path)
    if audit["slide_count"] != slide_count:
        raise ValueError(f"Export page count mismatch: Keynote {slide_count}, PPTX {audit['slide_count']}")
    if not all(isinstance(audit.get(k), int) and audit[k] > 0 for k in ("width_emu", "height_emu")):
        raise ValueError("Export has missing or invalid slide dimensions")
    warnings = []
    exported_notes = sum(any(t.strip() for t in slide["notes"]) for slide in audit["slides"])
    exported_skipped = sum(slide["hidden"] for slide in audit["slides"])
    if exported_notes != note_count:
        warnings.append(f"Notes need review: Keynote has {note_count} slides with notes; PPTX has {exported_notes}")
    if exported_skipped != skipped_count:
        warnings.append(f"Skipped slides need review: Keynote has {skipped_count}; PPTX has {exported_skipped}")
    return {"slide_count": slide_count, "slides_with_notes": note_count, "skipped_slides": skipped_count}, audit, warnings


def convert(source, output, timeout=180):
    if not isinstance(timeout, int) or not 1 <= timeout <= 3600:
        raise ValueError("timeout must be an integer between 1 and 3600 seconds")
    source, output, executable = preflight(source, output)
    output.parent.mkdir(parents=True, exist_ok=True)
    # Same filesystem as the destination enables exclusive, atomic publication.
    staging = Path(tempfile.mkdtemp(prefix=".keynote-export-", dir=output.parent))
    copied = staging / "source.key"
    exported = staging / "export.pptx"
    try:
        if source.is_dir():
            shutil.copytree(source, copied)
        else:
            shutil.copy2(source, copied)
        result = subprocess.run(
            [executable, str(SCRIPT), str(copied), str(exported), str(timeout)],
            capture_output=True, text=True, timeout=timeout + 20, check=False,
        )
        if result.returncode:
            message = result.stderr.strip() or "Keynote export failed"
            if "-1743" in message:
                message = "macOS denied Automation access to Keynote (-1743). Allow the invoking app in Privacy & Security > Automation, then retry."
            raise RuntimeError(message)
        if not exported.is_file():
            raise ValueError("Keynote did not create a PPTX")
        native, audit, warnings = validate_export(exported, result.stdout)
        # Do not replace a file created by someone else after preflight.
        os.link(exported, output)
    except subprocess.TimeoutExpired as error:
        raise RuntimeError(f"Keynote export timed out. No final PPTX was published. "
                           f"The copied input/partial export are retained at {staging}; "
                           "Keynote may still be processing them. Check it before retrying.") from error
    except (OSError, ValueError, RuntimeError, KeyError, ET.ParseError, zipfile.BadZipFile) as error:
        raise RuntimeError(f"{error}\nConversion work files retained at: {staging}") from error
    audit["source"] = str(output)
    # Once published, cleanup failure must not falsely report the export as failed.
    try:
        shutil.rmtree(staging)
    except OSError as error:
        warnings.append(f"PPTX exported, but work files could not be removed: {staging}: {error}")
    return {"source_keynote": str(source), "output_pptx": str(output),
            "keynote_summary": native, "pptx_inspection": audit, "warnings": warnings,
            "limitations": "PPTX structure checked; font/layout/animation fidelity and playback are not verified."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("keynote")
    parser.add_argument("--output", required=True, help="New .pptx destination; never overwritten")
    parser.add_argument("--check", action="store_true", help="Check paths and dependencies; do not launch Keynote")
    parser.add_argument("--timeout", type=int, default=180)
    args = parser.parse_args()
    try:
        if args.check:
            source, output, _ = preflight(args.keynote, args.output)
            print(f"READY (environment only; Keynote not launched): {source} -> {output}")
        else:
            print(json.dumps(convert(args.keynote, args.output, args.timeout), ensure_ascii=False, indent=2))
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
