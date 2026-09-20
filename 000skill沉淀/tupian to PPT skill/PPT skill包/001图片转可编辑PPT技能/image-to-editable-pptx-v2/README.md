# Image to Editable PPTX

Convert screenshots, PNG/JPG slide images, PDF pages, and image-only presentations into editable PowerPoint files with a token-conscious Codex/ChatGPT workflow.

**Author:** Kevinyyy1 (KevinZheng)

## Features

- Rebuilds readable text as native editable PowerPoint text.
- Rebuilds cards, panels, labels, tables, charts, lines, arrows, and simple diagrams as native objects.
- Keeps photos, people, textures, and complex illustrations as bounded movable images.
- Preserves the source aspect ratio, composition, hierarchy, and visual style.
- Uses compact scene files and script-first QA.
- Avoids loading raw OCR, full inspection logs, and complete QA traces into model context.
- Supports conversational switching between `economy`, `standard`, and `strict`.

## Examples

### Example 1 — Brand Storytelling

![Example 1: Brand storytelling image converted to editable PowerPoint](examples/images/example-1.png)

### Example 2 — Slow Travel

![Example 2: Slow travel image converted to editable PowerPoint](examples/images/example-2.png)

### Example 3 — Forest Communication

![Example 3: Forest communication image converted to editable PowerPoint](examples/images/example-3.png)

### Example 4 — Chinese Seasonal Aesthetics

![Example 4: Chinese seasonal aesthetics image converted to editable PowerPoint](examples/images/example-4.png)

## Benchmark Snapshot

In example runs with **GPT-5.6 Sol at low reasoning effort** in Economy Mode, reconstructing one slide image used approximately **3% of the available token budget**. The resulting editable PowerPoint slides achieved an average **86% overall visual similarity**, while direct comparison of the reconstructed textless baseboard reached approximately **98% similarity**.

These figures are observed averages from the examples in this repository, not guaranteed results. Actual token use and similarity vary with image resolution, text density, layout complexity, typography, and the selected reconstruction mode.

## Modes

| Mode | Best for | Workflow |
|---|---|---|
| `economy` | Lowest token use and fast reconstruction | One preview inspection, compact QA, maximum one repair pass |
| `standard` | Balanced fidelity and cost | Structural, visual, critical-region, and clean-plate QA; maximum two repair passes |
| `strict` | Highest inspection level | Selective OCR, stronger thresholds, more region checks; maximum three repair passes |

The default mode is `economy`.

Modes can be changed directly in conversation:

```text
Switch to economy mode.
Use standard mode for this image.
Use strict mode for this task.
接下来默认使用经济档。
这张图片使用严格档。
```

Task-scoped wording such as “use strict mode for this image” affects only the current task. Conversation-scoped wording such as “use standard mode from now on” remains active in the current conversation. A new conversation starts in `economy`.

## Installation

The installable skill is:

```text
skill/image-to-editable-pptx/
```

Its root contains `SKILL.md`. Repository documentation and examples remain outside the installable folder to avoid increasing runtime context.

## Example prompt

```text
Use image-to-editable-pptx in economy mode to convert this image into an editable PPTX.
Keep photos and complex artwork as bounded movable images.
Convert readable text, cards, simple shapes, tables, charts, and lines into native PowerPoint objects.
```

## Local pipeline

Install Python dependencies:

```bash
python -m pip install -r requirements.txt
```

Run from the repository root:

```bash
python skill/image-to-editable-pptx/scripts/pipeline.py \
  --scene run/scene.json \
  --output run/reconstruction.pptx \
  --run-dir run/pipeline \
  --mode economy
```

Replace `economy` with `standard` or `strict` when required.

## Runtime requirements

- Codex/ChatGPT Presentations workflow
- `@oai/artifact-tool`
- Python 3
- Pillow
- lxml
- Node.js
- LibreOffice
- Poppler
- Fontconfig
- Tesseract OCR, optional

## Editability model

| Source element | Typical output |
|---|---|
| Readable titles and body text | Native text boxes |
| Cards, labels, badges, and dividers | Native PowerPoint shapes |
| Simple arrows, lines, and diagrams | Native shapes or editable paths |
| Tables and recoverable charts | Native editable objects |
| Photos and people | Cropped movable images |
| Textures and complex illustrations | Bounded raster images |
| Complex hand-drawn marks | Approximation, raster fallback, or omission |

## Limitations

- This project reconstructs visible pixels; it cannot recover hidden source layers, original masks, animation, or missing chart data.
- Complex hand-drawn lines, brush strokes, chalk marks, ink scribbles, irregular highlights, and torn-paper edges may not convert faithfully into native editable paths.
- Simple arrows, underlines, and waves can usually be approximated. Complex freehand artwork may be simplified, retained as a raster crop, or omitted when it is decorative and cannot be separated cleanly.
- Photos, people, detailed illustrations, paper textures, and complex artwork remain raster images. They are movable, resizable, replaceable, and croppable, but their internal pixels are not editable.
- Text embedded inside photographs, clothing, packaging, product mockups, or complex illustrations may require manual cleanup.
- Fonts, line wrapping, and rendering can vary across PowerPoint, LibreOffice, operating systems, and installed font sets.
- Charts are fully data-editable only when the underlying values can be recovered.
- Small, blurred, stylized, curved, handwritten, or low-contrast text may require manual review.
- Dense collages can require manual masks, clean-plate reconstruction, and z-order correction.
- Pixel-perfect equivalence is not guaranteed.

See [docs/LIMITATIONS.md](docs/LIMITATIONS.md) for the detailed fallback policy.

## Repository structure

```text
image-to-editable-pptx/
├── README.md
├── LICENSE
├── NOTICE
├── requirements.txt
├── CONTRIBUTING.md
├── SECURITY.md
├── docs/
│   └── LIMITATIONS.md
├── examples/
│   ├── README.md
│   └── images/
│       ├── example-1.png
│       ├── example-2.png
│       ├── example-3.png
│       └── example-4.png
└── skill/
    └── image-to-editable-pptx/
        ├── SKILL.md
        ├── agents/
        ├── references/
        └── scripts/
```

## Privacy and content rights

Slides and screenshots may contain confidential information. Process sensitive material only in an appropriate environment. Use and distribute images, fonts, logos, and other content only when you have permission.

## License

Copyright © 2026 Kevinyyy1 (KevinZheng).

Original repository content is released under the [MIT License](LICENSE). Third-party dependencies remain subject to their own licenses; see [NOTICE](NOTICE).
