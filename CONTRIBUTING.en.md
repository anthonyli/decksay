# Contributing to DeckSay

[简体中文](CONTRIBUTING.md) | English

Contributions to template reuse, slide reconstruction, build tools, presentation controls, and documentation are welcome. Keep each change focused on a concrete problem, preserving approved content, template semantics, and unrelated behavior.

## Reporting an issue

Please include:

- Input/output formats, operating system, and relevant Python, Node.js, Keynote, or presentation player versions.
- The agent and model used, your task prompt, and commands executed. Do not include account credentials.
- Expected and actual behavior, including whether the failure happened during template analysis, generation, building, conversion, or playback.
- A minimal example you can share publicly. For visual issues, include expected and actual screenshots.

Only submit templates and content you have permission to publish. Keep internal company decks, client materials, private speaker notes, and account details out of issues, pull requests, and test fixtures.

## Local checks

```sh
python3 scripts/self_test.py
node scripts/test_runtime.cjs
```

Python 3.9+ is required. Core tests and builds use the standard library. Automated Keynote tests mock native export and do not launch Keynote.

Add validation appropriate to your change:

| Change | What to verify |
|---|---|
| Builder or input parsing | Slide order, resource paths, notes mapping, and clear failure messages |
| Runtime or styling | F/O/N/Space, input focus, overview, and viewport sizes; visually inspect screenshots for visual changes |
| Keynote conversion | Originals stay untouched, failed exports are not published, and slide counts are checked; state whether you tested a real `.key` file |
| Skill or reference documentation | Instructions are actionable, links work, and capability claims are accurate |
| PageOn integration guidance | Preserve originals, save the complete result separately, and check editing/save/reopen behavior; make external processing and paid authorization clear |

Documentation-only changes do not need new behavior tests. Do not describe mocked tests, file generation, or structural checks as visual review, real conversion validation, or playback acceptance.

## Submitting changes

Explain the problem, resulting behavior, validation performed, and any unverified boundaries in your pull request. Use public, reusable examples. Do not include private conversation IDs, machine-specific absolute paths, or real credentials.

Directories such as `demo/`, `work/`, `outputs/`, and `private/` hold local materials or generated files and are ignored by default. Public test fixtures with clear redistribution permission may go in a dedicated test directory, with their source and license documented. Do not force-add private templates from ignored directories.

Rebuild affected presentations after changing their source; existing HTML files do not update automatically. Merge manual edits from PageOn-enhanced files back into source before rebuilding to avoid losing them.

Keep the Chinese and English README and contributing guides aligned when changing documented behavior, commands, or limitations. If a linked reference is only available in Chinese, label it accordingly in the English documentation.

This project uses the [MIT License](LICENSE). By contributing, you confirm that you have the right to provide your contribution under that license. Identify third-party asset licenses separately.
