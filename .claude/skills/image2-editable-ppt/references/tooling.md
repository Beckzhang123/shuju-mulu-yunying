# Tooling and Portability

## Required Capabilities

- Codex image generation tool plus the `imagegen` skill for complete slide images and clean background edits.
- Codex `presentations` skill for Artifact Tool documentation, rendering, montages, and overflow tests.
- JavaScript ES modules with `@oai/artifact-tool` for editable PPTX authoring.
- Python 3 with Pillow and NumPy for icon extraction and visual-difference reports.
- Node.js for Artifact Tool execution.

The skill package intentionally does not vendor the Artifact Tool runtime. `scripts/run_build.py` locates the installed presentations skill and invokes its workspace setup helper. Set `PRESENTATIONS_SKILL_DIR` when the presentations skill lives in a non-standard location.

## Environment Check

```bash
python scripts/doctor.py
```

Optional overrides:

```bash
PRESENTATIONS_SKILL_DIR=/absolute/path/to/presentations \
NODE_BINARY=/absolute/path/to/node \
python scripts/doctor.py
```

## Project Layout

Keep generated artifacts outside the installed skill:

```text
project/
  source-boundary.txt
  approved-slides/slide-01.png ... slide-N.png
  decomposition/slide-01.json ... slide-N.json
  clean-backgrounds/slide-01.png ... slide-N.png
  icon-assets/manifest.json
  deck/deck-spec.json
  artifact-workspace/
  artifact-qa/
  rendered-ppt/slide-01.png ... slide-N.png
  visual-qa/reference-render-diff.png
  visual-qa/report.json
  final-deck.pptx
```

Use additional working directories freely, but preserve these exact final gate paths at the project root. Run `scripts/verify_delivery_gate.py` after the final render.

## Presentations Helpers

The installed presentations skill provides:

- `container_tools/setup_artifact_tool_workspace.mjs`
- `container_tools/render_slides.py`
- `container_tools/create_montage.py`
- `container_tools/slides_test.py`
- `artifact_tool/API_QUICK_START.md`
- `artifact_tool/api/API_DOCS.md`

Read the Artifact Tool quick start and API docs before extending the bundled builder with unsupported object types.

## Portability Rules

- Never hardcode a user name, project root, temporary directory, or plugin version inside deck specs or scripts.
- Resolve project images relative to their JSON spec whenever practical.
- Do not store generated PPTX files, user screenshots, proprietary assets, caches, or test outputs inside the installed skill.
- Package the complete skill folder with `SKILL.md` at its root directory and verify archive contents before sharing.
