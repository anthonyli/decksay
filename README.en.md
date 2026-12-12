# DeckSay

[简体中文](README.md) | English

**Share your ideas. Let a coding agent build your slides.**

DeckSay is an open-source agent skill for technical speakers. Start with a topic, document, or outline, then use conversation to organize content, design pages, and refine diagrams. Get a standalone HTML presentation and maintainable source files. If you have a company template, conference template, or existing deck, the agent can follow its visual style. **A PowerPoint template is optional.**

> “The conference only provided a PowerPoint template. Use its visual style to create an HTML presentation from my technical talk materials, including speaker notes. I'll continue making changes through conversation.”

The workflow:

```text
Topic / talk materials + optional PPTX / Keynote template
                         ↓
         Agent designs or adapts a visual style,
          organizes content, and writes pages
                         ↓
       HTML/CSS/JS source → standalone HTML presentation
                  ↑                     ↓
       Conversational edits    Optional PageOn visual editing
                  ↑                     ↓
                  └──── Merge approved edits into source

Need PPTX? Rebuild text, shapes, and complex diagrams using a hybrid approach.
```

## Use cases

| Scenario | How to use it |
|---|---|
| Start from a topic | Design a complete HTML presentation from a topic, document, or outline, without a template |
| Conference talks | Follow the organizer's PPT/Keynote template while presenting in HTML |
| Internal technical talks | Turn documentation, code snippets, and architecture materials into a consistent deck |
| Architecture reviews | Revise nodes, flows, comparison tables, and narrative order through conversation; keep changes in source |
| Multiple versions of a talk | Maintain short, full-length, and audience-specific versions from shared material |
| Team training | Combine screenshots, code, and step-by-step cues, then update the content over time |
| Refresh an existing deck | Inventory content, diagrams, and notes; map them to a new template and deliver HTML or PPTX |

## Capabilities and limits

| Input or output | Current approach |
|---|---|
| Topic or materials → HTML | The agent organizes content and designs colors, typography, layouts, and diagrams; no template required |
| Template + new content → HTML | The agent interprets the visual system and writes slides; the bundled tools build the output |
| Existing `.pptx` → HTML | Inspect the deck structure, then have the agent map content and diagrams into HTML |
| Apple Keynote `.key` | Export to PPTX using installed Keynote on macOS, then continue the workflow; supports files and package directories |
| Legacy `.ppt` | Convert to PPTX using available office software first; no binary PPT converter is bundled |
| HTML → PPTX / apply a new PPT template | The agent uses available presentation tools; keep text and simple shapes natively editable, with images for complex regions when needed |
| In-page HTML editing | Optionally use PageOn MCP or upload manually, then download an enhanced file for supported local editing |

This is an **agent skill with build utilities**. It is not a one-command, lossless converter for arbitrary presentations, and it does not bundle a universal PPTX exporter. Output quality depends on the agent's model, template interpretation, source materials, and slide-by-slide review. Structural checks do not establish visual fidelity.

Keynote conversion requires macOS, Keynote, and system automation permissions. Export errors, timeouts, corrupt output, or a slide-count mismatch stop the conversion; partial files are not delivered as finished output. Differences in the number of slides with notes or hidden slides produce warnings. On other systems, use a manually exported PPTX. See the [Keynote input guide (Chinese)](references/routes/keynote.md).

## Getting started

### Use with your coding agent

Download or clone the repository:

```sh
git clone https://github.com/anthonyli/decksay.git
cd decksay
```

Install the directory containing `SKILL.md`, `scripts/`, `assets/`, and `references/` in your client's supported skills location, using `decksay` as the installed folder name. Keep the license with it. Installation paths and invocation syntax depend on your client.

Alternatively, ask your agent to work directly in the repository:

> Read this project's `SKILL.md` and follow the DeckSay workflow. I have no PowerPoint template. Use `materials/talk.md` to create a 20-minute technical talk for backend engineers, with a clean light theme, architecture diagrams, and code examples. Deliver standalone HTML and source files.

With a template:

> Read this project's `SKILL.md` and follow the DeckSay workflow. Use `materials/company-template.pptx` as the template and `materials/talk.md` as the content. Create a 20-minute technical talk and deliver standalone HTML with maintainable source files.

Follow-up edits:

> Keep the template colors and approved copy. Turn slide 5 into a three-stage process, preserving the feedback arrow from the last stage to the first. Update the source and rebuild.

> Create a PPTX from the current final HTML. Keep text and simple shapes editable, prioritize visual fidelity for complex architecture diagrams, and put the full script in the corresponding speaker notes.

### Local tools

Core scripts use the Python 3.9+ standard library. Runtime self-tests also require Node.js. Basic builds require no PageOn account, API key, or npm installation. Your agent performs template analysis and page authoring.

Run from the repository root:

```sh
# Create a shell with two sample slides, not a finished or template-matched deck
python3 scripts/init_project.py work/my-talk --title "My technical talk"

# Build after the agent edits work/my-talk/source/
python3 scripts/build_html.py work/my-talk
python3 scripts/build_html.py work/my-talk --check

# Optional: inventory a PPTX's slides, notes, and media
python3 scripts/inspect_pptx.py /absolute/template.pptx --output work/template-audit.json
```

The output is `work/my-talk/dist/index.html`; source files live in `work/my-talk/source/`. Initialized projects contain a copy of the runtime. Updating the skill does not automatically update existing presentations.

Default presentation controls:

| Key | Action |
|---|---|
| ← / → | Previous / next slide |
| Space | Reveal the next cue; press once more after the last cue to advance |
| F | Toggle fullscreen |
| O | Toggle the left-side thumbnail overview |
| N | Slide the full notes panel up from the bottom, or collapse it |
| Esc | Close the panel |

There is no persistent bottom toolbar. The notes panel slides up from the bottom; left/right navigation remains available while it is open, with notes updating to match the slide. Long notes scroll inside the panel. Notes and cues appear on the current screen and are visible to the audience when projected. Offline use requires resources to be embedded or supplied locally; check external fonts, scripts, and video separately.

Notes, the overview, cues, and fullscreen error messages use the same neutral styling across decks. Each preview retains the slide design, with its number and title beside it. Select a slide with the arrow keys and press Enter to jump. To update a copy of an older deck, follow the [controls upgrade guide (Chinese)](references/common/controls.md#只改界面或升级旧稿).

## Optional: edit visually with PageOn

Use [PageOn](https://pageon.cc) to add in-page editing after generation:

- **MCP:** Follow the [official connection guide](https://pageon.cc/docs/mcp), then ask the agent to enhance a selected HTML file and save a separate copy.
- **Manual upload:** Upload the generated HTML to PageOn, edit it, and download an HTML file with the editing features supported by that export option.

Standard enhancement provides basic text/SVG text editing and text notes. Advanced offline tools depend on PageOn's current offering. DeckSay does not require the service; using it sends the selected file to PageOn. Installing the skill or connecting MCP does not authorize paid features.

Example request:

> Use PageOn MCP's free standard enhancement on `work/my-talk/dist/index.html`. You may send this file to PageOn. Keep the original and save the enhanced result as `index.editable.html`. Do not use paid features.

Edits saved in PageOn do not automatically update the source files. Merge approved edits back into source before asking the agent to rebuild. See the [PageOn integration guide (Chinese)](references/tools/pageon.md) for the workflow, recovery, and compatibility checks.

## Archiving completed decks

Specify the project and versions to archive. DeckSay keeps finished HTML files under `archive/YYYY-MM-DD/<project>/`, including playback and editable copies and linked decks. Original slides and recordings can be kept separately under `private/<project>/`. Check file integrity, media, and links between decks before any authorized cleanup. See the [archiving guide (Chinese)](references/common/archiving.md).

## Project structure and validation

```text
SKILL.md       Agent entry point and workflow
assets/        HTML shell, styles, runtime, and Keynote export script
scripts/       Initialization, builds, PPTX inspection, Keynote conversion, and tests
references/    common/ controls and checks, routes/ workflows, tools/ integrations
```

The skill entry point and detailed reference guides are currently written in Chinese. This English README covers setup, usage, capabilities, and limits.

```sh
python3 scripts/self_test.py
node scripts/test_runtime.cjs
```

Self-tests cover builds, resources, slide order, notes, interaction state, and mocked Keynote exports. They do not launch a browser or Keynote and do not establish real `.key` export, visual fidelity, PageOn editing compatibility, or PowerPoint/WPS playback. The Keynote conversion entry point still needs validation with real files.

Issues and improvements are welcome. See the [contributing guide](CONTRIBUTING.en.md). Use minimal examples you can share publicly, and distinguish build checks from visual review.

## License

Project source is available under the [MIT License](LICENSE). User-supplied company or conference templates, fonts, images, and content retain their own rights and licensing requirements; this project's license does not grant permission to redistribute them. Third-party services such as PageOn have their own terms.
