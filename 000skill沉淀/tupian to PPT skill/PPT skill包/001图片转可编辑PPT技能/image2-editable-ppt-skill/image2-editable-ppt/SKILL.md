---
name: image2-editable-ppt
description: "Convert slide outlines, screenshots, reference images, PDFs, or rough visuals into high-fidelity layered editable PowerPoint decks. Use for image-to-PPT reconstruction, built-in style selection (Electronic Magazine x E-Ink or Swiss International Style), visual-template matching, icon extraction or vector replacement, and strict slide-by-slide visual QA. Invocation requires the complete workflow: style resolution, full-slide image approval, uninterrupted editable reconstruction after approval, final render/diff review, overflow testing, and deterministic delivery-gate verification unless the user explicitly skips a named checkpoint."
---

# Image2 Editable PPT

## Goal

Create an editable `.pptx` that stays visually close to an approved full-slide image set. Use the approved images as the visual contract, then rebuild each slide with clean background plates, editable structure, high-resolution transparent artwork fragments, and editable text.

Do not deliver a flat screenshot deck unless the user explicitly requests a non-editable copy.

## Execution Contract

When this skill is invoked, follow its stages in order. These are hard requirements, not suggestions.

- Do not replace a required stage with an ad hoc shortcut because the deck is long or the work is slow.
- Before generating any full-slide target, resolve and record the visual style. If the user has not specified one, present the built-in style menu and ask for one selection.
- Approval is stateful: once the user approves the complete numbered full-slide image set, treat those images as the visual contract for the whole deck.
- After that one approval, continue through decomposition, assets, reconstruction, rendering, QA, fixes, and delivery without requesting slide-by-slide confirmation. Ask again only when the source is missing, the approved target changes, or a genuine blocker requires a user decision.
- Progress updates are allowed; stopping after an update is not. Continue working until the final gate passes.
- Any edit after the latest render or QA invalidates that QA. Rebuild, rerender, and rerun every final gate.
- Never claim completion from a contact sheet, a successful build, or `slides_test.py` alone.
- Never claim completion while a required file, final full-size review, or deterministic gate is missing.

## Required Tool Route

1. Use the `imagegen` skill and image generation tool for complete slide visuals and background-plate edits.
2. Use the `presentations` skill and `@oai/artifact-tool` from JavaScript ES modules for PPTX construction.
3. Use the scripts in this skill for high-resolution icon extraction, Artifact Tool setup/build, and visual QA.
4. Use the presentations skill's `render_slides.py`, `create_montage.py`, and `slides_test.py` for final rendering and overflow checks.

Read [tooling.md](references/tooling.md) before the first build in a new environment.

## Non-Negotiable Workflow

### 1. Select the visual style

- Resolve style before the first Image2/imagegen call.
- If the user already supplied a strict visual reference or named a style, follow it and record the choice in `source-boundary.txt`.
- Otherwise present this concise menu and ask one style question:
  - **A · Electronic Magazine x E-Ink**: editorial, serif-led, paper-like, atmospheric, strong for stories, culture, industry observation, and image-rich talks.
  - **B · Swiss International Style**: sans-serif, strict grid, extreme type scale, single high-saturation accent, strong for technology, data, products, engineering, and annual reviews.
  - **Reference Match / Custom**: follow a supplied brand, screenshot, template, or explicit art direction.
- Recommend B for KPI-heavy, roadmap, process, architecture, AI/product, and executive decks. Recommend A for narrative, documentary, cultural, editorial, and human-centered decks.
- After A or B is chosen, either ask for its palette preset or select the safest content-matched default and state the choice.
- Use one style and one palette across the complete deck. Do not mix A and B within one deck unless the user explicitly requests an experimental hybrid.
- Read [style-presets.md](references/style-presets.md) before writing Image2 prompts. Apply its typography, palette, layout, and negative-prompt rules to every full-slide target.

### 2. Establish the source boundary

- Record the selected style and palette, content sources, and visual-reference files in `source-boundary.txt`.
- Do not import or reuse an existing PPTX unless the user explicitly names it as a source/template.
- Preserve all source files. Write new outputs with distinct names.
- Use a stable slide coordinate system, normally `1280 x 720` for 16:9.

### 3. Generate complete visual targets

- Generate one polished full-slide image per page with imagegen/image2, even when the user supplied screenshots or reference images.
- Treat supplied images as references for composition, content, palette, and icon style. They are not automatically the approved target set.
- Save numbered full-slide images and show the user a numbered contact sheet or individual previews.
- Stop for approval. Revise the full-slide images until the user approves them.
- Skip this checkpoint only when the user explicitly says to skip approval after generated full-slide images exist.
- Record the approved set under `approved-slides/slide-01.png` through `slide-N.png`.
- After approval, do not interrupt the reconstruction to request further routine confirmation.

### 4. Decompose each approved slide

Classify every visible object into one of these layers:

1. `background`: atmosphere, photo, texture, molecular wash, map, render, or other complex non-editable imagery.
2. `cleanup`: editable masks that cover shifted or duplicated structure remaining in a generated plate.
3. `connector`: arrows, paths, rules, and relationship lines. Build these before nodes.
4. `shape`: editable cards, chart marks, tables, nodes, dividers, axes, and simple geometry.
5. `asset`: transparent high-resolution icons or complex non-text artwork fragments.
6. `text`: all titles, labels, values, notes, sources, and page numbers.

Create a per-slide decomposition table using the fields in [element-schema.md](references/element-schema.md). Mark uncertain objects for visual review.

### 5. Produce structure-free background plates

- Edit each approved full-slide image into a clean no-text plate.
- Preserve only visual atmosphere and genuinely complex non-editable artwork.
- Remove text, icons, cards, tables, arrows, nodes, connectors, dividers, chart marks, shadows tied to foreground cards, and page chrome that will be rebuilt.
- A plate with blank but shifted cards or connector remnants is not clean.
- If imagegen cannot remove structure without changing the overall background, keep the least-drift plate and add explicit editable `cleanup` masks before rebuilding the foreground.
- Never draw a second card or connector over an old shifted version.

Use the prompt pattern in [background-decomposition.md](references/background-decomposition.md).

### 6. Extract complex icons at high resolution

- Prefer native editable geometry only for truly simple icons whose visual match is strong.
- For complex or branded icons, crop from the approved full-slide image and remove the surrounding background.
- Test more than one extraction mode when edges, fills, or white interior regions are ambiguous: `main`, `edge_all`, `stroke`, `key_bg`, `soft_gray`, or `clean_diff`.
- Keep the icon crop free of neighboring text, card borders, connector lines, and shadows.
- Upscale with alpha-premultiplied resampling and sharpening to a target longest edge of at least `512 px`; reject any final asset below `384 px` effective longest edge.
- Inspect the generated contact sheet at full size before using the assets.
- Treat every extraction warning as a rejection until the asset is recropped or replaced. Do not use `edge_alpha_touches_border`, contamination, truncation, or unusually high-component assets in the deck.
- A `512 px` file is not automatically sharp: supersampling cannot restore missing source detail.
- If a generic icon cannot be isolated cleanly from the approved image, use native editable geometry or a consistent established vector icon set. Do not keep a contaminated screenshot merely because it is closer in theme.
- Final `icon-assets/manifest.json` must contain zero unresolved warnings and every raster icon must have an effective longest edge of at least `384 px`.
- When an extracted icon replaces a placeholder, suppress the placeholder shape/text underneath it.

Follow [icon-extraction.md](references/icon-extraction.md) and use:

```bash
python scripts/extract_highres_icons.py \
  --spec /absolute/path/icon-crops.json \
  --reference-dir /absolute/path/full-slides \
  --background-dir /absolute/path/clean-backgrounds \
  --output-dir /absolute/path/icon-assets \
  --target-px 512 \
  --min-px 384
```

### 7. Rebuild with Artifact Tool

- Use the JSON schema in [element-schema.md](references/element-schema.md).
- Resolve image paths relative to the JSON spec where possible; use absolute paths for generated project assets when clarity matters.
- Order foreground objects as `cleanup -> connector -> shape -> asset -> text`.
- Use `wrap: "none"` and `single_line: true` for titles, banners, tabs, and labels intended to remain on one line.
- Give body text visible side and bottom margins. Shorten copy before shrinking type.
- Use cleanup masks only where the plate contains unavoidable residual structure. Match the local plate color instead of assuming pure white.
- Build a small representative test set first when the deck has repeated visual systems or many complex icons.
- Verify the chosen font family exists locally before the final build. Do not rely on a missing-font substitution.
- Compare the rendered font size, weight, line height, and width against the approved image; matching the font name alone is insufficient.

Run the portable builder wrapper:

```bash
python scripts/run_build.py \
  --spec /absolute/path/deck-spec.json \
  --out /absolute/path/deck.pptx \
  --qa-dir /absolute/path/artifact-qa \
  --workspace /absolute/path/artifact-workspace
```

The wrapper locates the installed presentations skill, initializes the bundled Artifact Tool workspace, and runs `scripts/build_layered_pptx.mjs` from that workspace.

### 8. Run strict QA

Render the exported PPTX with the presentations skill, then run:

```bash
python scripts/visual_qa.py \
  --reference-dir /absolute/path/full-slides \
  --render-dir /absolute/path/rendered-ppt \
  --output-dir /absolute/path/visual-qa
```

Also run:

```bash
python /absolute/path/to/presentations/container_tools/slides_test.py /absolute/path/deck.pptx
```

Apply every gate in [qa-workflow.md](references/qa-workflow.md):

- Inspect every rendered slide at full size; a contact sheet is only navigation.
- Inspect every reference/render/amplified-diff triptych and its top hotspot regions.
- Perform the full-size triptych review on the final render after the last edit, not on an earlier candidate.
- Reject duplicated cards, dividers, arrows, nodes, connectors, timelines, and shadows.
- Reject clipped final lines, wrapped one-line labels, text outside cards, or inconsistent margins.
- Reject fuzzy, contaminated, truncated, or undersized icon assets.
- Reject broken, disconnected, incorrectly directed, or foreground-crossing connectors.
- Verify every clean background is a valid readable image and contains no rebuilt foreground structure.
- Verify approved full-slide images are not embedded in the PPTX as slide backgrounds.
- Fix all unintended overlap and slide overflow findings.
- Treat MAE, RMSE, SSIM, and edge differences as diagnostic signals only. Font rasterization and rendering engines can produce large pixel differences even when the layout is correct; visual inspection is the acceptance decision.

Repeat build, render, and QA until all gates pass.

## Delivery Rules

- Deliver the final `.pptx`, not intermediate generated slide images unless the user asks for them.
- Keep editable text and semantically important structure editable.
- Keep complex non-text artwork as transparent image assets when that produces a closer result than an approximate vector redraw.
- Retain the deck spec, icon manifest, Artifact Tool QA render/layout files, visual QA report, and source-boundary notes in the project workspace for follow-up revisions.
- State any remaining fidelity limitations explicitly.

### Mandatory delivery gate

Before final delivery, all of these exact files must exist and be non-empty:

1. `source-boundary.txt`
2. `approved-slides/slide-01.png` through `slide-N.png`
3. `decomposition/slide-01.json` through `slide-N.json`
4. `clean-backgrounds/slide-01.png` through `slide-N.png`
5. `icon-assets/manifest.json`
6. `rendered-ppt/slide-01.png` through `slide-N.png`
7. `visual-qa/reference-render-diff.png`
8. `visual-qa/report.json`
9. `final-deck.pptx`

Run the deterministic gate after the final render:

```bash
python scripts/verify_delivery_gate.py \
  --project-dir /absolute/path/to/project \
  --slides N
```

The command must exit successfully. If any file is missing, an icon warning remains, the report is not passed, a clean plate is unreadable, the slide count differs, or an approved full-slide image is embedded in the PPTX, continue fixing and do not claim completion.

## Resources

- `scripts/doctor.py`: verify Python, Node, image libraries, and the presentations skill helper path.
- `scripts/extract_highres_icons.py`: config-driven transparent icon extraction and 512px-class supersampling.
- `scripts/run_build.py`: portable Artifact Tool workspace setup and builder launcher.
- `scripts/build_layered_pptx.mjs`: JSON-driven layered editable PPTX builder.
- `scripts/visual_qa.py`: full-size reference/render/diff diagnostics, montage, metrics, and hotspot report.
- `scripts/verify_delivery_gate.py`: deterministic final file, asset, report, slide-count, image-validity, and approved-image-embedding gate.
- `assets/spec-templates/`: starter JSON specs for deck construction and icon crops.
- `references/`: decomposition, tooling, icon, schema, and QA rules.
- `references/style-presets.md`: built-in Image2 style menu, palettes, prompt scaffolds, and negative rules for Electronic Magazine x E-Ink and Swiss International Style.
