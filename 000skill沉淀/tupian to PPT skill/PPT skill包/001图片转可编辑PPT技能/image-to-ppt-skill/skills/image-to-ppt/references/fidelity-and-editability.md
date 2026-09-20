# Fidelity and editability standard

Use this standard twice: once to plan the reconstruction and once as the final blocking QA gate.

## Priority order

When tradeoffs are unavoidable, preserve in this order:

1. Meaning and visible text
2. Spatial structure and reading order
3. Element bounds, alignment, spacing, grouping, and z-order
4. Typography hierarchy and wrapping
5. Color, border, shadow, and surface details
6. Maximum element-level editability

Do not sacrifice the first four priorities merely to eliminate every raster crop. A faithful local image region is better than an inaccurate editable imitation, but a full-slide raster is not acceptable.

## Reconstruction classes

Classify each visible object before building:

| Source object | Preferred PowerPoint representation | Acceptable fallback |
| --- | --- | --- |
| Plain text | Editable text box | None for readable text |
| Filled region or border | Native shape | Editable freeform path |
| Divider or arrow | Native line/attached connector | Editable path |
| Simple icon | Native shapes or editable path | Tight raster crop |
| Logo or identity mark | Verified source raster/vector asset | Tight source crop only |
| Photograph or screenshot | Cropped raster image | Same |
| Table | Native table or aligned editable primitives | Local raster only if text is unreadable |
| Chart with legible values | Native chart or editable primitives | Local raster if data cannot be recovered faithfully |
| Diagram | Editable nodes plus attached connectors | Local raster only for irreducibly complex artwork |
| Texture or complex illustration | Raster crop | Same |

## Geometry tolerances

Evaluate at a 1280 x 720 equivalent render. Scale tolerances proportionally for other sizes.

- Major region edges: target within 4 px; block delivery above 8 px when visible.
- Repeated alignment lines: target within 2 px; block delivery above 4 px.
- Object size: target within 1%; block delivery above 2% for major objects.
- Rotation: target within 0.5 degrees; block delivery above 1 degree when visible.
- Text baseline and block position: target within 3 px; block delivery above 6 px.
- Image crop: preserve focal bounds and relative proportions; no stretching is allowed.
- Color: match visually and use sampled RGB values when possible. Small compression-driven differences are acceptable.

These are review thresholds, not permission to ignore visible errors below them. Visual evidence at full size overrides numeric tolerances.

## Text checks

- Match characters, punctuation, capitalization, numerals, and line breaks visible in the source.
- Preserve paragraph alignment, bullets, indentation, emphasis, and relative hierarchy.
- Match wrapping through box width and font metrics first; avoid manual line breaks unless the source clearly uses them.
- Never guess unreadable text. Preserve a tight crop or mark it as uncertain in the fidelity note.
- If the exact font is missing, select the closest installed substitute and record it.
- Render representative strings before layout lock. Compare actual text bounds and baselines; a matching family name does not guarantee matching metrics.
- Reject missing glyphs, unexpected fallback fonts, clipped descenders, overflow, or a changed number of visible lines when these alter hierarchy.

## Structural checks

- Confirm every source image maps to exactly one slide unless the user explicitly requests another mapping.
- Confirm major regions occupy the same relative coordinates.
- Confirm whitespace is preserved as structure, not treated as empty space to fill.
- Confirm repeated components use the same dimensions and spacing cadence.
- Confirm groups, lanes, columns, rows, and containment relationships remain visually identical.
- Confirm every visually occupied source region is occupied in the render. Empty cards or containers where the source contains icons, illustrations, charts, or text are automatic failures.
- Confirm overlaps and z-order match the source.
- Confirm connectors attach to the same semantic nodes and follow the same direction.
- Confirm letterboxing, when needed for mixed aspect ratios, does not alter or crop source structure.

## Editability checks

- Use editable text for all readable body text, titles, labels, and captions.
- Keep reusable shapes and lines independently selectable.
- Keep chart labels, nodes, and connectors editable even when the chart is built from primitives.
- Do not place a full-source reference image behind the reconstructed objects in the delivered slide.
- Allow raster content only for photographic, screenshot, texture, complex illustration, identity-asset, or explicitly documented fallback regions.
- Keep each raster fallback tightly cropped to its visual region.
- Reject crops containing neighboring labels, number badges, card borders, duplicated readable text, or visible opaque seams.
- Allow a texture-only crop behind editable objects when the crop contains no baked readable text and preserves the original bounds without stretching.

## Visual comparison protocol

For each slide:

1. Render the reconstructed slide at the source image's effective dimensions.
2. Inspect source and render side by side at 100% scale.
3. Create or inspect a 50% opacity overlay to reveal drift.
4. Inspect a difference view when overlay drift is ambiguous.
5. Log and fix the three largest structural mismatches first.
6. Repeat until no blocking mismatch remains.

Treat global RMSE, MAE, or edge differences as diagnostic signals only. Font antialiasing, shadows, and gradients can dominate these numbers. Do not convert them into an unsupported fidelity percentage.

A lower global pixel error does not overrule an obvious semantic omission. Missing icons, text, connectors, or card contents fail even when large white backgrounds make RMSE or MAE appear better.

## Final ledger

Record per slide:

- source filename
- structural fidelity: pass/fail
- text fidelity: pass/fail
- editability: pass/fail
- font substitutions
- local raster fallbacks and reasons
- uncertain source content
- residual visible differences

Any `fail` blocks delivery.

Record the highest client validation level actually completed: package, neutral render, PowerPoint, or WPS. Do not claim validation in an application that was not used.
