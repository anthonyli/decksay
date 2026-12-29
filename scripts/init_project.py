#!/usr/bin/env python3
"""Create a new local deck source tree; never overwrite an existing directory."""
import argparse
import html
import json
import shutil
from pathlib import Path


def init_project(target, title):
    target = Path(target).resolve()
    target.mkdir(parents=True, exist_ok=False)
    source = target / "source"
    (source / "slides").mkdir(parents=True)
    (target / "assets").mkdir()
    assets = Path(__file__).resolve().parents[1] / "assets"
    for name in ("shell.html", "theme.css", "runtime.js"):
        shutil.copyfile(assets / name, source / name)
    deck = {
        "title": title, "width": 1600, "height": 900, "viewport": "responsive",
        "slides": [
            {"id": "opening", "title": title, "file": "slides/opening.html",
             "notes": "示例讲稿：替换成与本页内容对应的开场与讲述要点。",
             "cues": ["先提出本次要解决的问题", "再介绍核心结论"]},
            {"id": "closing", "title": "下一步", "file": "slides/closing.html",
             "notes": "示例讲稿：替换为本次内容的收束与行动。", "cues": []},
        ],
    }
    (source / "deck.json").write_text(json.dumps(deck, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (source / "slides/opening.html").write_text(
        f'<h1>{html.escape(title)}</h1><p>替换为本次内容，并按指定 PPT 模板调整视觉规范。</p>\n', encoding="utf-8")
    (source / "slides/closing.html").write_text(
        '<h1>下一步</h1><p>替换为具体结论与行动。</p><a href="{{jump:opening}}">回到开场</a>\n', encoding="utf-8")
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project")
    parser.add_argument("--title", default="演示稿")
    args = parser.parse_args()
    try:
        print(init_project(args.project, args.title))
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
