# Runtime adapters

Select one adapter before building. Keep the reconstruction and `.pptx` output contract identical across clients; vary only the execution engine, workspace paths, and render commands.

## Common preflight

Resolve the script path relative to `SKILL.md` and run `preflight_runtime.py` with the explicitly selected `codex`, `wps`, or `generic` client before authoring. Use `auto` only when the runtime exposes an unambiguous client signal. Require:

1. original-resolution image inspection
2. an editable PPTX authoring engine
3. local file read/write access
4. a slide renderer or an explicitly documented external validation handoff
5. font discovery or an explicit fallback strategy

Stop if capabilities 1 or 2 are missing. When a dependency is broken, do not patch a shared runtime or package cache in place. Use a task-scoped virtual environment, the adapter's supported installation path, or another declared adapter.

## Codex adapter

Use when the installed `Presentations` skill and artifact-tool presentation JSX runtime are available.

- Load and follow `Presentations` for workspace creation, module structure, export, rendering, layout JSON, package checks, and cleanup.
- Keep image reconstruction in reference-preservation mode. Ignore narrative, claim-title, theme, or visual-rhythm advice that would alter the source.
- If the presentation runtime requires planning artifacts, keep them minimal and source-derived; do not invent a new story or design system.
- Use artifact-tool native text, shapes, paths, tables, charts, connectors, and local cropped images.
- Keep draft PPTX files in `qa/`, not `output/`.
- If artifact-tool import fails because of missing transitive packages, stop or use a supported task-scoped runtime. Do not add symlinks to the shared Codex runtime.

## WPS Comate adapter

Use inside WPS Comate or a local WPS task environment that exposes presentation skills.

- Discover an installed object-level PPTX capability such as `yezhou-ppt-generator`, `pptx-generator`, `slides`, PptxGenJS, or a reliable WPS presentation API.
- Prefer PptxGenJS when it is available and supported by the active WPS skill.
- Do not switch to `python-pptx` merely because a package audit passes. Engine choice is a compatibility decision, not a fidelity improvement; retain the engine that can reproduce the source objects and effects most completely.
- Use standard editable text, shapes, connectors, paths, tables, charts, and explicit coordinates.
- Do not route reconstruction through a full-deck AI service that independently generates a new layout.
- Render or open the result in WPS Presentation when available. If WPS validation is unavailable, report only OOXML or neutral-renderer validation.
- Keep client-specific metadata such as `skillhub.json` outside the portable skill unless the client creates it during installation.

## Generic Agent adapter

Use when neither Codex nor WPS Comate is active.

- Prefer PptxGenJS when Node.js is available.
- Use another native PPTX library only when it supports editable text, shapes, images, tables, and connectors with explicit coordinates.
- Use `python-pptx` only when its feature set is sufficient for the source.
- If a chosen engine cannot reproduce a visible region, use a tight source crop for that region or select a more capable engine. Never emit an empty placeholder and call the deck complete.
- Render with PowerPoint, WPS Presentation, LibreOffice, or another available renderer.
- If no renderer exists, complete package auditing and explicitly hand off visual validation.

## Engine fallback matrix

| Object | Preferred | Fallback |
| --- | --- | --- |
| Rounded card | Native rounded rectangle | Editable freeform path |
| Directional arrow | Attached connector or native arrow | Editable shaft plus triangle |
| Simple icon | Native shapes or editable path | Tight transparent crop |
| Gradient or shadow | Native effect | Source-derived solid approximation with residual noted |
| Complex texture | Texture-only local crop | Sampled fill when the texture is non-essential |
| Chart without recoverable data | Editable visible primitives | Tight local crop only when labels are unreadable |

PptxGenJS does not expose every OOXML effect uniformly across versions. If a source-critical gradient is unavailable, use a tested local crop or narrowly scoped OOXML post-processing and rerun package plus visual validation. Do not silently replace a prominent gradient with a flat fill.

## Compatibility validation levels

Report the highest level actually completed:

1. **Package validated**: OOXML integrity, expected slide count, editable text, local media, and no undeclared full-slide image pass.
2. **Neutral render validated**: level 1 plus successful rendering in LibreOffice or another neutral renderer.
3. **PowerPoint validated**: opened or rendered in Microsoft PowerPoint.
4. **WPS validated**: opened or rendered in WPS Presentation.

Do not infer levels 3 or 4 merely because the file is a standard `.pptx`.
