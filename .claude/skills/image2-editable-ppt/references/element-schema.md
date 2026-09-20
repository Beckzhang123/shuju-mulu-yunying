# Element Schema

Use this JSON format with `scripts/run_build.py`. Geometry and `font_size` are CSS pixels at 96 DPI.

## Deck

```json
{
  "slide_size": {"width": 1280, "height": 720},
  "slides": [
    {
      "id": "slide-01",
      "background": {
        "path": "../assets/slide-01-clean.png",
        "fit": "cover",
        "fill": "#FFFFFF"
      },
      "elements": []
    }
  ]
}
```

Relative image paths resolve from the deck spec directory. Every element needs a unique `id`. Elements are sorted by `layer` then `z`.

Layer order:

| layer | purpose |
|---|---|
| `cleanup` | Cover unavoidable residual foreground structure in the background plate |
| `connector` | Lines and arrows behind nodes/cards |
| `shape` | Editable cards, nodes, axes, chart marks, and geometry |
| `asset` | High-resolution transparent icons and complex non-text fragments |
| `text` | Titles, labels, values, notes, and page numbers |

## Text

```json
{
  "id": "title",
  "layer": "text",
  "type": "text",
  "x": 40,
  "y": 48,
  "w": 1120,
  "h": 56,
  "text": "Editable presentation title",
  "font": "Arial",
  "font_size": 44,
  "bold": true,
  "color": "#17212E",
  "align": "left",
  "valign": "top",
  "wrap": "none",
  "single_line": true,
  "auto_fit": "shrinkText",
  "insets": {"top": 0, "right": 0, "bottom": 0, "left": 0},
  "line_spacing": 1.0
}
```

- `align`: `left`, `center`, or `right`.
- `valign`: `top`, `middle`, or `bottom`.
- Use `single_line: true` for titles, banners, tabs, and labels that must never wrap. The builder rejects embedded newlines and forces `wrap: "none"`.
- Keep `auto_fit: "shrinkText"` as a guardrail, not a substitute for correct text-box sizing.

## Rectangle

```json
{
  "id": "content-cleanup-mask",
  "layer": "cleanup",
  "type": "rect",
  "x": 120,
  "y": 130,
  "w": 1040,
  "h": 480,
  "fill": "#FFFFFF",
  "line": null,
  "line_width": 0,
  "radius": 0,
  "shadow": false
}
```

`radius` uses slide pixels. Keep cleanup masks square unless the local background requires another shape.

## Ellipse

```json
{
  "id": "center-node",
  "layer": "shape",
  "type": "ellipse",
  "x": 550,
  "y": 273,
  "w": 150,
  "h": 150,
  "fill": "#002B5C",
  "line": "#002B5C",
  "line_width": 1
}
```

## Line

```json
{
  "id": "title-rule",
  "layer": "connector",
  "type": "line",
  "x1": 40,
  "y1": 120,
  "x2": 1240,
  "y2": 120,
  "line": "#AEB8C4",
  "line_width": 1
}
```

For diagrams, list connectors before entity nodes and give them the `connector` layer.

## Polygon

```json
{
  "id": "arrow-head",
  "layer": "connector",
  "type": "polygon",
  "points": [[600, 248], [610, 254], [600, 260]],
  "fill": "#AEB8C4",
  "line": "#AEB8C4",
  "line_width": 1
}
```

## Image Asset

```json
{
  "id": "oncology-icon",
  "layer": "asset",
  "type": "image",
  "path": "../icon-assets/oncology.png",
  "x": 424,
  "y": 196,
  "w": 86,
  "h": 86,
  "fit": "contain",
  "alt": "Oncology icon extracted from approved slide"
}
```

Use image elements only for non-text artwork. Suppress any vector placeholder that the image asset replaces.

## Decomposition Table

Before coding, maintain a table with:

| id | layer | type | position | size | color/style | font | font_size | text/source | confidence | action |
|---|---|---|---|---|---|---|---:|---|---:|---|

Use `confidence < 0.75` to flag objects for full-size review. `action` should state `rebuild`, `extract`, `mask`, or `keep-background`.
