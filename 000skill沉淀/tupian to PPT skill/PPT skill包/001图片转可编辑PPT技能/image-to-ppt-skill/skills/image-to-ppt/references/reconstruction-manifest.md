# Reconstruction manifest

Use a YAML manifest when the job has multiple slides, local raster fallbacks, or repeated geometry. Keep paths relative to the manifest so the workspace remains portable.

```yaml
schema_version: 1
source: reference.png
slide_size: [1280, 720]

regions:
  - id: icon-system
    bounds: [85, 305, 190, 180]
    output: icon-system.png
    remove_connected_background: true
    background: auto
    tolerance: 30
    trim_transparent: false
    reason: complex source icon

objects:
  - id: headline
    type: text
    source_bounds: [144, 40, 1460, 68]
    slide_bounds: [110, 31, 1118, 52]
    text: IM不只是沟通入口，更是业务事件的触达入口
    z: 20
```

Use `[x, y, width, height]` for every bounds array. Record both source and slide coordinates for editable objects. Record the source bounds, output filename, and reason for every raster fallback.

The manifest is a contract, not a planning artifact. Keep `source` resolvable relative to the manifest. Do not maintain a separate hard-coded geometry list in the generator. Either consume `slide_bounds`, `text`, and crop outputs directly while authoring or use them as strict final audit expectations.

Run region extraction with:

```bash
python /path/to/image-to-ppt/scripts/extract_regions.py \
  --manifest reconstruction.yaml \
  --output-dir assets/regions \
  --preview qa/regions-checkerboard.png \
  --report qa/regions-report.json
```

Inspect the checkerboard preview before using the crops. Reject crops that contain neighboring text, badges, borders, or opaque background seams. Keep `trim_transparent: false` when the original crop bounds are needed for coordinate placement; if trimming is enabled, apply the reported `trim_offset` to slide placement.

Audit the delivered file against the same manifest:

```bash
python /path/to/image-to-ppt/scripts/audit_pptx.py output/final.pptx \
  --manifest reconstruction.yaml \
  --regions-dir assets/regions \
  --regions-report qa/regions-report.json \
  --expected-slides 1
```

This check blocks blank or nearly uniform proxy sources, missing source files, unverifiable crop provenance, undeployed declared crops, absent exact editable text, major text-bound drift, suspicious text occlusion, and manifest z-order contradictions. The provenance report records source and output SHA-256 hashes; do not hand-write it or substitute newly drawn raster art for source crops.
