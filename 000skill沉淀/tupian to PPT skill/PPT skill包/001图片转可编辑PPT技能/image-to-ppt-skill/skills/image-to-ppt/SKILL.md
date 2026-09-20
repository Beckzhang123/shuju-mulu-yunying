---
name: image-to-ppt
description: Reconstruct one or more source images as an editable PowerPoint deck while preserving the original slide structure, composition, hierarchy, alignment, spacing, colors, typography, and visual reading order. Use in Codex, WPS Comate, and other SKILL.md-compatible agents for PNG, JPG, JPEG, or WebP screenshots, slide images, posters, infographics, UI captures, diagrams, and image-only references that must become editable .pptx slides without redesigning or flattening the whole slide into a background image.
---

# Image to Editable PowerPoint

Rebuild each source image as one editable PowerPoint slide. Treat the image as the canonical spatial specification. Preserve its structure instead of redesigning, beautifying, summarizing, translating, or reflowing it.

## Execution contract

Read [references/runtime-adapters.md](references/runtime-adapters.md), select one adapter, and run `scripts/preflight_runtime.py` with the explicit `codex`, `wps`, or `generic` client before authoring. Read [references/fidelity-and-editability.md](references/fidelity-and-editability.md) before planning and again before final QA.

Keep these invariants:

- Map one source image to one output slide in the same order.
- Match the common source aspect ratio. For mixed ratios, use one deck-wide size and minimal letterboxing without cropping or stretching.
- Preserve bounds, alignment, spacing, grouping, rotation, z-order, overlaps, whitespace, and reading order.
- Transcribe visible text exactly. Do not rewrite or guess unreadable text.
- Do not add titles, footers, logos, page numbers, annotations, or decoration absent from the source.
- Do not use the complete source image as a full-slide background or hidden overlay.
- Do not patch, symlink into, or otherwise mutate a shared client runtime to repair missing dependencies. Use a task-scoped environment, a supported adapter setup path, or report the blocker.

Treat these preservation rules as an override to any loaded presentation skill advice that would change the source narrative, title wording, layout, design system, or visual rhythm.

## Toolkit

The scripts are platform-neutral helpers; the selected adapter remains responsible for PPTX authoring and rendering. Resolve every script and requirements path relative to this `SKILL.md`; do not assume the task workspace is the skill directory.

```bash
python /path/to/image-to-ppt/scripts/preflight_runtime.py --client codex --font "Source Font"
python /path/to/image-to-ppt/scripts/extract_regions.py --manifest reconstruction.yaml --output-dir assets/regions --preview qa/regions.png --report qa/regions-report.json
python /path/to/image-to-ppt/scripts/compare_render.py --source source.png --render preview.png --output-dir qa
python /path/to/image-to-ppt/scripts/audit_pptx.py output/final.pptx --expected-slides 1 --manifest reconstruction.yaml --regions-dir assets/regions --regions-report qa/regions-report.json
```

Install `requirements.txt` only in a task-scoped virtual environment when the preflight reports missing Python modules. Do not install or repair dependencies globally without authorization.

Use [references/reconstruction-manifest.md](references/reconstruction-manifest.md) for the YAML schema. Use a manifest for multi-slide jobs, repeated geometry, or any local raster fallback. Treat the manifest as an executable contract: its source must exist, its declared crops must be generated and placed, and its text bounds must drive authoring or final geometry checks. Merely loading YAML without using its values is a blocking failure.

## Editability model

Use the most editable faithful representation:

1. Use editable text boxes for all readable text.
2. Use native shapes for fills, borders, rules, dividers, cards, badges, and simple icons.
3. Use attached connectors or editable paths for arrows and diagrams.
4. Use native tables or aligned editable primitives for tables.
5. Use native charts when visible data can be recovered faithfully; otherwise use editable visible primitives.
6. Keep photographs, screenshots, textures, complex artwork, and verified identity assets as tight local raster crops.

Never approximate a logo, mascot, signature mark, or product identity asset. If a region cannot be decomposed reliably, preserve only that local region as a crop and document its bounds, reason, and remaining limitation.

Never leave a source region as an empty placeholder. Every visible card interior, icon, illustration, chart, or diagram must be rebuilt with editable primitives or represented by an approved tight crop. When model or engine capability is uncertain, prefer a faithful local crop plus editable surrounding text over a crude or blank native-shape imitation.

Reject a raster crop when it includes neighboring text, number badges, card borders, or visible background seams. Use the checkerboard preview from `extract_regions.py` before placing it.

## Workspace discipline

Use the active adapter's workspace convention and keep these roles separate:

- `assets/`: source images and approved local crops
- `slides/` or equivalent: editable slide implementation
- `preview/`: current rendered slides
- `qa/`: overlays, differences, manifests, reports, and draft PPTX files
- `output/`: final deliverable PPTX files only

Do not place intermediate PPTX files in `output/`. Preserve user-provided source files during cleanup.

## Workflow

### 1. Preflight and audit

- Run `preflight_runtime.py` and record the selected client, authoring engine, renderer, image-inspection capability, toolkit dependencies, and fonts.
- Stop if original-resolution image inspection or editable PPTX authoring is unavailable.
- Inspect every source at original resolution and record dimensions, aspect ratio, defects, clipping, and unreadable regions.
- Copy or link the actual source into the task workspace with a stable relative path before writing a manifest. Stop if the declared source path does not exist.
- Reject blank, nearly uniform, generated, or placeholder images masquerading as the source. Never create a substitute source image from memory or from the planned reconstruction.

### 2. Establish the coordinate model

- Create `reconstruction.yaml` using the manifest reference.
- Inventory backgrounds, text, images, shapes, connectors, charts, tables, groups, and z-order.
- Inventory every visually occupied region. A region containing a visible icon or illustration may not be represented only by its empty container.
- Record source-pixel and slide-coordinate bounds.
- Establish one source-to-slide transform per slide and reuse it consistently.

### 3. Lock the source-derived design system

- Record observed or substituted fonts, sampled colors, line weights, radii, shadows, text hierarchy, and repeated spacing.
- Test important text strings with the selected font. Match visible text bounds and wrapping; a matching family name alone is insufficient.
- Do not introduce a new design system.

### 4. Prepare local raster fallbacks

- Define every crop in `reconstruction.yaml` and include a reason.
- Run `extract_regions.py` against the real source and retain its JSON provenance report; inspect the checkerboard preview and warnings.
- Do not draw a new raster icon and label it as a source crop. If an icon is reconstructed, build it as editable native shapes or declare it honestly as a generated non-editable fallback.
- Keep crop aspect ratios unchanged. If trimming transparency, apply the reported trim offset when placing the image.
- Prefer hybrid reconstruction: retain a texture-only local crop when necessary while keeping overlaid text and structural objects editable. Never retain baked readable text behind an editable duplicate.

### 5. Reconstruct slide by slide

- Create one runtime-appropriate module per source image when supported.
- Use one coordinate model. Do not create a second hard-coded layout that ignores or contradicts the manifest.
- Place background regions first, then imagery, shapes, connectors, and text in source z-order.
- Keep related elements independently editable and group them when supported.
- Name important objects by slide and role.
- Match text wrapping through font metrics, box width, tracking, and line spacing before reducing font size.
- Recreate only visible chart, table, and diagram evidence; do not invent hidden data.

### 6. Compare and iterate

- Render each slide at the same effective dimensions as its source.
- Run `compare_render.py` to generate scaled source, side-by-side, overlay, difference, edge-difference, and metrics files.
- Compare against the real user-provided source, never a blank or reconstructed proxy.
- Require the render, side-by-side, overlay, difference, and edge-difference files to exist before declaring visual QA complete.
- Treat RMSE and MAE as diagnostics, not as a fidelity percentage.
- Fix page bounds and major structure first, then spacing, crops, text metrics, colors, shadows, and small details.
- Rerender after every meaningful correction.

### 7. Verify and deliver

- Run the adapter's layout and render checks.
- Run `audit_pptx.py` with the expected slide count and `--manifest`. Use `--expected-text-file` only as an additional check, never as a one-line substitute for the complete manifest text inventory.
- Inspect every final render at full size.
- Record structural fidelity, text fidelity, and editability as pass/fail. Any failure blocks delivery.
- Generate reports from actual audit and comparison results. A hand-written claim such as “all elements present” is not evidence and must not contradict the files or render.
- Report the exact compatibility validation level reached; do not claim WPS or PowerPoint validation unless that application actually opened or rendered the file.
- Deliver a standards-compliant, meaningfully named `.pptx` plus a short fidelity note covering slide mapping, font substitutions, raster fallbacks, uncertain text, and residual visual differences.

## Blocking failures

Do not deliver while any of these remain:

- a whole slide is flattened into one image or hidden behind recreated content
- text differs from the visible source or changes its hierarchy
- content is redesigned, rearranged, summarized, translated, stretched, omitted, or materially moved
- a visible source region is replaced by an empty card, empty placeholder, generic symbol, or omitted illustration
- a logo or identity asset is approximated
- major alignment, grouping, overlap, z-order, or connector meaning differs
- a crop contains unintended neighboring content or an opaque background seam
- an undocumented raster fallback covers content that should be editable
- the final render has overflow, clipping, collisions, missing glyphs, or unintended font fallback
- the package has missing media, corrupt parts, unexpected slide count, or absent expected text
- the manifest source/crops are missing, the implementation ignores manifest geometry, or the visual QA artifact set is incomplete
- the source is blank or synthetic, a generated asset is mislabeled as a source crop, or crop provenance hashes cannot be verified
- the implementation depends on an unavailable client-specific tool or an in-place shared-runtime repair
