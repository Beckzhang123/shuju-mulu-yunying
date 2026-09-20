# High-Resolution Icon Extraction

## Crop Planning

Define crop boxes in the deck coordinate system, normally `1280 x 720`. Include only the icon and a small safety margin. Do not include adjacent text, card borders, connector lines, or shadows.

Use `assets/spec-templates/icon-crops.example.json` as the starting format.

## Extraction Modes

| mode | best use |
|---|---|
| `main` | Default. Removes edge-connected background and keeps the largest connected icon object. |
| `edge_all` | Keeps all non-background components after edge flood removal. Useful for multipart icons. |
| `stroke` | Keeps saturated or dark strokes. Useful for outline icons on light backgrounds. |
| `key_bg` | Removes a nearly uniform edge-color background with a soft alpha transition. |
| `soft_gray` | Aggressive keying for pale gray artwork or low-contrast internal diagrams. |
| `clean_diff` | Compares the approved slide crop with the matching clean plate. Useful when both images align closely. |
| `raw` | Diagnostic only. Keeps the crop unchanged. |

Run several modes when uncertain. Select the result by visual inspection, not by file size.

To compare methods automatically, replace `mode` with a list:

```json
{
  "id": "oncology-icon-test",
  "slide": 2,
  "box": [424, 196, 86, 86],
  "modes": ["main", "edge_all", "stroke", "key_bg"]
}
```

The script writes one file per method using `id__mode.png`. After review, keep the chosen mode as a single `mode` entry with the final asset id.

## Quality Gate

- Longest edge after supersampling: target `512 px`, hard minimum `384 px`.
- Transparent edges must be smooth and free of dark or white halos.
- No neighboring text, card edges, arrows, or shadows.
- No clipped icon strokes at the crop boundary.
- Interior white regions that belong to the icon must remain opaque.
- Multipart icons must not lose intentional disconnected pieces.
- The icon must still look correct when shown on a checkerboard and on its target slide background.
- A nominal `512 px` output does not prove clarity; supersampling cannot recreate detail absent from the source crop.
- Any warning in the final manifest is unresolved failure. Re-crop, change extraction mode, or replace the icon before deck use.

The script writes `icon_manifest.json` and `icon_contact_sheet.png`. Warnings appear in red on the contact sheet. Treat `edge_alpha_touches_border` and unusually high component counts as review signals, then inspect the crop for truncation or neighboring content.

Do not approve the final asset set while warning labels remain. The final project-level `icon-assets/manifest.json` must report zero warnings.

## Vector fallback

If a generic icon is too small, entangled with nearby text or node borders, or cannot pass extraction QA after recropping:

- Use native editable geometry when the icon is genuinely simple.
- Otherwise use one consistent established vector icon set and render at `512 x 512` or embed as SVG when supported.
- Match the approved icon's meaning, stroke weight, color, visual size, and placement.
- Do not mix unrelated icon families on one deck.
- Do not keep a contaminated screenshot solely to preserve superficial similarity.

## Placement Rule

Use `fit: "contain"` inside a stable PowerPoint frame. The target frame should match the approved slide's icon bounds, not the transparent asset canvas. Remove any approximate shape or glyph beneath the extracted image.
