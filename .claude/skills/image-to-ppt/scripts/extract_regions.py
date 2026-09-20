#!/usr/bin/env python3
"""Extract reproducible local raster fallbacks from a YAML reconstruction manifest."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import deque
from pathlib import Path

try:
    import yaml
    from PIL import Image, ImageDraw
except ImportError as exc:  # pragma: no cover - exercised by preflight
    raise SystemExit(
        "Missing dependency. Install requirements.txt in an isolated environment: " + str(exc)
    )


SAFE_ID = re.compile(r"^[A-Za-z0-9._-]+$")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def source_metrics(image: Image.Image) -> dict:
    rgb = image.convert("RGB")
    extrema = rgb.getextrema()
    channel_ranges = [high - low for low, high in extrema]
    entropy = rgb.convert("L").entropy()
    return {
        "entropy": round(entropy, 6),
        "channel_ranges": channel_ranges,
        "non_uniform": entropy >= 0.10 or max(channel_ranges) >= 4,
    }


def parse_color(value, fallback: tuple[int, int, int]) -> tuple[int, int, int]:
    if value in (None, "auto"):
        return fallback
    if isinstance(value, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", value):
        return tuple(int(value[index : index + 2], 16) for index in (1, 3, 5))
    if isinstance(value, list) and len(value) >= 3:
        return tuple(int(channel) for channel in value[:3])
    raise ValueError(f"Invalid background color: {value!r}")


def normalize_padding(value) -> tuple[int, int, int, int]:
    if value is None:
        return (0, 0, 0, 0)
    if isinstance(value, int):
        return (value, value, value, value)
    if isinstance(value, list) and len(value) == 4:
        return tuple(int(item) for item in value)
    raise ValueError("padding must be an integer or [left, top, right, bottom]")


def color_close(pixel, background: tuple[int, int, int], tolerance: int) -> bool:
    return max(abs(int(pixel[index]) - background[index]) for index in range(3)) <= tolerance


def clear_connected_background(image: Image.Image, background, tolerance: int) -> int:
    pixels = image.load()
    width, height = image.size
    queue: deque[tuple[int, int]] = deque()
    seen: set[tuple[int, int]] = set()
    for x in range(width):
        queue.append((x, 0))
        queue.append((x, height - 1))
    for y in range(height):
        queue.append((0, y))
        queue.append((width - 1, y))
    cleared = 0
    while queue:
        x, y = queue.popleft()
        if (x, y) in seen:
            continue
        seen.add((x, y))
        pixel = pixels[x, y]
        if not color_close(pixel, background, tolerance):
            continue
        if pixel[3] != 0:
            pixels[x, y] = (pixel[0], pixel[1], pixel[2], 0)
            cleared += 1
        if x > 0:
            queue.append((x - 1, y))
        if x + 1 < width:
            queue.append((x + 1, y))
        if y > 0:
            queue.append((x, y - 1))
        if y + 1 < height:
            queue.append((x, y + 1))
    return cleared


def alpha_metrics(image: Image.Image) -> tuple[float, float]:
    alpha = image.getchannel("A")
    values = alpha.tobytes()
    transparent = sum(1 for value in values if value == 0) / max(1, len(values))
    width, height = image.size
    border = []
    for x in range(width):
        border.extend((alpha.getpixel((x, 0)), alpha.getpixel((x, height - 1))))
    for y in range(height):
        border.extend((alpha.getpixel((0, y)), alpha.getpixel((width - 1, y))))
    opaque_border = sum(1 for value in border if value > 245) / max(1, len(border))
    return transparent, opaque_border


def checkerboard(size: tuple[int, int], tile: int = 12) -> Image.Image:
    canvas = Image.new("RGB", size, "#E5E7EB")
    draw = ImageDraw.Draw(canvas)
    for y in range(0, size[1], tile):
        for x in range(0, size[0], tile):
            if (x // tile + y // tile) % 2:
                draw.rectangle((x, y, x + tile - 1, y + tile - 1), fill="#CBD5E1")
    return canvas


def make_preview(items: list[tuple[str, Image.Image]], output: Path, columns: int) -> None:
    cell_w, cell_h, label_h = 260, 210, 24
    rows = max(1, (len(items) + columns - 1) // columns)
    sheet = Image.new("RGB", (cell_w * columns, (cell_h + label_h) * rows), "#F8FAFC")
    draw = ImageDraw.Draw(sheet)
    for index, (region_id, image) in enumerate(items):
        col, row = index % columns, index // columns
        x0, y0 = col * cell_w, row * (cell_h + label_h)
        board = checkerboard((cell_w - 16, cell_h - 16))
        thumb = image.copy()
        thumb.thumbnail((cell_w - 28, cell_h - 28), Image.Resampling.LANCZOS)
        board.alpha_composite(
            thumb,
            ((board.width - thumb.width) // 2, (board.height - thumb.height) // 2),
        ) if board.mode == "RGBA" else board.paste(
            thumb,
            ((board.width - thumb.width) // 2, (board.height - thumb.height) // 2),
            thumb,
        )
        sheet.paste(board.convert("RGB"), (x0 + 8, y0 + 8))
        draw.text((x0 + 10, y0 + cell_h + 2), region_id, fill="#0F172A")
    output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(output)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--preview", help="Optional checkerboard contact sheet")
    parser.add_argument("--report", help="Optional JSON report path")
    parser.add_argument("--columns", type=int, default=4)
    args = parser.parse_args()

    manifest_path = Path(args.manifest).resolve()
    manifest = yaml.safe_load(manifest_path.read_text(encoding="utf-8")) or {}
    source_value = manifest.get("source")
    if not source_value:
        raise SystemExit("Manifest requires a source path.")
    source_path = Path(source_value)
    if not source_path.is_absolute():
        source_path = manifest_path.parent / source_path
    source = Image.open(source_path).convert("RGBA")
    signal = source_metrics(source)
    if not signal["non_uniform"]:
        raise SystemExit(
            f"Source image is blank or nearly uniform and cannot be used for reconstruction: {source_path}"
        )
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    regions = manifest.get("regions") or []
    if not regions:
        raise SystemExit("Manifest contains no regions.")

    results = []
    preview_items: list[tuple[str, Image.Image]] = []
    for region in regions:
        region_id = str(region.get("id", ""))
        if not SAFE_ID.fullmatch(region_id):
            raise SystemExit(f"Region id must use letters, digits, dot, dash, or underscore: {region_id!r}")
        bounds = region.get("bounds")
        if not isinstance(bounds, list) or len(bounds) != 4:
            raise SystemExit(f"Region {region_id} requires bounds: [x, y, width, height]")
        x, y, width, height = (int(value) for value in bounds)
        left_pad, top_pad, right_pad, bottom_pad = normalize_padding(region.get("padding"))
        left = max(0, x - left_pad)
        top = max(0, y - top_pad)
        right = min(source.width, x + width + right_pad)
        bottom = min(source.height, y + height + bottom_pad)
        if left >= right or top >= bottom:
            raise SystemExit(f"Region {region_id} is outside the source image.")
        crop = source.crop((left, top, right, bottom))
        cleared = 0
        if region.get("remove_connected_background", False):
            fallback = crop.getpixel((0, 0))[:3]
            background = parse_color(region.get("background", "auto"), fallback)
            tolerance = int(region.get("tolerance", 24))
            cleared = clear_connected_background(crop, background, tolerance)
        trim_offset = [0, 0]
        if region.get("trim_transparent", False):
            bbox = crop.getbbox()
            if bbox:
                trim_offset = [bbox[0], bbox[1]]
                crop = crop.crop(bbox)
        output_name = region.get("output") or f"{region_id}.png"
        if Path(output_name).name != output_name:
            raise SystemExit(f"Region {region_id} output must be a filename, not a path.")
        output_path = output_dir / output_name
        crop.save(output_path)
        transparent_ratio, opaque_border_ratio = alpha_metrics(crop)
        warnings = []
        if region.get("remove_connected_background") and opaque_border_ratio > 0.05:
            warnings.append("More than 5% of border pixels remain opaque; inspect for crop contamination.")
        results.append(
            {
                "id": region_id,
                "output": str(output_path.resolve()),
                "source_bounds": [left, top, right - left, bottom - top],
                "output_size": list(crop.size),
                "trim_offset": trim_offset,
                "cleared_pixels": cleared,
                "transparent_ratio": round(transparent_ratio, 6),
                "opaque_border_ratio": round(opaque_border_ratio, 6),
                "warnings": warnings,
                "output_sha256": sha256_file(output_path),
            }
        )
        preview_items.append((region_id, crop))

    report = {
        "source": str(source_path.resolve()),
        "source_size": list(source.size),
        "source_sha256": sha256_file(source_path),
        "source_signal": signal,
        "region_count": len(results),
        "regions": results,
    }
    report_path = Path(args.report) if args.report else output_dir / "regions-report.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.preview:
        make_preview(preview_items, Path(args.preview), max(1, args.columns))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
